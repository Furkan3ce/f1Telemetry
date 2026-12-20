"""Test sector boundaries, split times, crossings and offline comparisons."""

from pathlib import Path
import json
import unittest

from analyze import Run, history_times, read_runs, render
from hud_data import Dashboard
from layouts import LapHistoryData
from protocol import decode
from send_demo import PLAYER, RATE, demo_groups, event, make_packet
from terminal_view import TRACKS

ROOT = Path(__file__).resolve().parents[1]


def session(track, length, s2, s3):
    packet = make_packet(1, 1, 0)
    packet.m_trackId, packet.m_trackLength = track, length
    packet.m_sector2LapDistanceStart = s2
    packet.m_sector3LapDistanceStart = s3
    return packet


class SectorTest(unittest.TestCase):
    def test_known_layouts_use_session_distances(self):
        self.assertEqual(set(TRACKS), {0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17,
                                       19, 20, 26, 27, 29, 30, 31, 32, 39, 40, 41})
        for i in [*TRACKS, -1]:
            with self.subTest(track=i):
                board = Dashboard()
                board.ingest(bytes(session(i, 4800, 1300.5+i, 3002.75)), 0)
                data = board.snapshot(10)
                self.assertEqual(data["track"], TRACKS.get(i))
                self.assertEqual(data["boundaries"], (1300.5+i, 3002.75))
                self.assertNotIn("air", data)
                board.ingest(event(2, 0.1, "SSTA"), 10)
                self.assertNotIn("boundaries", board.snapshot(10))

    def test_missing_and_invalid_breaks(self):
        for s2, s3 in [(0, 800), (-10, 2500), (2100, 2050), (2000, 2000), (2000, 4800),
                       (9999, 10000), (float("nan"), 3000), (1000, float("inf"))]:
            board = Dashboard()
            board.ingest(bytes(session(11, 4800, s2, s3)), 0)
            self.assertIsNone(board.run.boundaries)
            json.dumps(board.snapshot(0), allow_nan=False)

    def test_times_and_validity_bits(self):
        row = LapHistoryData(120000, 1500, 1, 30000, 0, 28500, 0, 15)
        self.assertEqual(history_times(row), (61500, 30000, 28500))
        row.m_lapValidBitFlags = 3
        self.assertEqual(history_times(row), (61500, None, None))
        row.m_sector1TimeMSPart = 0
        self.assertEqual(history_times(row), (60000, None, None))

    def test_late_history_and_fallback(self):
        run = Run()
        for i, group in enumerate(demo_groups()):
            for raw in group:
                packet = decode(raw)
                if packet.m_header.m_packetId != 11:
                    run.consume(packet)
                elif i == 161:
                    history = packet
            if i == 161:
                break
        lap = run.laps[1]
        self.assertEqual(lap.splits(), (26000, 26000, 28000))
        self.assertTrue(lap.derived_s3)
        history.m_lapHistoryData[0].m_lapValidBitFlags = 7
        run.consume(history)
        self.assertFalse(lap.derived_s3)
        self.assertEqual(lap.splits(), (26000, 26000, None))

    def test_live_sector_changes_and_resets(self):
        board = Dashboard()
        for i, group in enumerate(demo_groups()):
            for raw in group:
                board.ingest(raw, i / RATE)
                p = decode(raw)
                if p.m_header.m_packetId == 2:
                    row = p.m_lapData[PLAYER]
                    self.assertEqual(row.m_sector, sum(row.m_lapDistance >= x for x in board.run.boundaries))
        data = board.snapshot(i / RATE)
        self.assertEqual([x[1] for x in data["crossings"]], [2, 3, 1, 2, 3])
        self.assertEqual(data["laps"][1]["splits"], (26000, 27600, 28000))
        self.assertEqual(board.laps()[0]["splits"], (26000, 26000, 28000))
        board.ingest(event(500, 165, "FLBK"), 17)
        self.assertFalse(board.crossings)

    def test_bundled_samples_and_report(self):
        for name in ("demo", "restart"):
            _, runs, _ = read_runs(ROOT / "ornekler" / (name+".pwl"))
            run = runs[1234]
            self.assertEqual(run.boundaries, (1137.5, 2275))
            a, b = [lap.splits() for lap in run.laps.values()]
            self.assertEqual([y-x for x,y in zip(a,b)], [0,1600,0])
            html = render(run, [2, 1], "Test", "Demo", 0)
            self.assertIn("<td>-1.600 s</td>", html)
            self.assertEqual(html.count('<g class="trackMarks">'), 4)
            self.assertIn('id="showSectors"', html)
            run.boundaries = None
            run.laps[2].invalid = True
            html = render(run, None, "Test", "Demo", 0)
            self.assertNotIn('<g class="trackMarks">', html)
            self.assertIn("Sector boundaries in this recording are missing", html)
