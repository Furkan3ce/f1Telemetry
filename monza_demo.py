"""Build a synthetic Monza race or practice replay with a known S2 loss."""

import argparse
from pathlib import Path

import capture
import layouts as wire
from protocol import decode
from race_reference import fastest_lap
from send_demo import DEMO_FRAMES, PLAYER, demo_packet, event, make_packet, slow_packets

LENGTH = 5793
LOSS = 600


def monza_groups(*, practice=False):
    race = fastest_lap(11, LENGTH)
    penalty = LOSS * 2 if practice else LOSS
    s1, s2, s3 = race.splits
    # The demo infers its markers from the recording. Live sessions supply their own.
    starts = [next(p[0] for p in race.points if p[1] >= ms) for ms in (s1, s1 + s2)]
    samples = race.points[:-1:3] + [race.points[-1]]
    for frame, (distance, ms, speed, throttle, brake) in enumerate(samples, 1):
        # Stretch a 12-second section by 5% or 10% and reduce speed accordingly.
        loss = round(penalty * min(1, max(0, (ms - 32000) / 12000)))
        elapsed = (ms + loss) / 1000
        group = []
        if frame == 1:
            group.append(event(0, 0, "SSTA"))
        if frame % 10 == 1:
            for raw in slow_packets(frame, elapsed, 0, 4):
                packet = decode(raw)
                if packet.m_header.m_packetId == 1:
                    packet.m_trackId, packet.m_trackLength, packet.m_totalLaps = 11, LENGTH, 1
                    if practice:
                        packet.m_sessionType = 1
                    packet.m_sector2LapDistanceStart, packet.m_sector3LapDistanceStart = starts
                group.append(bytes(packet))

        timing = make_packet(2, frame, elapsed)
        row = timing.m_lapData[PLAYER]
        row.m_currentLapNum, row.m_carPosition, row.m_driverStatus = 1, 1, 1
        row.m_currentLapTimeInMS = ms + loss
        row.m_lapDistance = row.m_totalDistance = distance
        row.m_sector = sum(distance >= start for start in starts)
        if row.m_sector >= 1:
            row.m_sector1TimeMSPart = s1
        if row.m_sector == 2:
            row.m_sector2TimeMSPart = s2 + penalty

        status = make_packet(7, frame, elapsed)
        engine = status.m_carStatusData[PLAYER]
        engine.m_actualTyreCompound, engine.m_visualTyreCompound = 18, 17
        engine.m_fuelInTank, engine.m_maxRPM = 8.5 - distance / LENGTH * 1.6, 15000
        engine.m_ersStoreEnergy = 3000000
        tele = wire.PacketCarTelemetryData.from_buffer_copy(demo_packet(1 + int(distance / LENGTH * (DEMO_FRAMES - 1))))
        tele.m_header = make_packet(6, frame, elapsed).m_header
        car = tele.m_carTelemetryData[PLAYER]
        slower = 0 < loss < penalty
        car.m_speed = round(speed / (1 + penalty / 12000)) if slower else speed
        car.m_throttle = throttle / 100 * ((.7 if practice else .85) if slower else 1)
        car.m_brake, car.m_drs = brake / 125, 0
        car.m_gear = min(8, max(1, car.m_speed // 40 + 1))
        car.m_engineRPM = 9000 + car.m_speed % 40 * 80
        group.extend(map(bytes, (status, timing, tele)))
        yield ms + loss, group

    history = make_packet(11, frame + 1, elapsed)
    history.m_carIdx, history.m_numLaps, history.m_bestLapTimeLapNum = PLAYER, 1, 1
    history.m_lapHistoryData[0] = wire.LapHistoryData(race.ms + penalty, s1, 0, s2 + penalty, 0, s3, 0, 15)
    final = make_packet(8, frame + 1, elapsed)
    final.m_numCars = PLAYER + 1
    final.m_classificationData[PLAYER].m_position = 1
    final.m_classificationData[PLAYER].m_numLaps = 1
    yield race.ms + penalty, [bytes(history), bytes(final), event(frame + 1, elapsed, "SEND")]


def create(path, *, practice=False):
    with path.open("xb") as stream:
        capture.start_recording(stream, True)
        for ms, packets in monza_groups(practice=practice):
            for packet in packets:
                if practice:
                    sample = decode(packet)
                    sample.m_header.m_sessionUID = 4321
                    packet = bytes(sample)
                capture.write_packet(stream, ms * 100_000, packet)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--practice", action="store_true", help="Create the library practice sample")
    try:
        args = parser.parse_args()
        create(args.path, practice=args.practice)
    except (OSError, ValueError) as error:
        parser.error(str(error))
