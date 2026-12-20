"""Pitwall live terminal view."""

import os
import math
import shutil
import sys
from typing import TYPE_CHECKING

from protocol import CAR_COUNT, PACKETS

if TYPE_CHECKING:
    from protocol import PlayerTelemetry

TRACKS = {
    0: "Melbourne", 2: "Shanghai", 3: "Bahrain", 4: "Barcelona", 5: "Monaco",
    6: "Montreal", 7: "Silverstone", 9: "Hungaroring", 10: "Spa", 11: "Monza",
    12: "Singapore", 13: "Suzuka", 14: "Abu Dhabi", 15: "Austin", 16: "São Paulo",
    17: "Austria", 19: "Mexico", 20: "Baku", 26: "Zandvoort", 27: "Imola",
    29: "Jeddah", 30: "Miami", 31: "Las Vegas", 32: "Lusail",
    39: "Silverstone (Reverse)", 40: "Austria (Reverse)", 41: "Zandvoort (Reverse)",
}
COMPOUNDS = {7: "Inter", 8: "Wet", 16: "Soft", 17: "Medium", 18: "Hard"}
ACTUAL = {16: "C5", 17: "C4", 18: "C3", 19: "C2", 20: "C1", 21: "C0", 22: "C6"}


def compound(tyre) -> str:
    code = tyre.m_visualTyreCompound
    return COMPOUNDS.get(code, f"#{code}")


def lap_time(ms: int) -> str:
    if not ms:
        return "—"
    minutes, rest = divmod(ms, 60000)
    return f"{minutes}:{rest // 1000:02d}.{rest % 1000:03d}"


def tyre_inventory(packet) -> list[str]:
    if packet is None:
        return ["Waiting for tyre sets."]
    rows = ["Set    Compound     Wear    Laps left   Delta (ms)   Status"]
    for i, tyre in enumerate(packet.m_tyreSetData):
        if not tyre.m_actualTyreCompound and not tyre.m_visualTyreCompound:
            continue
        fitted = tyre.m_fitted or packet.m_fittedIdx == i
        status = "Fitted" if fitted else ("Ready" if tyre.m_available else "Unavailable")
        name = f"{compound(tyre)} {ACTUAL.get(tyre.m_actualTyreCompound, '')}".strip()
        rows.append(f"{i:>3}    {name:<12} {tyre.m_wear:>3}% {tyre.m_lifeSpan:>10}"
                    f"     {tyre.m_lapDeltaTime:>+5}          {status}")
    return rows if len(rows) > 1 else ["No tyre set data in this mode."]


def format_dashboard(state, now, mode, source):
    rows = [f"{source}  |  {state.summary()}"]
    if now - state.last_error_at < 3:
        rows.append(state.last_error)
    if mode == "headers":
        rows.extend(f"ID {kind:2d}  {spec.name:<22} {spec.size:>4} bytes   {state.counts[kind]:>6}"
                    for kind, spec in PACKETS.items())
        return "\n".join(rows)
    if mode == "tyres":
        return "\n".join(rows + tyre_inventory(state.get(12, now)))

    index = state.player
    if index is None or index >= CAR_COUNT:
        return "\n".join(rows + ["Waiting for the player car."])
    tele = state.get(6, now)
    if mode == "compact" and tele:
        return format_telemetry(state.sample, compact=True)
    if session := state.get(1, now):
        track = TRACKS.get(session.m_trackId, f"Track #{session.m_trackId}")
        if session.m_trackId == -1:
            track = "Demo circuit" if "DEMO" in source else "Unknown track"
        rows.append(f"{track}  |  Track {session.m_trackTemperature} °C  |  Air {session.m_airTemperature} °C"
                    f"  |  Car #{index}")
    if timing := state.get(2, now):
        lap = timing.m_lapData[index]
        valid = "  INVALID" if lap.m_currentLapInvalid else ""
        if state.partial_lap == lap.m_currentLapNum:
            valid = "  REWOUND"
        rows.append(f"P{lap.m_carPosition}  |  Lap {lap.m_currentLapNum}  S{lap.m_sector + 1}"
                    f"  |  {lap_time(lap.m_currentLapTimeInMS)}  |  Last lap {lap_time(lap.m_lastLapTimeInMS)}{valid}")
    if history := state.get(11, now):
        best = history.m_bestLapTimeLapNum
        if 1 <= best <= min(history.m_numLaps, 100):
            record = history.m_lapHistoryData[best - 1]
            sectors = [record.m_sector1TimeMinutesPart * 60000 + record.m_sector1TimeMSPart,
                       record.m_sector2TimeMinutesPart * 60000 + record.m_sector2TimeMSPart,
                       record.m_sector3TimeMinutesPart * 60000 + record.m_sector3TimeMSPart]
            rows.append(f"Best lap {lap_time(record.m_lapTimeInMS)}  |  S1–3  " +
                        "  ".join(lap_time(value) for value in sectors))
    if tele:
        rows.append(format_telemetry(state.sample))
    else:
        rows.append("Car Telemetry stream interrupted." if state.sample else "Waiting for Car Telemetry.")
    if status := state.get(7, now):
        car = status.m_carStatusData[index]
        fuel = f"{car.m_fuelInTank:.2f} kg" if math.isfinite(car.m_fuelInTank) else "—"
        energy = f"{car.m_ersStoreEnergy / 1e6:.2f} MJ" if math.isfinite(car.m_ersStoreEnergy) else "—"
        rows.append(f"{compound(car)} · {car.m_tyresAgeLaps} lap{'s' if car.m_tyresAgeLaps != 1 else ''}  |  Fuel {fuel}  |  ERS {energy}")
    if damage := state.get(10, now):
        car = damage.m_carDamageData[index]
        wear = "  ".join(f"{car.m_tyresWear[i]:.1f}" if math.isfinite(car.m_tyresWear[i]) else "—"
                         for i in (2, 3, 0, 1))
        rows.append(f"Wear % (FL, FR, RL, RR)   {wear}")
        rows.append(f"Wing damage %   Front left {car.m_frontLeftWingDamage}   "
                    f"Front right {car.m_frontRightWingDamage}   Rear {car.m_rearWingDamage}")
    if sets := state.get(12, now):
        ready = [f"{compound(t)} {t.m_wear}%" for i, t in enumerate(sets.m_tyreSetData)
                 if t.m_available and not t.m_fitted and i != sets.m_fittedIdx]
        if ready:
            rows.append(f"Spare sets ready ({len(ready)})   " + " · ".join(ready[:3]) +
                        (" …" if len(ready) > 3 else ""))
    if state.event:
        rows.append(f"Last event   {state.event}")
    if final := state.get(8, now):
        result = final.m_classificationData[index]
        if result.m_position:
            rows.append(f"Result   P{result.m_position}   |   {result.m_numLaps} laps   |   {result.m_points} points")
    return "\n".join(rows)


