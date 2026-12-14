"""F1 25'in UDP paket başlıklarını terminalde gösterir."""

import argparse
import socket
import struct
import time


HOST = "127.0.0.1"
DEFAULT_PORT = 20777
PACKET_FORMAT = 2025
HEADER_SIZE = 29
# Little-endian: 2 bayt format, 3 bayt oyun bilgisi, 1 bayt sürüm, 1 bayt paket ID.
HEADER_PREFIX = struct.Struct("<H3xBB")
PACKET_NAMES = {
    0: "Motion",
    1: "Session",
    2: "Lap Data",
    3: "Event",
    4: "Participants",
    5: "Car Setups",
    6: "Car Telemetry",
    7: "Car Status",
    8: "Final Classification",
    9: "Lobby Info",
    10: "Car Damage",
    11: "Session History",
    12: "Tyre Sets",
    13: "Motion Ex",
    14: "Time Trial",
    15: "Lap Positions",
}


def listen(port: int) -> None:
    seen_packets = set()
    seen_other_formats = set()
    total = matching = short = other_format = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind((HOST, port))
        receiver.settimeout(0.25)
        print(f"UDP {HOST}:{port} dinleniyor. Beklenen format: {PACKET_FORMAT}.", flush=True)
        print("Paket bekleniyor. Çıkmak için Ctrl+C.", flush=True)

        report_at = time.monotonic() + 1
        previous_total = 0
        was_receiving = False

        while True:
            try:
                # Bir recvfrom çağrısı, tek bir UDP datagramı döndürür.
                data, _sender = receiver.recvfrom(65535)
            except socket.timeout:
                pass
            else:
                total += 1
                size = len(data)
                if size < HEADER_SIZE:
                    short += 1
                else:
                    packet_format, version, packet_id = HEADER_PREFIX.unpack_from(data)
                    if packet_format != PACKET_FORMAT:
                        other_format += 1
                        if packet_format not in seen_other_formats:
                            seen_other_formats.add(packet_format)
                            print(f"Format {packet_format} geldi. Oyunda UDP Format = {PACKET_FORMAT} seç.", flush=True)
                    else:
                        matching += 1
                        kind = (packet_id, version, size)
                        if kind not in seen_packets:
                            seen_packets.add(kind)
                            name = PACKET_NAMES.get(packet_id, "Bilinmeyen tür")
                            print(f"ID {packet_id}: {name} | format {packet_format} | v{version} | {size} bayt", flush=True)

            now = time.monotonic()
            if now >= report_at:
                received = total - previous_total
                if received:
                    print(
                        f"Toplam {total} paket (+{received}) | "
                        f"2025 başlığı {matching} | kısa {short} | farklı format {other_format}",
                        flush=True,
                    )
                elif was_receiving:
                    print("Yeni paket bekleniyor.", flush=True)
                previous_total = total
                was_receiving = received > 0
                report_at = now + 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"UDP portu (varsayılan: {DEFAULT_PORT})")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port 1 ile 65535 arasında olmalı.")

    try:
        listen(args.port)
    except KeyboardInterrupt:
        print("\nDinleyici durduruldu.")
    except OSError as error:
        parser.exit(1, f"UDP {HOST}:{args.port} hatası: {error}\n")


if __name__ == "__main__":
    main()
