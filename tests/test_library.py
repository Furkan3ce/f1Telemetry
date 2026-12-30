"""Exercise the local SQLite index and comparisons using disposable recordings."""

from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import capture
from monza_demo import create
from protocol import decode
from session_library import LibraryError, SessionLibrary

SAMPLES = Path(__file__).resolve().parents[1] / "ornekler"


def recorded(*names, target, uid=None, track=None, length=None, s2=None, history=True, invalid=False):
    """Write a non-demo test recording, optionally combining sessions under one filename."""
    elapsed = 0
    with target.open("xb") as out:
        capture.start_recording(out, False)
        for name in names:
            with (SAMPLES / name).open("rb") as stream:
                capture.read_header(stream)
                for _, raw in capture.entries(stream):
                    packet = decode(raw)
                    kind = packet.m_header.m_packetId
                    if uid is not None:
                        packet.m_header.m_sessionUID = uid
                    if kind == 1:
                        if track is not None:
                            packet.m_trackId = track
                        if length is not None:
                            packet.m_trackLength = length
                        if s2 is not None:
                            packet.m_sector2LapDistanceStart = s2
                    if kind == 2 and invalid:
                        packet.m_lapData[packet.m_header.m_playerCarIndex].m_currentLapInvalid = 1
                    if kind == 11 and not history:
                        continue
                    capture.write_packet(out, elapsed, bytes(packet))
                    elapsed += 1_000_000


class SessionLibraryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.library = SessionLibrary(self.root)
        self.files = self.root / "recordings"
        self.files.mkdir()
        self.first = self.files / "Day one.pwl"
        self.second = self.files / "Day two.pwl"

    def by_file(self):
        return {s["file"]:s for s in self.library.refresh()["sessions"]}

    def test_samples_are_separate_and_reproducible(self):
        self.library.examples = SAMPLES
        create(self.first, practice=True)
        self.assertEqual(self.first.read_bytes(), (SAMPLES / "monza-practice.pwl").read_bytes())
        items = self.by_file()
        race, practice = items["monza.pwl"], items["monza-practice.pwl"]
        self.assertEqual((race["kind"], practice["kind"]), ("Race", "Practice 1"))
        self.assertTrue(race["sample"])
        self.assertFalse(items[self.first.name]["sample"])
        a, b = race["laps"][0]["id"], practice["laps"][0]["id"]
        self.assertIn("Finish gap +0.600 s", self.library.compare(a, b, report=True))
        self.assertIn("Finish gap -0.600 s", self.library.compare(b, a, report=True))
        with self.assertRaises(LibraryError):
            self.library.edit(race["id"], "Edit", "", None)
        with self.assertRaises(LibraryError):
            self.library.compare(a, items[self.first.name]["laps"][0]["id"])

    def test_two_files_same_unsigned_uid_and_lap_number(self):
        uid = 2**64 - 1
        recorded("monza.pwl", target=self.first, uid=uid)
        recorded("monza-practice.pwl", target=self.second, uid=uid)
        rows = self.by_file()
        a, b = rows[self.first.name], rows[self.second.name]
        self.assertEqual((a["uid"], b["uid"]), (str(uid), str(uid)))
        self.assertNotEqual(a["id"], b["id"])
        first, second = a["laps"][0]["id"], b["laps"][0]["id"]
        self.assertNotIn("points", a["laps"][0])
        self.library.edit(a["id"], "Test <script>", "Driver's notes", 1)
        self.library = SessionLibrary(self.root)
        with patch("session_library.read_runs", side_effect=AssertionError("Unnecessary reparse")):
            item = self.by_file()[self.first.name]
            self.assertEqual((item["title"], item["notes"], item["favourite"]), ("Test <script>", "Driver's notes", 1))
            result = self.library.compare(first, second)
            self.assertEqual(result["first"]["n"], result["second"]["n"])
            self.assertEqual(result["second"]["ms"] - result["first"]["ms"], 600)
            self.assertEqual(result["second"]["splits"], [26810,28581,26710])
            self.assertGreater(len(result["first"]["points"]), 100)
            self.assertEqual(self.library.compare(None, first)["first"].driver, "NOR")
        html = self.library.compare(first, second, report=True)
        self.assertIn("Test &lt;script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertNotIn("Driver's notes", html)
        self.assertIn("A · Lap 1", html)
        self.assertIn("B · Lap 1", html)
        self.assertIn("Finish gap +0.600 s", self.library.compare(None, first, report=True))

    def test_multiple_sessions_per_recording(self):
        recorded("monza.pwl", "monza-practice.pwl", target=self.first)
        sessions = self.library.refresh()["sessions"]
        self.assertEqual({s["uid"] for s in sessions}, {"1234", "4321"})
        a, b = sorted(s["laps"][0]["id"] for s in sessions)
        self.assertIn("Finish gap +0.600 s", self.library.compare(a, b, report=True))

    def test_active_damaged_replaced_and_missing(self):
        shutil.copyfile(SAMPLES / "monza.pwl", self.first)
        self.second.write_bytes(b"partial")
        result = self.library.refresh(lambda: self.first)
        self.assertEqual(result["sessions"], [])
        self.assertEqual(result["problems"][0]["file"], self.second.name)
        self.library.index_closed(self.first)
        old = self.by_file()[self.first.name]
        lap = old["laps"][0]["id"]
        self.library.edit(old["id"], "Baseline", "", None)
        parked = self.files / "parked"
        self.first.rename(parked)
        self.assertEqual(self.library.refresh()["sessions"], [])
        parked.rename(self.first)
        self.assertEqual(self.by_file()[self.first.name]["title"], "Baseline")
        shutil.copyfile(SAMPLES / "restart.pwl", self.first)
        with self.assertRaisesRegex(LibraryError, "changed"):
            self.library.compare(None, lap)
        replaced = self.by_file()[self.first.name]
        self.assertNotEqual(old["id"], replaced["id"])
        self.assertEqual([x["ms"] for x in replaced["laps"]], [80000,81600])
        self.assertTrue(all(x["valid"] for x in replaced["laps"]))
        with self.assertRaises(LibraryError):
            self.library.compare(None, lap)
        with self.assertRaisesRegex(LibraryError, "different sessions"):
            self.library.compare(*[x["id"] for x in replaced["laps"]])

    def test_layout_and_validity_guards(self):
        recorded("monza.pwl", target=self.first)
        options = [dict(track=39), dict(track=0), dict(length=5794), dict(s2=1930),
                   dict(track=-1), dict(invalid=True), dict(history=False)]
        for idx, changes in enumerate(options):
            recorded("monza-practice.pwl", target=self.files / f"case{idx}.pwl", **changes)
        sessions = self.by_file()
        a = sessions[self.first.name]["laps"][0]["id"]
        for idx, changes in enumerate(options):
            with self.subTest(**changes):
                item = sessions[f"case{idx}.pwl"]
                b = item["laps"][0]
                with self.assertRaises(LibraryError):
                    self.library.compare(a, b["id"])
                if not b["valid"]:
                    with self.assertRaises(LibraryError):
                        self.library.edit(item["id"], "", "", b["n"])

    def test_missing_boundaries_preserve_full_lap(self):
        recorded("monza.pwl", target=self.first)
        recorded("monza-practice.pwl", target=self.second, s2=0)
        data = self.by_file()
        a, b = [data[path.name]["laps"][0]["id"] for path in (self.first, self.second)]
        self.assertIsNone(self.library.compare(a,b)["boundaries"])
        self.assertNotIn('class="trackMarks"', self.library.compare(a,b,report=True))
