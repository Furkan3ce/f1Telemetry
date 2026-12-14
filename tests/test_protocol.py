"""EA UDP 2025 alanlarını, üretim kodundan bağımsız sabit baytlarla kontrol et."""

import json
import struct
import unittest

from protocol import EVENTS, decode, packet_dict, player_sample
from session_state import SessionState
from terminal_view import format_telemetry, tyre_inventory

SIZES = (1349, 753, 1285, 45, 1284, 1133, 1352, 1239, 1042, 954, 1041, 1460, 231, 273, 101, 1131)


def raw(kind, player=3, session=100, frame=10):
    data = bytearray(SIZES[kind])
    struct.pack_into("<HBBBBBQfIIBB", data, 0, 2025, 25, 1, 9, 1, kind, session, 5.25,
                     frame, frame, player, 255)
    return data


class ProtocolTest(unittest.TestCase):
    def test_all_layouts(self):
        # ID, mutlak bayt konumu, tür, değer, beklenen alan yolu.
        examples = [
            (0, 29 + 21 * 60 + 12, "f", -11.5, ["m_carMotionData", 21, "m_worldVelocityX"]),
            (1, 749, "f", 3225.5, ["m_sector3LapDistanceStart"]),
            (2, 29 + 57 * 3 + 20, "f", 412.5, ["m_lapData", 3, "m_lapDistance"]),
            (3, 29, "4s", b"SSTA", ["m_eventStringCode"]),
            (4, 30 + 57 * 2 + 7, "32s", "Çağrı".encode(), ["m_participants", 2, "m_name"]),
            (5, 1129, "f", 26.0, ["m_nextFrontWingValue"]),
            (6, 1351, "b", -1, ["m_suggestedGear"]),
            (7, 29 + 55 * 4 + 5, "f", 29.5, ["m_carStatusData", 4, "m_fuelInTank"]),
            (8, 30 + 46 * 2 + 11, "d", 3605.375, ["m_classificationData", 2, "m_totalRaceTime"]),
            (9, 30 + 42 * 2 + 41, "B", 2, ["m_lobbyPlayers", 2, "m_readyStatus"]),
            (10, 29 + 46 + 27, "B", 16, ["m_carDamageData", 1, "m_tyreBlisters", 3]),
            (11, 36 + 14 * 99, "I", 89001, ["m_lapHistoryData", 99, "m_lapTimeInMS"]),
            (12, 30 + 10 * 19 + 7, "h", -550, ["m_tyreSetData", 19, "m_lapDeltaTime"]),
            (13, 269, "f", -0.75, ["m_wheelCamberGain", 3]),
            (14, 29 + 2 * 24 + 2, "I", 90000, ["m_rivalDataSet", "m_lapTimeInMS"]),
            (15, 31 + 49 * 22 + 21, "B", 13, ["m_positionForVehicleIdx", 49, 21]),
        ]
        for kind, offset, fmt, value, path in examples:
            with self.subTest(kind=kind):
                data = raw(kind)
                struct.pack_into("<" + fmt, data, offset, value)
                info = packet_dict(decode(data))
                json.dumps(info, allow_nan=False)
                self.assertEqual(info["m_header"]["m_sessionUID"], 100)
                for key in path:
                    info = info[key]
                self.assertEqual(info, value.decode() if isinstance(value, bytes) else value)

    def test_21_events(self):
        codes = "SSTA SEND FTLP RTMT DRSE DRSD TMPT CHQF RCWN PENA SPTP STLG LGOT DTSV SGSV FLBK BUTN RDFL OVTK SCAR COLL"
        self.assertEqual(set(EVENTS), set(codes.split()))
        for code in codes.split():
            data = raw(3)
            data[29:33] = code.encode()
            details = packet_dict(decode(data))["m_eventDetails"]
            self.assertEqual(bool(details), code not in {"SSTA", "SEND", "DRSE", "CHQF", "LGOT", "RDFL"})
        for code, fmt, values, field in (
            (b"SPTP", "<BfBBBf", (5, 321.5, 1, 1, 5, 321.5), "fastestSpeedInSession"),
            (b"SGSV", "<Bf", (3, 5.25), "stopTime"),
            (b"FLBK", "<If", (32, 9.5), "flashbackSessionTime"),
            (b"BUTN", "<I", (0x80000001,), "buttonStatus"),
            (b"RTMT", "<BB", (5, 8), "reason"),
        ):
            data[29:33] = code
            struct.pack_into(fmt, data, 33, *values)
            self.assertEqual(packet_dict(decode(data))["m_eventDetails"][field], values[-1])
        data[29:33] = b"XXXX"
        self.assertEqual(packet_dict(decode(data))["m_eventDetails"]["rawHex"], data[33:].hex())

    def test_player_and_wheels(self):
        data = raw(6, player=21)
        offset = 29 + 21 * 60
        struct.pack_into("<HfffBbHB", data, offset, 21, 0.25, -0.5, 0.75, 0, -1, 7000, 1)
        data[offset + 30:offset + 38] = bytes([101, 102, 103, 104, 81, 82, 83, 84])
        car = player_sample(decode(data))
        self.assertEqual((car.speed_kmh, car.gear, car.steer, car.brake), (21, -1, -0.5, 0.75))
        self.assertEqual(format_telemetry(car).splitlines()[-2].split()[1:], ["103", "83", "104", "84"])
        for pos, fmt, value in [(2, "f", 1.5), (6, "f", float("nan")), (10, "f", -1), (18, "B", 2)]:
            bad = bytearray(data)
            struct.pack_into("<" + fmt, bad, offset + pos, value)
            with self.assertRaises(ValueError):
                player_sample(decode(bad))

    def test_bad_packet_rejected(self):
        for kind in range(16):
            data = raw(kind)
            for bad in [data[:5], data[:-1], data + b"x"]:
                with self.assertRaises(ValueError):
                    decode(bad)
        for pos, fmt, value in [(0, "H", 2026), (5, "B", 2), (6, "B", 99), (15, "f", float("nan"))]:
            data = raw(6)
            struct.pack_into("<" + fmt, data, pos, value)
            with self.assertRaises(ValueError):
                decode(data)
        with self.assertRaises(ValueError):
            player_sample(decode(raw(6, player=255)))

    def test_stale_data_sessions_and_other_car(self):
        state = SessionState()
        state.accept(decode(raw(6)), 0)
        state.accept(decode(raw(6, frame=9)), 0.9)
        self.assertIsNone(state.get(6, 1.1))
        for kind in (11, 12):
            data = raw(kind)
            data[29] = 3
            state.accept(decode(data), 2)
            data[29] = 4
            state.accept(decode(data), 2.5)
            self.assertEqual(state.get(kind, 3).m_carIdx, 3)
        state.accept(decode(raw(1, session=101)), 3.1)
        state.accept(decode(raw(6, session=100)), 3.2)
        self.assertIsNone(state.get(12, 3.3))
        self.assertIsNone(state.sample)
        self.assertEqual(state.uid, 101)

    def test_tyre_sets_and_flashback(self):
        state = SessionState()
        data = raw(12)
        data[29], data[-1] = 3, 1
        struct.pack_into("<BBBBBBBhB", data, 40, 18, 17, 7, 1, 0, 13, 20, -360, 1)
        state.accept(decode(data), 0)
        table = " ".join(tyre_inventory(state.get(12, 0)))
        self.assertIn("Medium C3", table)
        self.assertIn("-360", table)
        self.assertIn("Takılı", table)
        event = raw(3)
        event[29:33] = b"FLBK"
        state.accept(decode(event), 0.1)
        self.assertIsNone(state.get(12, 0.1))
