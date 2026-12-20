"""Send sample UDP packets to a local listener without running the game."""

import argparse
import math
import socket
import struct
import time

import layouts as wire
from protocol import CAR_SIZE, CAR_TELEMETRY_ID, DEFAULT_PORT, HOST, PACKET_FORMAT, PACKETS, TELEMETRY_SIZE

DEMO_FRAMES = 160
RATE = 20
PLAYER = 3
LAPS = (80000, 81600)
DRIVERS = ("Deniz", "Mert", "Ece", "Pilot")


def demo_packet(frame: int) -> bytes:
    # The first car is a rival. The player occupies the fourth slot.
    player_index = PLAYER
    header = struct.pack(
        "<HBBBBBQfIIBB", PACKET_FORMAT, 25, 1, 0, 1, CAR_TELEMETRY_ID,
        1234, frame / 20, frame, frame, player_index, 255,
    )
    packet = bytearray(TELEMETRY_SIZE)
    packet[:len(header)] = header
    # Speed, throttle, steering, brake, clutch, gear.
    struct.pack_into("<HfffBb", packet, len(header), 270, 1.0, 0, 0, 0, 8)

    # Simulate acceleration, braking and exits from left and right turns in eight seconds.
    brake = steer = 0.0
    drs = 0
    if frame <= 80:
        speed = 120 + frame
        throttle = min(frame / 20, 1.0)
        drs = int(frame > 40)
    elif frame <= 100:
        speed = 200 - (frame - 80) * 4
        throttle = 0.0
        brake = min(0.9, (101 - frame) / 10)
    else:
        progress = (frame - 100) / 60
        speed = 120 + round(30 * progress)
        throttle = 0.3 + 0.7 * progress
        steer = -0.5 * math.sin(2 * math.pi * progress)

    if speed < 145:
        gear = 3
    elif speed < 180:
        gear = 4
    else:
        gear = 5
    rpm = speed * {3: 80, 4: 65, 5: 55}[gear]
    offset = len(header) + player_index * CAR_SIZE
    struct.pack_into("<HfffBbHB", packet, offset, speed, throttle, steer, brake, 0, gear, rpm, drs)

    # Use EA wheel order (RL, RR, FL, FR) with distinct values for each tyre.
    warmup = frame // 40
    front_heat = round(brake * 8)
    surface = (97 + warmup, 95 + warmup, 93 + front_heat, 91 + front_heat)
    inner = (92 + warmup, 90 + warmup, 88 + warmup, 86 + warmup)
    struct.pack_into("<4B4B", packet, offset + 30, *surface, *inner)
    struct.pack_into("<4H", packet, offset + 22, 380, 365, 470 + front_heat * 60, 460 + front_heat * 60)
    struct.pack_into("<H4f", packet, offset + 38, 104, 21.3, 21.4, 23.1, 23.2)
    return bytes(packet)


def make_packet(kind: int, frame: int, elapsed: float):
    packet = PACKETS[kind].layout()
    packet.m_header = wire.PacketHeader(
        PACKET_FORMAT, 25, 1, 0, 1, kind, 1234, elapsed, frame, frame, PLAYER, 255,
    )
    return packet


def event(frame, elapsed, code, details=None):
    packet = make_packet(3, frame, elapsed)
    packet.m_eventStringCode = code.encode("ascii")
    if details is not None:
        payload = bytes(details)
        packet.m_eventDetails[:len(payload)] = payload
    return bytes(packet)


