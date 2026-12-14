"""İkinci turu yarıda bırakıp çizgiye dönen, tekrar oynatılabilir test akışı."""

import argparse
from pathlib import Path

import capture
from layouts import Flashback
from protocol import decode
from send_demo import PLAYER, RATE, demo_groups, event


def restart_groups():
    groups = list(demo_groups())
    for i, group in enumerate(groups[:241]):
        attempt = []
        for raw in group:
            packet = decode(raw)
            if i >= 191 and packet.m_header.m_packetId == 2:
                packet.m_lapData[PLAYER].m_currentLapInvalid = 1
            attempt.append(bytes(packet))
        yield attempt
    # İlk denemeye ait bir kare geç geliyor. Yeni turda kullanılmamalı.
    yield [event(241, 120, "FLBK", Flashback(161, 80)), *groups[195]]
    for group in groups[161:]:
        retry = []
        for raw in group:
            packet = decode(raw)
            packet.m_header.m_overallFrameIdentifier += 81
            retry.append(bytes(packet))
        yield retry


def create(path):
    with path.open("xb") as stream:
        capture.start_recording(stream, True)
        for i, group in enumerate(restart_groups()):
            for raw in group:
                capture.write_packet(stream, round(i * 1e9 / RATE), raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    try:
        create(parser.parse_args().path)
    except OSError as error:
        parser.error(str(error))
