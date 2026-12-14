"""Ham UDP verisi. Her kaydın zamanı dosyanın başına göre nanosaniyedir."""

import struct
from typing import BinaryIO, Iterator

MAGIC = b"PITWALL\x01"
ENTRY = struct.Struct("<QH")


def start_recording(stream: BinaryIO, demo: bool) -> None:
    stream.write(MAGIC + bytes([demo]))


def write_packet(stream: BinaryIO, elapsed_ns: int, data: bytes) -> None:
    stream.write(ENTRY.pack(elapsed_ns, len(data)) + data)


def read_header(stream: BinaryIO) -> bool:
    if stream.read(len(MAGIC)) != MAGIC:
        raise ValueError("Pitwall v1 kayıt başlığı bulunamadı.")
    source = stream.read(1)
    if source not in (b"\x00", b"\x01"):
        raise ValueError("Kayıt kaynağı eksik veya geçersiz.")
    return source == b"\x01"


def entries(stream: BinaryIO) -> Iterator[tuple[int, bytes]]:
    previous = 0
    while prefix := stream.read(ENTRY.size):
        if len(prefix) != ENTRY.size:
            raise ValueError("Son paketin zaman veya uzunluk alanı eksik.")
        elapsed, size = ENTRY.unpack(prefix)
        if elapsed < previous:
            raise ValueError("Kayıttaki paket zamanları geriye gidiyor.")
        previous = elapsed
        data = stream.read(size)
        if len(data) != size:
            raise ValueError(f"Kayıt yarım kalmış. Son paketin {size - len(data)} baytı eksik.")
        yield elapsed, data
