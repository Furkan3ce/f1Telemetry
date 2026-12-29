"""End-to-end tests for the demo, local UDP, recording, replay and HTML reports."""

from io import BytesIO
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest

from analyze import Lap, Point, Run, read_runs, render, time_delta
import capture
from protocol import decode
from send_demo import demo_groups, event

ROOT = Path(__file__).resolve().parents[1]
PYTHON = [sys.executable, "-B", "-X", "utf8"]


def run_cli(script, *args, expected=0):
    result = subprocess.run([*PYTHON, str(ROOT / script), *args], capture_output=True,
                            encoding="utf-8", timeout=30)
    if result.returncode != expected:
        raise AssertionError((result.returncode, result.stdout[-300:], result.stderr[-500:]))
    return result.stdout


class LocalFlowTest(unittest.TestCase):
    def test_f1_fastest_report_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "race.html"
            args = ["analyze.py", ROOT / "ornekler" / "monza.pwl", "--f1-fastest", "1", "-o", output]
            run_cli(*args, "--laps", "1", "2", expected=2)
            self.assertFalse(output.exists())
            run_cli(*args)
            self.assertEqual(output.read_text(encoding="utf-8"),
                             (ROOT / "ornekler" / "Monza-2025.html").read_text(encoding="utf-8"))
            run_cli(*args, expected=2)

    def test_separate_udp_sender(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        args = [*PYTHON, str(ROOT / "listen_udp.py"), "--port", str(port),
                "--duration", "1.2", "--headers"]
        with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8") as listener:
            self.assertIn("UDP 127.0.0.1", listener.stdout.readline())
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                address = ("127.0.0.1", port)
                sender.sendto(b"short", address)
                for data in next(demo_groups()):
                    sender.sendto(data, address)
            output, _ = listener.communicate(timeout=6)
        self.assertEqual(listener.returncode, 0)
        self.assertIn("5/16 types | 5 packets | Rejected 1", output)

    def test_demo_capture_replay_export_and_report(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            recording = base / "demo.pwl"
            export = base / "data.jsonl"
            text = run_cli("listen_udp.py", "--demo", "--speed", "0", "--record", recording)
            self.assertIn("16/16 types | 1778 packets | Rejected 0", text)
            self.assertIn("Result   P2", text)
            original = recording.read_bytes()
            run_cli("listen_udp.py", "--demo", "--record", recording, expected=1)
            self.assertEqual(original, recording.read_bytes())
            text = run_cli("listen_udp.py", "--replay", recording, "--speed", "0",
                           "--export", export, "--compact")
            self.assertIn("Gear 4 | Throttle 100%", text)
            with export.open(encoding="utf-8") as stream:
                ids = [json.loads(row)["m_header"]["m_packetId"] for row in stream]
            self.assertEqual(set(ids), set(range(16)))
            self.assertEqual(len(ids), 1778)
            inspected = run_cli("listen_udp.py", "--replay", recording, "--speed", "0", "--inspect", "15")
            self.assertEqual(len(json.loads(inspected)["m_positionForVehicleIdx"]), 50)
            run_cli("analyze.py", recording)
            html = recording.with_suffix(".html").read_text(encoding="utf-8")
            self.assertEqual(html.count("<svg"), 4)
            self.assertIn("+1.600 s", html)
            self.assertIn("DEMO", html)
            self.assertIn("Finish gap +1.600 s", html)
            self.assertIn("Lap summary", html)
            self.assertIn('for="showSectors">Sectors</label>', html)
            demo, runs, rejected = read_runs(recording)
            self.assertTrue(demo)
            self.assertEqual(rejected, 0)
            run = runs[1234]
            self.assertEqual([len(lap.points) for lap in run.laps.values()], [160, 160])
            self.assertIn("-1.600 s", render(run, [2, 1], "Track", "Test", 0))
            run.laps[1].pit = True
            html = render(run, None, "Track", "Test", 0)
            self.assertIn("Pit lap", html)
            self.assertEqual(html.count("<svg"), 3)
            run.laps[2].invalid = True
            self.assertNotIn("<svg", render(run, None, "Track", "Test", 0))

    def test_incomplete_capture(self):
        buffer = BytesIO()
        capture.start_recording(buffer, False)
        capture.write_packet(buffer, 1000, b"example")
        for size in (1, 5, 15):
            stream = BytesIO(buffer.getvalue()[:-size])
            with self.assertRaises(ValueError):
                capture.read_header(stream)
                list(capture.entries(stream))
        with self.assertRaises(ValueError):
            capture.read_header(BytesIO(b"wrong file"))

    def test_interpolation_uses_common_distance(self):
        first = [Point(5, 100, 0, 0, 0, 1), Point(15, 300, 0, 0, 0, 2)]
        second = [Point(0, 0, 0, 0, 0, 1), Point(10, 250, 0, 0, 0, 2), Point(20, 400, 0, 0, 0, 3)]
        self.assertEqual(time_delta(first, second), [(10, 0.05)])

    def test_reversed_packets_and_rewind(self):
        run = Run()
        source = demo_groups()
        next(source)
        for _ in range(25):
            for raw in reversed(next(source)):
                run.consume(decode(raw))
        self.assertEqual(len(run.laps[1].points), 25)
        from layouts import Flashback
        run.consume(decode(event(26, 12.5, "FLBK", Flashback(10, 5.0))))
        self.assertLess(run.laps[1].points[-1].session_time, 5.0)
        self.assertEqual(run.laps[1].issue(3500), "Mid-lap rewind")
        self.assertEqual(Lap(invalid=True).issue(3500), "Invalid lap")
