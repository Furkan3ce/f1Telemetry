"""F1 25'in 2025 paketlerini doğrula, oku ve alan adlarıyla dışarı aktar."""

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


# Boyutlar EA v3 tablosundan gelir. Yerleşim hatalarını uygulama açılırken yakala.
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
        raise RuntimeError(f"{spec.name} alanları {spec.size} bayt olmalı.")

# Olayın son 12 baytı aynı konumu paylaşan farklı yapılardan birini taşır.
EVENTS = {
    "SSTA": ("Seans başladı", None),
    "SEND": ("Seans bitti", None),
    "FTLP": ("En hızlı tur", wire.FastestLap),
    "RTMT": ("Yarış dışı", wire.Retirement),
    "DRSE": ("DRS etkin", None),
    "DRSD": ("DRS devre dışı", wire.DRSDisabled),
    "TMPT": ("Takım arkadaşı pitte", wire.TeamMateInPits),
    "CHQF": ("Damalı bayrak", None),
    "RCWN": ("Yarış galibi", wire.RaceWinner),
    "PENA": ("Ceza", wire.Penalty),
    "SPTP": ("Hız ölçümü", wire.SpeedTrap),
    "STLG": ("Start ışıkları", wire.StartLights),
    "LGOT": ("Işıklar söndü", None),
    "DTSV": ("Pit geçiş cezası tamamlandı", wire.DriveThroughPenaltyServed),
    "SGSV": ("Dur-kalk cezası tamamlandı", wire.StopGoPenaltyServed),
    "FLBK": ("Zaman geri alındı", wire.Flashback),
    "BUTN": ("Tuş durumu", wire.Buttons),
    "RDFL": ("Kırmızı bayrak", None),
    "OVTK": ("Geçiş", wire.Overtake),
    "SCAR": ("Güvenlik aracı", wire.SafetyCar),
    "COLL": ("Temas", wire.Collision),
}


def decode(data: bytes) -> wire.Record:
    if len(data) < HEADER_SIZE:
        raise ValueError(f"Kısa başlık ({len(data)} bayt).")
    header = wire.PacketHeader.from_buffer_copy(data)
    if header.m_packetFormat != PACKET_FORMAT:
        raise ValueError(f"Format {header.m_packetFormat} geldi. Oyunda UDP Format = 2025 seç.")
    spec = PACKETS.get(header.m_packetId)
    if spec is None:
        raise ValueError(f"Bilinmeyen paket ID {header.m_packetId}.")
    if header.m_packetVersion != 1 or len(data) != spec.size:
        raise ValueError(f"{spec.name} v{header.m_packetVersion}, {len(data)} bayt. "
                         f"Beklenen v1, {spec.size} bayt.")
    if not math.isfinite(header.m_sessionTime):
        raise ValueError("Seans zamanı geçersiz.")
    return spec.layout.from_buffer_copy(data)


def event_details(packet: wire.PacketEventData) -> tuple[str, str, dict]:
    code = packet.m_eventStringCode.decode("ascii", "replace")
    if code not in EVENTS:
        return code, "Bilinmeyen olay", {"rawHex": bytes(packet.m_eventDetails).hex()}
    label, layout = EVENTS[code]
    details = as_data(layout.from_buffer_copy(packet.m_eventDetails)) if layout else {}
    return code, label, details


def as_data(value):
    """Sabit dizileri, iç içe kayıtları ve UTF-8 adları JSON değerlerine dönüştür."""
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
        raise ValueError(f"Oyuncu aracı bulunamadı (indeks {index}).")
    car = packet.m_carTelemetryData[index]
    if not 0 <= car.m_throttle <= 1 or not -1 <= car.m_gear <= 8:
        raise ValueError("Geçersiz gaz veya vites değeri alındı.")
    if not -1 <= car.m_steer <= 1 or not 0 <= car.m_brake <= 1 or car.m_drs not in (0, 1):
        raise ValueError("Geçersiz direksiyon, fren veya DRS değeri alındı.")
    return PlayerTelemetry(
        car.m_speed, car.m_throttle, car.m_gear, car.m_steer, car.m_brake,
        car.m_engineRPM, bool(car.m_drs),
        WheelTemperatures(*car.m_tyresSurfaceTemperature),
        WheelTemperatures(*car.m_tyresInnerTemperature),
    )


def read_player_telemetry(data: bytes) -> PlayerTelemetry | None:
    """Ders 2 ve 3'te kullanılan tek araç okuyucusu."""
    if len(data) < HEADER_SIZE or data[6] != CAR_TELEMETRY_ID:
        return None
    return player_sample(decode(data))
