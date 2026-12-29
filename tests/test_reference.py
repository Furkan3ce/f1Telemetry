"""Check the real 2025 race reference against the bundled data and demo."""

from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from analyze import read_runs, render, time_delta, Point
from monza_demo import create, LENGTH
import race_reference as refs
from terminal_view import TRACKS

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "ornekler" / "monza.pwl"


class ReferenceTest(unittest.TestCase):
    def test_all_forward_tracks_use_the_fastest_clean_race_lap(self):
        tracks = set(TRACKS) - {39, 40, 41}
        with closing(sqlite3.connect(refs.DATABASE.as_uri() + "?mode=ro", uri=True)) as db:
            best = dict(db.execute("SELECT track_id, min(lap_ms) FROM laps WHERE clean = 1 GROUP BY track_id"))
            self.assertEqual(set(best), tracks)
            for track in sorted(tracks):
                with self.subTest(track=track):
                    lap = refs.fastest_lap(track, 5000)
                    self.assertEqual(lap.ms, best[track])
                    self.assertEqual(sum(lap.splits), lap.ms)
                    self.assertEqual(lap.points[0][:2], (0, 0))
                    self.assertEqual(lap.points[-1][:2], (5000, lap.ms))
                    self.assertEqual({p[4] for p in lap.points}, {0, 100})
                    self.assertTrue(all(b[0] > a[0] and b[1] >= a[1] for a, b in zip(lap.points, lap.points[1:])))
                    source = db.execute("""
                        SELECT driver, lap_number FROM reference_laps WHERE track_id=? AND role='fastest'
                    """, (track,)).fetchone()
                    self.assertEqual((lap.driver, lap.n), source)

    def test_distances_follow_game_length(self):
        long = refs.fastest_lap(11, 6000)
        short = refs.fastest_lap(11, 3000)
        self.assertEqual((long.driver, long.n, long.ms, long.tyre), ("NOR", 53, 80901, "Soft"))
        self.assertEqual(long.splits, (26810, 27381, 26710))
        self.assertEqual(len(long.points), len(short.points))
        for a,b in zip(long.points, short.points):
            self.assertAlmostEqual(a[0], b[0] * 2, delta=.02)
            self.assertEqual(a[1:], b[1:])
        self.assertIsNone(refs.fastest_lap(10, 7000).tyre)

    def test_unsupported_tracks_and_missing_or_damaged_database(self):
        for track in (-1, 39, 40, 41, 254):
            with self.assertRaises(refs.ReferenceUnavailable):
                refs.fastest_lap(track, LENGTH)
        with self.assertRaises(refs.ReferenceUnavailable):
            refs.fastest_lap(11, 0)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing.sqlite"
            with patch.object(refs, "DATABASE", path):
                with self.assertRaises(refs.ReferenceUnavailable):
                    refs.fastest_lap(11, LENGTH)
                self.assertFalse(path.exists())
                path.write_bytes(b"damaged")
                with self.assertRaises(refs.ReferenceUnavailable):
                    refs.fastest_lap(11, LENGTH)

    def test_never_substitute_a_different_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.sqlite"
            with closing(sqlite3.connect(path)) as db:
                db.executescript("""
                    CREATE TABLE reference_laps(track_id, driver, lap_number, role);
                    CREATE TABLE laps(track_id, driver, lap_number, lap_ms, compound,
                                      sector1_ms, sector2_ms, sector3_ms, clean);
                    INSERT INTO reference_laps VALUES(11,'ABC',5,'other');
                    INSERT INTO laps VALUES(11,'ABC',5,75000,'SOFT',25000,25000,25000,1);
                    CREATE TABLE pitwall_points(track_id, role, sample, progress, elapsed_ms,
                                                speed_kmh, throttle_pct, brake_display);
                """)
                with patch.object(refs, "DATABASE", path):
                    with self.assertRaisesRegex(refs.ReferenceUnavailable, "No clean"):
                        refs.fastest_lap(11, LENGTH)
                    db.executescript("UPDATE reference_laps SET role='fastest'; UPDATE laps SET clean=0;")
                    with self.assertRaisesRegex(refs.ReferenceUnavailable, "No clean"):
                        refs.fastest_lap(11, LENGTH)
                    db.executescript("UPDATE laps SET clean=1;")
                    with self.assertRaisesRegex(refs.ReferenceUnavailable, "Incomplete"):
                        refs.fastest_lap(11, LENGTH)

    def test_synthetic_monza_lap_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            regenerated = Path(tmp) / "monza.pwl"
            create(regenerated)
            self.assertEqual(DEMO.read_bytes(), regenerated.read_bytes())
        demo, runs, rejected = read_runs(DEMO)
        self.assertTrue(demo)
        self.assertEqual(rejected, 0)
        run = runs[1234]
        self.assertEqual((run.track, run.length), (11, LENGTH))
        player = run.laps[1]
        self.assertEqual(player.issue(LENGTH), "")
        race = refs.fastest_lap(run.track, run.length)
        self.assertEqual([x-y for x, y in zip(player.splits(), race.splits)], [0, 600, 0])
        delta = time_delta([Point(*p, p[1]/1000) for p in race.points], player.points)
        self.assertAlmostEqual(delta[-1][1], .6, places=3)
        html = render(run, None, "Monza", "Test", 0, f1_fastest=1)
        self.assertIn("Finish gap +0.600 s", html)
        self.assertIn("A · NOR 2025 · Lap 53", html)
        self.assertIn("A on/off · B %", html)
        self.assertEqual(html.count("<svg"), 4)
        self.assertEqual(list(run.laps), [1])
        self.assertNotIn("NOR 2025", render(run, None, "Monza", "Test", 0))
        player.invalid = True
        with self.assertRaisesRegex(ValueError, "valid player lap"):
            render(run, None, "Monza", "Test", 0, f1_fastest=1)
