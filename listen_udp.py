"""Pitwall • F1 25 yerel dinleyici, demo ve kayıt oynatıcı."""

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
    """Portu oyunla paylaşmadan yerel UDP üzerinden aynı okuyucuyu çalıştır."""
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
    """Oynatma hızından bağımsız olarak kanalların yaşını kayıt zamanı belirler."""
    start = time.monotonic()
    previous = 0
    for elapsed, data in records:
        if speed:
            # Uzun boşluklar sırasında eski telemetri ekranda kalmasın.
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
        label = "TEKRAR · DEMO" if demo else "TEKRAR"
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
            print(f"{source} · F1 25 / 2025 · Çıkış Ctrl+C", flush=True)
            if recording:
                print(f"Kayıt açık · {args.record}", flush=True)
        else:
            print(f"{source} · {PACKETS[args.inspect].name} bekleniyor.", file=sys.stderr)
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
            print(f"ID {args.inspect} alınamadı. {state.last_error}", file=sys.stderr)
            return 1
        panel.update(format_dashboard(state, now, args.mode, source))
        print(f"\nBitti · {state.summary()}")
        if state.last_error:
            print(f"Son uyarı · {state.last_error}")
        return 0 if state.counts else 1


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", action="store_true", help="16 türü örnek UDP paketleriyle dene")
    source.add_argument("--replay", type=Path, help="Pitwall kaydını aç")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Oyun UDP portu (20777)")
    parser.add_argument("--duration", type=float, help="Oyun dinleme süresi (saniye)")
    parser.add_argument("--speed", type=float, default=1.0, help="Demo veya tekrar hızı (0 = beklemeden)")
    parser.add_argument("--record", type=Path, help="Yeni ham kayıt dosyası (.pwl)")
    parser.add_argument("--export", type=Path, help="Tüm alanları yeni bir JSONL dosyasına yaz")
    mode = parser.add_mutually_exclusive_group()
    for flag, help_text in (("headers", "Paket sayıları"), ("compact", "Hız, vites ve gaz"),
                            ("tyres", "Oyuncunun lastik envanteri")):
        mode.add_argument("--" + flag, dest="mode", action="store_const", const=flag, help=help_text)
    mode.add_argument("--inspect", type=int, choices=PACKETS, metavar="ID",
                      help="Seçilen türün ilk paketini tam JSON olarak göster ve çık (0–15)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port 1 ile 65535 arasında olmalı.")
    if not math.isfinite(args.speed) or args.speed < 0:
        parser.error("--speed sıfır veya pozitif olmalı.")
    if args.duration is not None and (not math.isfinite(args.duration) or args.duration <= 0):
        parser.error("--duration pozitif olmalı.")
    if args.duration and (args.demo or args.replay):
        parser.error("--duration oyun dinlerken kullanılabilir.")
    if args.speed != 1 and not (args.demo or args.replay):
        parser.error("--speed için --demo veya --replay seç.")
    if args.inspect is not None and (args.record or args.export):
        parser.error("--inspect tek paket gösterir. Tam kayıt ve dışa aktarma için bu seçeneği kaldır.")
    if args.replay and args.record:
        parser.error("Ham kayıt için giriş olarak oyun veya demo seç.")
    if args.record and args.export and args.record.resolve() == args.export.resolve():
        parser.error("Kayıt ve JSONL için farklı dosyalar seç.")
    return args


def main():
    args = arguments()
    try:
        return run(args)
    except FileExistsError as error:
        print(f"Dosya zaten var, yeni bir ad seç · {error.filename}", file=sys.stderr)
    except (ValueError, OSError) as error:
        print(f"Pitwall · {error}", file=sys.stderr)
    except KeyboardInterrupt:
        return 130
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
