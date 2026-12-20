"""Validate, decode and export F1 25 UDP packets in the 2025 format with named fields."""

import ctypes as ct
import math
from typing import NamedTuple

import layouts as wire

HOST = "127.0.0.1"
DEFAULT_PORT = 20777
PACKET_FORMAT = 2025
CAR_COUNT = 22
CAR_TELEMETRY_ID = 6
HEADER_SIZE = ct.sizeof(wire.PacketHeader)
CAR_SIZE = ct.sizeof(wire.CarTelemetryData)
TELEMETRY_SIZE = ct.sizeof(wire.PacketCarTelemetryData)


class PacketSpec(NamedTuple):
    name: str
    layout: type[wire.Record]
    size: int


# Check layouts against the EA v3 size table at startup.
PACKETS = {
    0: PacketSpec("Motion", wire.PacketMotionData, 1349),
    1: PacketSpec("Session", wire.PacketSessionData, 753),
    2: PacketSpec("Lap Data", wire.PacketLapData, 1285),
    3: PacketSpec("Event", wire.PacketEventData, 45),
    4: PacketSpec("Participants", wire.PacketParticipantsData, 1284),
    5: PacketSpec("Car Setups", wire.PacketCarSetupData, 1133),
    6: PacketSpec("Car Telemetry", wire.PacketCarTelemetryData, 1352),
    7: PacketSpec("Car Status", wire.PacketCarStatusData, 1239),
    8: PacketSpec("Final Classification", wire.PacketFinalClassificationData, 1042),
    9: PacketSpec("Lobby Info", wire.PacketLobbyInfoData, 954),
    10: PacketSpec("Car Damage", wire.PacketCarDamageData, 1041),
    11: PacketSpec("Session History", wire.PacketSessionHistoryData, 1460),
    12: PacketSpec("Tyre Sets", wire.PacketTyreSetsData, 231),
    13: PacketSpec("Motion Ex", wire.PacketMotionExData, 273),
    14: PacketSpec("Time Trial", wire.PacketTimeTrialData, 101),
    15: PacketSpec("Lap Positions", wire.PacketLapPositionsData, 1131),
}
for spec in PACKETS.values():
    if ct.sizeof(spec.layout) != spec.size:
        raise RuntimeError(f"{spec.name} must occupy {spec.size} bytes.")

# The final 12 bytes hold one of the event structures at a shared offset.
EVENTS = {
    "SSTA": ("Session started", None),
    "SEND": ("Session ended", None),
    "FTLP": ("Fastest lap", wire.FastestLap),
    "RTMT": ("Retirement", wire.Retirement),
    "DRSE": ("DRS enabled", None),
    "DRSD": ("DRS disabled", wire.DRSDisabled),
    "TMPT": ("Teammate in pits", wire.TeamMateInPits),
    "CHQF": ("Chequered flag", None),
    "RCWN": ("Race winner", wire.RaceWinner),
    "PENA": ("Penalty", wire.Penalty),
    "SPTP": ("Speed trap", wire.SpeedTrap),
    "STLG": ("Start lights", wire.StartLights),
    "LGOT": ("Lights out", None),
    "DTSV": ("Drive-through penalty served", wire.DriveThroughPenaltyServed),
    "SGSV": ("Stop-go penalty served", wire.StopGoPenaltyServed),
    "FLBK": ("Flashback", wire.Flashback),
    "BUTN": ("Button state", wire.Buttons),
    "RDFL": ("Red flag", None),
    "OVTK": ("Overtake", wire.Overtake),
    "SCAR": ("Safety car", wire.SafetyCar),
    "COLL": ("Collision", wire.Collision),
}


def decode(data: bytes) -> wire.Record:
    if len(data) < HEADER_SIZE:
        raise ValueError(f"Truncated header ({len(data)} bytes).")
    header = wire.PacketHeader.from_buffer_copy(data)
    if header.m_packetFormat != PACKET_FORMAT:
        raise ValueError(f"Received format {header.m_packetFormat}. Set UDP Format to 2025 in the game.")
    spec = PACKETS.get(header.m_packetId)
    if spec is None:
        raise ValueError(f"Unknown packet ID {header.m_packetId}.")
    if header.m_packetVersion != 1 or len(data) != spec.size:
        raise ValueError(f"{spec.name} v{header.m_packetVersion}, {len(data)} bytes. "
                         f"Expected v1, {spec.size} bytes.")
    if not math.isfinite(header.m_sessionTime):
        raise ValueError("Invalid session time.")
    return spec.layout.from_buffer_copy(data)


def event_details(packet: wire.PacketEventData) -> tuple[str, str, dict]:
    code = packet.m_eventStringCode.decode("ascii", "replace")
    if code not in EVENTS:
        return code, "Unknown event", {"rawHex": bytes(packet.m_eventDetails).hex()}
    label, layout = EVENTS[code]
    details = as_data(layout.from_buffer_copy(packet.m_eventDetails)) if layout else {}
    return code, label, details


def as_data(value):
    """Convert fixed arrays, nested records and UTF-8 names to JSON values."""
    if isinstance(value, wire.PacketEventData):
        code, label, details = event_details(value)
        return {"m_header": as_data(value.m_header), "m_eventStringCode": code,
                "eventName": label, "m_eventDetails": details}
    if isinstance(value, wire.Record):
        return {name: as_data(getattr(value, name)) for name, _ in value._fields_}
    if isinstance(value, ct.Array):
        return [as_data(item) for item in value]
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace")
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def packet_dict(packet: wire.Record) -> dict:
    kind = packet.m_header.m_packetId
    return {"packetName": PACKETS[kind].name, **as_data(packet)}


class WheelTemperatures(NamedTuple):
    rear_left: int
    rear_right: int
    front_left: int
    front_right: int


class PlayerTelemetry(NamedTuple):
    speed_kmh: int
    throttle: float
    gear: int
    steer: float
    brake: float
    engine_rpm: int
    drs: bool
    surface_c: WheelTemperatures
    inner_c: WheelTemperatures


def player_sample(packet: wire.PacketCarTelemetryData) -> PlayerTelemetry:
    index = packet.m_header.m_playerCarIndex
    if index >= CAR_COUNT:
        raise ValueError(f"Player car not found (index {index}).")
    car = packet.m_carTelemetryData[index]
    if not 0 <= car.m_throttle <= 1 or not -1 <= car.m_gear <= 8:
        raise ValueError("Invalid throttle or gear value.")
    if not -1 <= car.m_steer <= 1 or not 0 <= car.m_brake <= 1 or car.m_drs not in (0, 1):
        raise ValueError("Invalid steering, brake or DRS value.")
    return PlayerTelemetry(
        car.m_speed, car.m_throttle, car.m_gear, car.m_steer, car.m_brake,
        car.m_engineRPM, bool(car.m_drs),
        WheelTemperatures(*car.m_tyresSurfaceTemperature),
        WheelTemperatures(*car.m_tyresInnerTemperature),
    )


def read_player_telemetry(data: bytes) -> PlayerTelemetry | None:
    """Read one car as shown in lessons 2 and 3."""
    if len(data) < HEADER_SIZE or data[6] != CAR_TELEMETRY_ID:
        return None
    return player_sample(decode(data))
