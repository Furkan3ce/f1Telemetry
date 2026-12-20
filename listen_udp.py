"""Pitwall • Listen to F1 25 locally, run a demo or replay a recording."""

import argparse
from contextlib import ExitStack
import json
import math
from pathlib import Path
import socket
import sys
import time

import capture
from protocol import (
    DEFAULT_PORT, HOST, PACKETS, decode, packet_dict, read_player_telemetry,
)
from session_state import SessionState
from terminal_view import LivePanel, format_dashboard


def live_packets(receiver, duration):
    start = time.monotonic_ns()
    while True:
        try:
            data, _ = receiver.recvfrom(65535)
        except socket.timeout:
            data = None
        elapsed = time.monotonic_ns() - start
        if duration and elapsed >= duration * 1e9:
            return
        yield elapsed, data


def demo_packets():
    """Exercise the same reader over local UDP without sharing the game port."""
    from send_demo import RATE, demo_groups

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver, \
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        receiver.bind((HOST, 0))
        receiver.settimeout(1.0)
        address = receiver.getsockname()
        for tick, packets in enumerate(demo_groups()):
            for payload in packets:
                sender.sendto(payload, address)
                data, _ = receiver.recvfrom(65535)
                yield tick * 1_000_000_000 // RATE, data


def paced(records, speed):
    """Age channels by recorded time regardless of playback speed."""
    start = time.monotonic()
    previous = 0
    for elapsed, data in records:
        if speed:
            # Clear stale telemetry during long gaps.
            while elapsed - previous > 250_000_000:
                previous += 250_000_000
                time.sleep(max(0, start + previous / 1e9 / speed - time.monotonic()))
                yield previous, None
            delay = start + elapsed / 1e9 / speed - time.monotonic()
            if delay > 0:
                time.sleep(delay)
        previous = elapsed
        yield elapsed, data


def input_stream(args, stack):
    if args.replay:
        stream = stack.enter_context(args.replay.open("rb"))
        demo = capture.read_header(stream)
        label = "REPLAY · DEMO" if demo else "REPLAY"
        return label, demo, paced(capture.entries(stream), args.speed)
    if args.demo:
        return "DEMO", True, paced(demo_packets(), args.speed)
    receiver = stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM))
    receiver.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1_048_576)
    receiver.bind((HOST, args.port))
    receiver.settimeout(0.20)
    return f"UDP {HOST}:{args.port}", False, live_packets(receiver, args.duration)


def run(args):
    with ExitStack() as stack:
        source, demo, packets = input_stream(args, stack)
        recording = export = None
        if args.record:
            recording = stack.enter_context(args.record.open("xb"))
            capture.start_recording(recording, demo)
        if args.export:
            export = stack.enter_context(args.export.open("x", encoding="utf-8"))
        state = SessionState()
        panel = stack.enter_context(LivePanel())
        if args.inspect is None:
            print(f"{source} · F1 25 / 2025 · Press Ctrl+C to exit", flush=True)
            if recording:
                print(f"Recording to · {args.record}", flush=True)
        else:
            print(f"{source} · Waiting for {PACKETS[args.inspect].name}.", file=sys.stderr)
        now = next_update = 0.0
        try:
            for elapsed, data in packets:
                now = elapsed / 1e9
                if data is not None:
                    if recording:
                        capture.write_packet(recording, elapsed, data)
                    try:
                        packet = decode(data)
                    except ValueError as error:
                        state.reject(error, now)
                    else:
                        if export:
                            row = {"elapsedNs": elapsed, **packet_dict(packet)}
                            export.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
                        if args.inspect == packet.m_header.m_packetId:
                            print(json.dumps(packet_dict(packet), ensure_ascii=False, indent=2, allow_nan=False))
                            return 0
                        try:
                            state.accept(packet, now)
                        except ValueError as error:
                            state.reject(error, now)

                if args.inspect is None and now >= next_update and args.speed != 0:
                    panel.update(format_dashboard(state, now, args.mode, source))
                    next_update = now + (0.10 if panel.interactive else 0.5)
        except KeyboardInterrupt:
            pass

        if args.inspect is not None:
            print(f"No packet received for ID {args.inspect}. {state.last_error}", file=sys.stderr)
            return 1
        panel.update(format_dashboard(state, now, args.mode, source))
        print(f"\nFinished · {state.summary()}")
        if state.last_error:
            print(f"Last warning · {state.last_error}")
        return 0 if state.counts else 1


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", action="store_true", help="Test all 16 packet types with sample UDP data")
    source.add_argument("--replay", type=Path, help="Open a Pitwall recording")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Game UDP port (20777)")
    parser.add_argument("--duration", type=float, help="Listen to the game for this many seconds")
    parser.add_argument("--speed", type=float, default=1.0, help="Demo or replay speed (0 = no delay)")
    parser.add_argument("--record", type=Path, help="New raw recording file (.pwl)")
    parser.add_argument("--export", type=Path, help="Write all fields to a new JSONL file")
    mode = parser.add_mutually_exclusive_group()
    for flag, help_text in (("headers", "Packet counts"), ("compact", "Speed, gear and throttle"),
                            ("tyres", "Player tyre inventory")):
        mode.add_argument("--" + flag, dest="mode", action="store_const", const=flag, help=help_text)
    mode.add_argument("--inspect", type=int, choices=PACKETS, metavar="ID",
                      help="Print the first packet of the selected type as JSON and exit (0–15)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535.")
    if not math.isfinite(args.speed) or args.speed < 0:
        parser.error("--speed must be zero or positive.")
    if args.duration is not None and (not math.isfinite(args.duration) or args.duration <= 0):
        parser.error("--duration must be positive.")
    if args.duration and (args.demo or args.replay):
        parser.error("--duration requires live game input.")
    if args.speed != 1 and not (args.demo or args.replay):
        parser.error("Use --speed with --demo or --replay.")
    if args.inspect is not None and (args.record or args.export):
        parser.error("--inspect displays one packet. Omit it to record or export a full session.")
    if args.replay and args.record:
        parser.error("Choose game or demo input to record raw packets.")
    if args.record and args.export and args.record.resolve() == args.export.resolve():
        parser.error("Choose different files for the recording and JSONL export.")
    return args


def main():
    args = arguments()
    try:
        return run(args)
    except FileExistsError as error:
        print(f"File already exists. Choose a new name · {error.filename}", file=sys.stderr)
    except (ValueError, OSError) as error:
        print(f"Pitwall · {error}", file=sys.stderr)
    except KeyboardInterrupt:
        return 130
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
