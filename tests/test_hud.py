"""Test dashboard snapshots, stale data and a PWL recording with a restart."""

import json
from pathlib import Path
import tempfile
import unittest

from analyze import read_runs
from hud_data import Dashboard
from restart_demo import restart_groups, create
from send_demo import demo_groups, RATE


class DashboardTest(unittest.TestCase):
    def test_expired_data_and_recovery(self):
        board = Dashboard()
        stream = demo_groups()
        for _ in range(2):
            for raw in next(stream):
                board.ingest(raw, 0)
        d = board.snapshot(0)
        self.assertEqual(d["speed"], 121)
        self.assertEqual([w["inner"] for w in d["wheels"]], [88, 86, 92, 90])
        self.assertEqual(d["sets"][0]["tyre"], "Medium")
        self.assertEqual(len(d["sets"]), 4)
        d = board.snapshot(1.1)
        self.assertNotIn("speed", d)
        self.assertEqual(d["trace"], [])
        self.assertIn("trackTemp", d)
        board.ingest(b"invalid", 2)
        for raw in next(stream):
            board.ingest(raw, 2)
        d = board.snapshot(2)
        self.assertEqual(d["rejected"], 1)
        self.assertEqual(d["trace"], [[2, 122, 10, 0]])
        json.dumps(d, allow_nan=False)

    def test_restart_clears_live_trace_and_only_bad_attempt(self):
        board = Dashboard()
        for i, group in enumerate(restart_groups()):
            for raw in group:
                board.ingest(raw, i / RATE)
            if i == 240:
                self.assertTrue(board.snapshot(i / RATE)["invalid"])
            if i == 241:
                self.assertEqual(board.snapshot(i / RATE)["trace"], [])
            if i == 242:
                d = board.snapshot(i / RATE)
                self.assertEqual(d["lapMs"], 0)
                self.assertEqual(d["lap"], 2)
                self.assertEqual(d["last"], 80000)
                self.assertFalse(d["invalid"])
                self.assertTrue(d["reset"])
                self.assertEqual(len(d["trace"]), 1)
        self.assertEqual([len(l["points"]) for l in board.laps()], [160, 160])
        self.assertEqual([l["ms"] for l in board.laps()], [80000, 81600])
        self.assertEqual(board.snapshot(i / RATE)["rejected"], 0)

    def test_recorded_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "restart.pwl"
            create(path)
            demo, runs, rejected = read_runs(path)
            self.assertTrue(demo)
            self.assertEqual(rejected, 0)
            self.assertEqual(list(runs), [1234])
            run = runs[1234]
            self.assertEqual([len(l.points) for l in run.laps.values()], [160, 160])
            self.assertEqual([l.issue(run.length) for l in run.laps.values()], ["", ""])
