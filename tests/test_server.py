"""Optional dashboard test with temporary UDP and HTTP ports and a temporary recording."""

from argparse import Namespace
from contextlib import contextmanager
from importlib.util import find_spec
import json
from pathlib import Path
import socket
import tempfile
from threading import Thread
import time
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from analyze import read_runs
from protocol import HOST
from restart_demo import restart_groups


def port(kind):
    with socket.socket(socket.AF_INET, kind) as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


def wait_for(ws, condition):
    deadline = time.monotonic() + 6
    while time.monotonic() < deadline:
        d = json.loads(ws.recv(timeout=3))
        if condition(d):
            return d
    raise AssertionError(str(d)[:350])


@unittest.skipUnless(all(find_spec(p) for p in ("fastapi", "uvicorn", "websockets")),
                     "Install the dashboard dependencies from requirements.txt")
class ServerTest(unittest.TestCase):
    @contextmanager
    def serve(self, tmp, replay=None, library=False):
        import hud
        import uvicorn
        from websockets.sync.client import connect

        args = Namespace(demo=False, replay=replay, library=library, port=port(socket.SOCK_DGRAM),
                         http=port(socket.SOCK_STREAM), open=False)
        self.address = (HOST, args.port)
        self.base = f"http://{HOST}:{args.http}"
        config = uvicorn.Config(hud.create_app(args), host=HOST, port=args.http, log_level="error")
        server = uvicorn.Server(config)
        with patch.object(hud, "ROOT", Path(tmp)):
            thread = Thread(target=server.run, daemon=True)
            thread.start()
            try:
                for _ in range(100):
                    if server.started:
                        break
                    time.sleep(.04)
                self.assertTrue(server.started)
                with urlopen(self.base, timeout=3) as response:
                    self.assertIn(b"Pitwall", response.read())
                with connect(f"ws://{HOST}:{args.http}/ws", origin=self.base,
                             open_timeout=3, close_timeout=1) as ws:
                    yield ws
            finally:
                server.should_exit = True
                thread.join(5)
                self.assertFalse(thread.is_alive())

    def command(self, action, origin=None):
        request = Request(self.base + "/api/" + action, method="POST",
                          headers={"Origin": origin or self.base})
        with urlopen(request, timeout=3) as response:
            self.assertEqual(response.status, 200)

    def test_offline_library_and_export(self):
        from monza_demo import create

        with tempfile.TemporaryDirectory() as tmp, self.serve(tmp, library=True) as ws:
            self.assertEqual(wait_for(ws, lambda d: True)["mode"], "library")
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
                receiver.bind(self.address)
            with self.assertRaises(HTTPError) as error:
                self.command("restart")
            self.assertEqual(error.exception.code, 400)
            folder = Path(tmp) / "recordings"
            folder.mkdir()
            create(folder / "Race.pwl")
            create(folder / "Practice.pwl", practice=True)
            api = self.base + "/api/library"
            with urlopen(api, timeout=3) as response:
                sessions = {s["file"]:s for s in json.load(response)["sessions"]}
            race = sessions["Race.pwl"]
            a, b = race["laps"][0]["id"], sessions["Practice.pwl"]["laps"][0]["id"]
            edit = Request(f"{api}/{race['id']}", data=b'{"title":"Test","notes":"private","favourite":1}',
                           headers={"Origin":"http://example.test", "Content-Type":"application/json"})
            with self.assertRaises(HTTPError) as error:
                urlopen(edit, timeout=3)
            self.assertEqual(error.exception.code, 403)
            edit.add_header("Origin", self.base)
            with urlopen(edit, timeout=3) as response:
                self.assertTrue(json.load(response)["ok"])
            comparison = f"{api}/compare?a={a}&b={b}"
            with urlopen(comparison, timeout=3) as response:
                pair = json.load(response)
                self.assertEqual(pair["second"]["ms"] - pair["first"]["ms"], 600)
            with urlopen(comparison + "&report=true", timeout=3) as response:
                self.assertIn("attachment", response.headers["Content-Disposition"])
                html = response.read()
                self.assertIn(b"Test", html)
                self.assertNotIn(b"private", html)
                self.assertIn(b"Finish gap +0.600 s", html)

    def test_reference_tracks_the_active_session(self):
        from send_demo import make_packet
        with tempfile.TemporaryDirectory() as tmp, self.serve(tmp) as ws:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                for frame, track in enumerate((11, 40, 0), 1):
                    packet = make_packet(1, frame, 0)
                    packet.m_trackId, packet.m_trackLength = track, 5000
                    sender.sendto(bytes(packet), self.address)
                    state = wait_for(ws, lambda d: d.get("trackId") == track)
                    self.assertNotIn("points", state)
                    with urlopen(self.base + "/api/reference", timeout=3) as response:
                        data = json.load(response)
                    self.assertEqual((data["trackId"], data["length"]), (track, 5000))
                    if track == 40:
                        self.assertNotIn("lap", data)
                        self.assertIn("Reverse", data["reason"])
                    else:
                        self.assertEqual(data["lap"]["ms"], 80901 if track == 11 else 82167)
                        self.assertEqual(data["lap"]["points"][-1][0], 5000)
                    with urlopen(self.base + "/api/laps", timeout=3) as response:
                        self.assertEqual(json.load(response), [])

    def test_udp_record_restart_playback(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.serve(tmp) as ws:
                self.assertEqual(wait_for(ws, lambda d: True)["mode"], "game")
                with self.assertRaises(HTTPError) as error:
                    self.command("record", origin="http://example.test")
                self.assertEqual(error.exception.code, 403)
                self.command("record")
                file = Path(tmp) / "recordings" / wait_for(ws, lambda d: d["recording"])["filename"]
                self.assertRegex(file.name, r"^session-\d{8}-\d{6}-\d{6}\.pwl$")
                with urlopen(self.base + "/api/library", timeout=3) as response:
                    self.assertEqual(json.load(response), {"sessions": [], "problems": []})
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                    for tick, packets in enumerate(restart_groups()):
                        for raw in packets:
                            sender.sendto(raw, self.address)
                        if tick == 240:
                            wait_for(ws, lambda d: d.get("invalid"))
                        if tick == 243:
                            d = wait_for(ws, lambda d: d["reset"] and d.get("speed"))
                            self.assertEqual(d["lapMs"], 500)
                            self.assertFalse(d["invalid"])
                            self.assertTrue(len(d["trace"]) <= 2)
                        time.sleep(.004)
                wait_for(ws, lambda d: d.get("finished"))
                self.command("record")
                wait_for(ws, lambda d: not d["recording"])
                with urlopen(self.base + "/api/library", timeout=3) as response:
                    saved = json.load(response)["sessions"]
                    self.assertEqual([lap["ms"] for lap in saved[0]["laps"]], [80000, 81600])
                with urlopen(self.base + "/api/laps", timeout=3) as response:
                    self.assertEqual([len(l["points"]) for l in json.load(response)], [160, 160])
            demo, runs, rejected = read_runs(file)
            self.assertFalse(demo)
            self.assertEqual(rejected, 0)
            self.assertEqual([l.time_ms for l in runs[1234].laps.values()], [80000, 81600])
            with self.serve(tmp, file) as ws:
                self.command("4")
                d = wait_for(ws, lambda d: d["ended"])
                self.assertEqual(d["mode"], "replay")
                self.assertEqual([lap["ms"] for lap in d["laps"]], [80000, 81600])
                self.assertEqual(d["error"], "")
