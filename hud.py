"""Run the local Pitwall dashboard with live game data, the built-in demo or a PWL recording."""

import argparse
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime
import json
from pathlib import Path
import socket
import time
import webbrowser

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
import uvicorn

import capture
from hud_data import Dashboard
from protocol import HOST, DEFAULT_PORT
from race_reference import fastest_lap, ReferenceUnavailable
from send_demo import RATE, demo_groups

ROOT = Path(__file__).resolve().parent


class Feed:
    def __init__(self, args):
        self.args = args
        self.mode = "demo" if args.demo else ("replay" if args.replay else "game")
        self.demo = args.demo
        self.speed = 1.0
        self.started = False
        self.recording = None
        self.file_name = ""
        self.error = ""
        self.reset()

    def reset(self):
        self.data = Dashboard()
        self.paused = self.ended = False
        self.now = 0.0
        self.error = ""
        self.generation = time.monotonic_ns()
        if self.mode != "game":
            if hasattr(self, "stream"):
                self.stream.close()
            self.stream = self.samples()

    def samples(self):
        if self.mode == "demo":
            for i, group in enumerate(demo_groups()):
                for packet in group:
                    yield i / RATE, packet
        else:
            with self.args.replay.open("rb") as stream:
                self.demo = capture.read_header(stream)
                first = None
                for stamp, raw in capture.entries(stream):
                    if first is None:
                        first = stamp
                    yield (stamp - first) / 1e9, raw

    async def playback(self):
        previous = time.monotonic()
        current = None
        generation = None
        while True:
            await asyncio.sleep(0.01)
            clock = time.monotonic()
            dt, previous = clock - previous, clock
            if not self.started or self.paused or self.ended:
                continue
            if self.generation != generation:
                current = None
                generation = self.generation
            self.now += dt * self.speed
            try:
                for _ in range(500):
                    if current is None:
                        current = next(self.stream)
                    if current[0] > self.now:
                        break
                    self.data.ingest(current[1], current[0])
                    current = None
            except StopIteration:
                self.ended = True
            except (ValueError, OSError) as exc:
                self.error = str(exc)
                self.ended = True

    def toggle_recording(self):
        if self.recording:
            stream, self.recording = self.recording, None
            stream.close()
            return
        directory = ROOT / "recordings"
        directory.mkdir(exist_ok=True)
        path = directory / datetime.now().strftime("session-%Y%m%d-%H%M%S-%f.pwl")
        stream = path.open("xb")
        try:
            capture.start_recording(stream, False)
            stream.flush()
        except OSError:
            stream.close()
            raise
        self.recording = stream
        self.file_name = path.name
        self.record_start = time.monotonic_ns()
        self.error = ""

    async def live(self, receiver):
        loop = asyncio.get_running_loop()
        start = time.monotonic()
        while True:
            try:
                raw = await asyncio.wait_for(loop.sock_recv(receiver, 65535), 0.2)
            except asyncio.TimeoutError:
                self.now = time.monotonic() - start
                continue
            self.now = time.monotonic() - start
            if self.recording:
                try:
                    capture.write_packet(self.recording, time.monotonic_ns() - self.record_start, raw)
                except OSError as exc:
                    self.error = f"Recording stopped · {exc}"
                    try:
                        self.toggle_recording()
                    except OSError:
                        pass
            self.data.ingest(raw, self.now)

    def snapshot(self):
        result = self.data.snapshot(self.now)
        result.update(mode=self.mode, demo=self.demo, paused=self.paused, ended=self.ended,
                      speedFactor=self.speed, recording=bool(self.recording), filename=self.file_name,
                      error=self.error or result["error"], port=self.args.port,
                      epoch=f"{self.generation}-{self.data.state.epoch}")
        return result


def create_app(args):
    feed = Feed(args)

    @asynccontextmanager
    async def lifespan(app):
        receiver = None
        if feed.mode == "game":
            receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            receiver.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1_048_576)
            receiver.setblocking(False)
            receiver.bind((HOST, args.port))
            task = asyncio.create_task(feed.live(receiver))
        else:
            task = asyncio.create_task(feed.playback())
        if args.open:
            asyncio.get_running_loop().call_later(1, webbrowser.open, f"http://{HOST}:{args.http}/")
        try:
            yield
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            if receiver:
                receiver.close()
            if feed.recording:
                feed.toggle_recording()
            if hasattr(feed, "stream"):
                feed.stream.close()

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    origins = {f"http://{HOST}:{args.http}", f"http://localhost:{args.http}"}

    @app.websocket("/ws")
    async def stream(ws: WebSocket):
        if ws.headers.get("origin") not in origins:
            await ws.close(code=1008)
            return
        await ws.accept()
        feed.started = True
        try:
            while True:
                await ws.send_text(json.dumps(feed.snapshot(), ensure_ascii=False, allow_nan=False))
                await asyncio.sleep(0.1)
        except (WebSocketDisconnect, OSError):
            pass

    @app.get("/api/laps")
    async def laps():
        return feed.data.laps()

    @app.get("/api/reference")
    async def reference():
        # A separate request keeps the reference trace out of the 10 Hz feed.
        run = feed.data.run
        track, length = run.track, run.length
        try:
            lap = await asyncio.to_thread(fastest_lap, track, length)
        except ReferenceUnavailable as error:
            return {"trackId": track, "length": length, "reason": str(error)}
        return {"trackId": track, "length": length, "lap": lap}

    @app.post("/api/{action}")
    async def control(action: str, request: Request):
        if request.headers.get("origin") not in origins:
            raise HTTPException(403)
        if action == "record" and feed.mode == "game":
            try:
                feed.toggle_recording()
            except OSError as exc:
                raise HTTPException(409, str(exc)) from exc
        elif feed.mode == "game":
            raise HTTPException(400)
        elif action == "restart":
            feed.reset()
        elif action == "pause":
            feed.paused = not feed.paused
        elif action in ("0.5", "1", "2", "4"):
            feed.speed = float(action)
        else:
            raise HTTPException(400)
        return {"ok": True}

    app.mount("/", StaticFiles(directory=ROOT / "web" / "dist", html=True))
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", action="store_true")
    source.add_argument("--replay", type=Path)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--http", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="Open in the browser")
    options = parser.parse_args()
    if not all(1 <= n <= 65535 for n in (options.port, options.http)):
        parser.error("Port must be between 1 and 65535.")
    if options.replay and not options.replay.is_file():
        parser.error("PWL file not found.")
    print(f"Pitwall · http://{HOST}:{options.http} · Press Ctrl+C to exit", flush=True)
    uvicorn.run(create_app(options), host=HOST, port=options.http, access_log=False, log_level="warning")