def grid_packets():
    lobby = make_packet(9, 0, 0)
    participants = make_packet(4, 0, 0)
    lobby.m_numPlayers = participants.m_numActiveCars = len(DRIVERS)
    for i, name in enumerate(DRIVERS):
        driver = participants.m_participants[i]
        player = lobby.m_lobbyPlayers[i]
        driver.m_name = player.m_name = name.encode("utf-8")
        driver.m_raceNumber = player.m_carNumber = 31 + i
        driver.m_teamId = player.m_teamId = i
        driver.m_yourTelemetry = player.m_yourTelemetry = 1
        driver.m_numColours = 1
        driver.m_liveryColours[0] = wire.LiveryColour(28, 180, 160)
        player.m_readyStatus = 1
    yield bytes(lobby)
    yield event(0, 0, "SSTA")
    yield bytes(participants)
    setup = make_packet(5, 0, 0)
    car = setup.m_carSetupData[PLAYER]
    car.m_frontWing, car.m_rearWing = 25, 23
    car.m_frontCamber, car.m_rearCamber = -3.2, -1.6
    car.m_frontLeftTyrePressure = car.m_frontRightTyrePressure = 23.0
    car.m_rearLeftTyrePressure = car.m_rearRightTyrePressure = 21.0
    car.m_brakeBias, car.m_brakePressure, car.m_fuelLoad = 55, 100, 8.5
    yield bytes(setup)
    # Combine packets from several game modes in one test stream.
    trial = make_packet(14, 0, 0)
    for record, duration in zip((trial.m_playerSessionBestDataSet, trial.m_personalBestDataSet,
                                 trial.m_rivalDataSet), (80000, 79500, 79250)):
        record.m_carIdx, record.m_teamId, record.m_valid = PLAYER, 3, 1
        record.m_lapTimeInMS = duration
        record.m_sector1TimeInMS = record.m_sector2TimeInMS = 26000
        record.m_sector3TimeInMS = duration - 52000
    yield bytes(trial)


def slow_packets(frame, elapsed, lap, wear):
    session = make_packet(1, frame, elapsed)
    session.m_trackId, session.m_sessionType, session.m_trackLength = -1, 15, 3500
    session.m_totalLaps = len(LAPS)
    session.m_trackTemperature, session.m_airTemperature = 34, 24
    # Sectors 2 and 3 start at steps 52 and 104 on both laps.
    session.m_sector2LapDistanceStart = 3500 * 52 / DEMO_FRAMES
    session.m_sector3LapDistanceStart = 3500 * 104 / DEMO_FRAMES
    session.m_pitSpeedLimit, session.m_numWeatherForecastSamples = 80, 1
    session.m_weatherForecastSamples[0] = wire.WeatherForecastSample(15, 5, 1, 33, 1, 24, 2, 8)
    yield bytes(session)

    damage = make_packet(10, frame, elapsed)
    car = damage.m_carDamageData[PLAYER]
    car.m_tyresWear[:] = (wear + 1, wear, wear + 2.5, wear + 1.5)
    car.m_frontLeftWingDamage = 2
    yield bytes(damage)

    sets = make_packet(12, frame, elapsed)
    sets.m_carIdx, sets.m_fittedIdx = PLAYER, 0
    # Actual and visual compounds, wear, availability, session, life, recommendation, delta, fitted.
    sets.m_tyreSetData[0] = wire.TyreSetData(18, 17, int(wear), 1, 0, 18, 22, 0, 1)
    sets.m_tyreSetData[1] = wire.TyreSetData(17, 16, 0, 1, 0, 13, 13, -460, 0)
    sets.m_tyreSetData[2] = wire.TyreSetData(19, 18, 4, 1, 0, 24, 26, 310, 0)
    sets.m_tyreSetData[3] = wire.TyreSetData(17, 16, 83, 0, 0, 0, 13, 950, 0)
    yield bytes(sets)

    history = make_packet(11, frame, elapsed)
    history.m_carIdx = PLAYER
    history.m_numLaps = min(len(LAPS), lap + 1)
    history.m_numTyreStints = 1
    history.m_tyreStintsHistoryData[0] = wire.TyreStintHistoryData(255, 18, 17)
    if lap:
        history.m_bestLapTimeLapNum = 1
    positions = make_packet(15, frame, elapsed)
    positions.m_numLaps = lap
    for i, duration in enumerate(LAPS[:lap]):
        history.m_lapHistoryData[i] = wire.LapHistoryData(
            duration, 26000, 0, duration - 54000, 0, 28000, 0, 15,
        )
        positions.m_positionForVehicleIdx[i][:4] = (1, 3, 4, 2)
    yield bytes(history)
    yield bytes(positions)


