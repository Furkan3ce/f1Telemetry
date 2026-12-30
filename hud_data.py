"""Prepare live data, a 20-second trace and eligible laps for the browser."""

from collections import deque
import math

from analyze import Run, history_times, sector_time
from protocol import CAR_COUNT, decode
from session_state import SessionState
from terminal_view import ACTUAL, TRACKS, compound


def finite(value, digits=1):
    return round(value, digits) if math.isfinite(value) else None


def lap_points(lap):
    """Keep the live and archived chart resolution identical, including the last sample."""
    stride = max(1, math.ceil(len(lap.points) / 800))
    points = lap.points[::stride]
    if points[-1] != lap.points[-1]:
        points.append(lap.points[-1])
    return [[round(p.distance, 2), p.ms, p.speed, round(p.throttle), round(p.brake)]
            for p in points]


class Dashboard:
    def __init__(self):
        self.state = SessionState()
        self.run = Run()
        self.trace = deque(maxlen=420)
        self.crossings = deque(maxlen=64)
        self.last_sector = None
        self.last_point = -1
        self.last_reset = None
        self.reset_label = ""

    def ingest(self, raw, now):
        state = self.state
        old_id = state.uid, state.player
        epoch = state.epoch
        try:
            packet = decode(raw)
            accepted = state.accept(packet, now)
            if old_id != (state.uid, state.player):
                self.run = Run()
            if state.epoch != epoch:
                self.trace.clear()
                self.crossings.clear()
                self.last_sector = None
                self.last_point = -1
                self.last_reset = now if state.action in ("restart", "partial") else None
                self.reset_label = state.event
            if not accepted:
                return
            self.run.consume(packet, state.action)
            if packet.m_header.m_packetId == 2 and state.player < CAR_COUNT:
                # Mark observed crossings only. Skip the first sample
                # at startup and after long gaps in the stream.
                row = packet.m_lapData[state.player]
                current = row.m_currentLapNum, row.m_sector + 1
                if self.last_sector:
                    before, previous_at = self.last_sector
                    expected = (before[0], before[1]+1) if before[1] < 3 else (before[0]+1, 1)
                    if before[0] and current == expected and now - previous_at < 1:
                        self.crossings.append([round(now, 3), current[1]])
                self.last_sector = (current, now) if current[1] <= 3 else None
            if packet.m_header.m_packetId == 6 and state.sample and now - self.last_point >= 0.045:
                if now - self.last_point > 1:
                    self.trace.clear()
                while self.trace and self.trace[0][0] < now - 20.1:
                    self.trace.popleft()
                car = state.sample
                self.trace.append([round(now, 3), car.speed_kmh, round(car.throttle * 100), round(car.brake * 100)])
                self.last_point = now
        except ValueError as error:
            state.reject(error, now)

    def snapshot(self, now):
        state = self.state
        reset = self.last_reset is not None and now - self.last_reset < 3
        result = dict(count=sum(state.counts.values()), rejected=state.rejected,
                      error=state.last_error if now - state.last_error_at < 4 else "",
                      event=self.reset_label if reset else state.event, trace=[], now=round(now, 3),
                      sets=[], wheels=[], reset=reset)
        idx = state.player
        if idx is None or idx >= CAR_COUNT:
            return result
        # Completed laps need session metadata even after the stream stops.
        if self.run.length:
            result.update(trackId=self.run.track, track=TRACKS.get(self.run.track), length=self.run.length,
                          boundaries=self.run.boundaries)
        if info := state.get(1, now):
            result.update(air=info.m_airTemperature, trackTemp=info.m_trackTemperature,
                          session=info.m_sessionType, total=info.m_totalLaps, weather=info.m_weather)
        if timing := state.get(2, now):
            row = timing.m_lapData[idx]
            n = row.m_currentLapNum
            result.update(lap=n, lapMs=row.m_currentLapTimeInMS, last=row.m_lastLapTimeInMS,
                          sector=row.m_sector + 1, position=row.m_carPosition,
                          invalid=bool(row.m_currentLapInvalid), rewound=state.partial_lap == n,
                          distance=finite(row.m_lapDistance, 0), pit=bool(row.m_pitStatus),
                          sectors=[sector_time(row, 1), sector_time(row, 2), None])
        if history := state.get(11, now):
            number = history.m_bestLapTimeLapNum
            if 1 <= number <= min(history.m_numLaps, 100):
                row = history.m_lapHistoryData[number - 1]
                if row.m_lapValidBitFlags & 1 and row.m_lapTimeInMS:
                    result.update(best=row.m_lapTimeInMS, bestSectors=history_times(row))
        if status := state.get(7, now):
            car = status.m_carStatusData[idx]
            result.update(fuel=finite(car.m_fuelInTank, 2), ers=finite(car.m_ersStoreEnergy / 1e6, 2),
                          drsAllowed=bool(car.m_drsAllowed), tyre=compound(car), age=car.m_tyresAgeLaps,
                          actual=ACTUAL.get(car.m_actualTyreCompound), maxRpm=car.m_maxRPM)
        if sets := state.get(12, now):
            for i, t in enumerate(sets.m_tyreSetData):
                if t.m_actualTyreCompound or t.m_visualTyreCompound:
                    result["sets"].append(dict(id=i, tyre=compound(t), actual=ACTUAL.get(t.m_actualTyreCompound),
                                               wear=t.m_wear, left=t.m_lifeSpan, delta=t.m_lapDeltaTime,
                                               fitted=bool(t.m_fitted or i == sets.m_fittedIdx), ready=bool(t.m_available)))
        if tele := state.get(6, now):
            car = tele.m_carTelemetryData[idx]
            result["crossings"] = [c for c in self.crossings if self.trace and c[0] >= self.trace[0][0]]
            result.update(speed=car.m_speed, gear=car.m_gear, rpm=car.m_engineRPM, drs=bool(car.m_drs),
                          throttle=round(car.m_throttle * 100), brake=round(car.m_brake * 100),
                          steer=round(car.m_steer * 100), trace=list(self.trace))
            damage = state.get(10, now)
            for i in (2, 3, 0, 1):
                wear = finite(damage.m_carDamageData[idx].m_tyresWear[i]) if damage else None
                result["wheels"].append(dict(surface=car.m_tyresSurfaceTemperature[i],
                                             inner=car.m_tyresInnerTemperature[i],
                                             psi=finite(car.m_tyresPressure[i]), wear=wear,
                                             brake=car.m_brakesTemperature[i]))
        if final := state.get(8, now):
            result["finished"] = bool(final.m_classificationData[idx].m_position)
        result["laps"] = self.laps(False)
        return result

    def laps(self, detail=True):
        rows = []
        for n, lap in sorted(self.run.laps.items()):
            # Avoid rebuilding the full chart on every live frame.
            issue = lap.issue(self.run.length) if detail else None
            row = dict(n=n, ms=lap.time_ms, tyre=lap.tyre, issue=issue,
                       valid=not issue if detail else bool(lap.time_ms and not (lap.invalid or lap.pit or lap.rewound)))
            if lap.time_ms and row["valid"]:
                row.update(splits=lap.splits(), derivedS3=lap.derived_s3)
            if detail and not issue:
                row["points"] = lap_points(lap)
            rows.append(row)
        return rows
