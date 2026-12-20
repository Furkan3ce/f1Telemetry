"""Raw UDP packets with timestamps in nanoseconds from the start of the recording."""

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
        raise ValueError("Missing Pitwall v1 recording header.")
    source = stream.read(1)
    if source not in (b"\x00", b"\x01"):
        raise ValueError("Missing or invalid recording source.")
    return source == b"\x01"


def entries(stream: BinaryIO) -> Iterator[tuple[int, bytes]]:
    previous = 0
    while prefix := stream.read(ENTRY.size):
        if len(prefix) != ENTRY.size:
            raise ValueError("Missing timestamp or length in the last packet.")
        elapsed, size = ENTRY.unpack(prefix)
        if elapsed < previous:
            raise ValueError("Packet timestamps go backwards in this recording.")
        previous = elapsed
        data = stream.read(size)
        if len(data) != size:
            raise ValueError(f"Truncated recording. The last packet is missing {size - len(data)} bytes.")
        yield elapsed, data