def demo_groups():
    """Emit packets from the same frame together on an accelerated race clock."""
    yield list(grid_packets())
    frame = 0
    for lap, duration in enumerate(LAPS):
        for step in range(DEMO_FRAMES):
            frame += 1
            progress = step / DEMO_FRAMES
            # The 1.6-second loss on lap two occurs under braking.
            loss = (duration - LAPS[0]) * min(1.0, max(0.0, (step - 75) / 25))
            lap_ms = round(progress * LAPS[0] + loss)
            elapsed = (sum(LAPS[:lap]) + lap_ms) / 1000
            wear = 4 + 3 * (lap + progress)
            group = []
            if step % 10 == 0:
                group.extend(slow_packets(frame, elapsed, lap, wear))
            if step == 40:
                group.append(event(frame, elapsed, "DRSE"))
            if step == 80:
                group.append(event(frame, elapsed, "DRSD", wire.DRSDisabled(2)))
            if step == 120 and lap == 0:
                group.append(event(frame, elapsed, "OVTK", wire.Overtake(PLAYER, 1)))

            tele = wire.PacketCarTelemetryData.from_buffer_copy(demo_packet(step + 1))
            tele.m_header = make_packet(6, frame, elapsed).m_header
            car = tele.m_carTelemetryData[PLAYER]
            if lap and 75 <= step < 100:
                car.m_speed -= 10
                car.m_throttle = 0
                car.m_brake = max(car.m_brake, 0.4)
                car.m_drs = 0

            timing = make_packet(2, frame, elapsed)
            driver = timing.m_lapData[PLAYER]
            driver.m_currentLapNum, driver.m_carPosition = lap + 1, 2
            driver.m_resultStatus, driver.m_driverStatus = 2, 1
            driver.m_currentLapTimeInMS, driver.m_lastLapTimeInMS = lap_ms, LAPS[0] if lap else 0
            driver.m_lapDistance = progress * 3500
            driver.m_totalDistance = (lap + progress) * 3500
            driver.m_sector = int(lap_ms >= 26000) + int(lap_ms >= duration - 28000)
            if driver.m_sector >= 1:
                driver.m_sector1TimeMSPart = 26000
            if driver.m_sector >= 2:
                driver.m_sector2TimeMSPart = duration - 54000

            status = make_packet(7, frame, elapsed)
            engine = status.m_carStatusData[PLAYER]
            engine.m_fuelInTank, engine.m_fuelCapacity = 8.5 - 1.6 * (lap + progress), 110
            engine.m_fuelRemainingLaps = 2.3
            engine.m_maxRPM, engine.m_maxGears, engine.m_frontBrakeBias = 15000, 8, 55
            engine.m_actualTyreCompound, engine.m_visualTyreCompound = 18, 17
            engine.m_tyresAgeLaps, engine.m_drsAllowed = lap + 2, car.m_drs
            engine.m_ersStoreEnergy = 3200000 - progress * 800000
            engine.m_ersDeployedThisLap = progress * 1100000

            motion = make_packet(0, frame, elapsed)
            body = motion.m_carMotionData[PLAYER]
            body.m_worldPositionX = 510 * math.sin(progress * math.tau)
            body.m_worldPositionZ = 420 * math.cos(progress * math.tau)
            body.m_gForceLateral = car.m_steer * 4
            body.m_gForceLongitudinal = car.m_throttle - 3 * car.m_brake
            extended = make_packet(13, frame, elapsed)
            extended.m_wheelSpeed[:] = (car.m_speed / 3.6,) * 4
            extended.m_frontWheelsAngle = car.m_steer * 0.4
            extended.m_wheelCamber[:] = (-0.02, -0.02, -0.04, -0.04)
            group.extend(map(bytes, (motion, timing, status, extended, tele)))
            yield group

    frame += 1
    elapsed = sum(LAPS) / 1000
    final = make_packet(8, frame, elapsed)
    final.m_numCars = len(DRIVERS)
    for index, position in enumerate((1, 3, 4, 2)):
        result = final.m_classificationData[index]
        result.m_position, result.m_numLaps, result.m_resultStatus = position, 2, 3
        result.m_totalRaceTime = elapsed + position - 2
        result.m_bestLapTimeInMS = LAPS[0] + (position - 2) * 250
        result.m_numTyreStints, result.m_tyreStintsEndLaps[0] = 1, 2
        result.m_tyreStintsActual[0], result.m_tyreStintsVisual[0] = 18, 17
    yield [*slow_packets(frame, elapsed, len(LAPS), 10), event(frame, elapsed, "CHQF"),
           bytes(final), event(frame, elapsed, "SEND")]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535.")

    total = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        start = time.monotonic()
        for tick, packets in enumerate(demo_groups()):
            time.sleep(max(0, start + tick / RATE - time.monotonic()))
            for packet in packets:
                sender.sendto(packet, (HOST, args.port))
                total += 1
    print(f"Sent {total} sample packets to {HOST}:{args.port}.")


if __name__ == "__main__":
    main()