def pedal_bar(value: float) -> str:
    filled = round(value * 20)
    bar = "#" * filled + "." * (20 - filled)
    label = f"{value * 100:.0f}%"
    return f"[{bar}] {label:>4}"


def steering_bar(value: float) -> str:
    percent = round(abs(value) * 100)
    steps = round(abs(value) * 10)
    left = "<" * steps if value < 0 else ""
    right = ">" * steps if value > 0 else ""
    direction = "Left" if value < 0 else "Right"
    label = f"{direction} {percent}%" if percent else "Centre"
    return f"[{left:.>10}|{right:.<10}] {label}"


def format_telemetry(sample: "PlayerTelemetry", compact: bool = False) -> str:
    gear = {-1: "R", 0: "N"}.get(sample.gear, str(sample.gear))
    speed_gear = f"Speed {sample.speed_kmh:3d} km/h | Gear {gear}"
    if compact:
        return f"{speed_gear} | Throttle {sample.throttle * 100:.0f}%"

    drs = "Open" if sample.drs else "Closed"
    surface = sample.surface_c
    inner = sample.inner_c
    return "\n".join([
        f"{speed_gear} | Engine {sample.engine_rpm:5d} rpm | DRS {drs}",
        f"Throttle     {pedal_bar(sample.throttle)}",
        f"Brake        {pedal_bar(sample.brake)}",
        f"Steering     {steering_bar(sample.steer)}",
        "",
        "Tyres (°C)    L surface  L inner   R surface  R inner",
        f"Front        {surface.front_left:10d}{inner.front_left:9d}"
        f"{surface.front_right:12d}{inner.front_right:9d}",
        f"Rear         {surface.rear_left:10d}{inner.rear_left:9d}"
        f"{surface.rear_right:12d}{inner.rear_right:9d}",
    ])


class LivePanel:
    """Refresh lines in place on a terminal and use plain text for redirected output."""

    def __init__(self) -> None:
        self.interactive = sys.stdout.isatty()
        self.previous = ""
        self.rows = 0
        self.windows_console = None

    def __enter__(self):
        if self.interactive and os.name == "nt":
            # Enable ANSI cursor movement on Windows.
            import ctypes
            import msvcrt

            kernel = ctypes.windll.kernel32
            handle = ctypes.c_void_p(msvcrt.get_osfhandle(sys.stdout.fileno()))
            mode = ctypes.c_ulong()
            if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
                self.interactive = bool(kernel.SetConsoleMode(handle, mode.value | 0x0004))
                if self.interactive:
                    self.windows_console = (kernel, handle, mode.value)
            else:
                self.interactive = False
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if self.windows_console:
            kernel, handle, mode = self.windows_console
            kernel.SetConsoleMode(handle, mode)

    def update(self, text: str) -> None:
        if text == self.previous:
            return
        self.previous = text
        if not self.interactive:
            print(text, flush=True)
            return

        # Return to the first row and clear any leftover lines if the view shrinks.
        width = max(1, shutil.get_terminal_size().columns - 1)
        lines = []
        for line in text.splitlines():
            while len(line) > width:
                lines.append(line[:width])
                line = line[width:]
            lines.append(line)
        move_up = f"\033[{self.rows - 1}A" if self.rows > 1 else ""
        body = "\n".join(line + "\033[K" for line in lines)
        clear_below = "\033[J" if self.rows > len(lines) else ""
        sys.stdout.write("\r" + move_up + body + clear_below)
        sys.stdout.flush()
        self.rows = len(lines)
