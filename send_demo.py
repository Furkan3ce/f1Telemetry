"""Oyun olmadan yerel dinleyiciye örnek UDP paketleri gönderir."""

import socket
import struct
import time

from listen_udp import DEFAULT_PORT, HOST, PACKET_FORMAT


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        for frame in range(1, 41):
            # Format, oyun yılı, oyun sürümü, paket sürümü, paket ID'si,
            # seans kimliği, seans süresi, iki kare sayacı, iki araç indeksi.
            header = struct.pack(
                "<HBBBBBQfIIBB", PACKET_FORMAT, 25, 1, 0, 1, 6,
                1234, frame / 20, frame, frame, 0, 255,
            )
            # Car Telemetry v1 toplam 1352 bayt. Bu demoda gövde örnek veri.
            packet = header.ljust(1352, b"\x00")
            sender.sendto(packet, (HOST, DEFAULT_PORT))
            time.sleep(0.05)

    print(f"{HOST}:{DEFAULT_PORT} adresine 40 örnek paket gönderildi.")


if __name__ == "__main__":
    main()
