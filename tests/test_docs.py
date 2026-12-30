"""Check the documentation against the current application."""

import ctypes as ct
from importlib.util import find_spec
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

import layouts
from protocol import DEFAULT_PORT, EVENTS, HOST, PACKETS, PACKET_FORMAT
from send_demo import LAPS
from terminal_view import lap_time

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def documents():
    return [ROOT / "README.md", ROOT / "KULLANIM.md", *DOCS.glob("*.md")]


class DocumentationTest(unittest.TestCase):
    def test_links_and_lesson_index(self):
        index = read("README.md")
        for path in documents():
            if path.parent == DOCS:
                self.assertIn(f"(docs/{path.name})", index)
            for url in re.findall(r"\]\(([^)]+)\)", read(path)):
                if url.startswith(("https://", "http://")):
                    continue
                with self.subTest(page=path.name, link=url):
                    name, _, fragment = url.partition("#")
                    target = path.parent / name if name else path
                    self.assertTrue(target.exists(), target)
                    if fragment:
                        page = read(target)
                        anchors = re.findall(r'<a id="([^"]+)"', page)
                        anchors += [h.lower() for h in re.findall(r"^## (\w+)$", page, re.M)]
                        self.assertIn(fragment, anchors)

    def test_current_panel(self):
        guide = read("KULLANIM.md")
        version = json.loads(read("web/package.json"))["version"]
        self.assertIn(f"(web/package.json) **{version}**", read("README.md"))
        dispatch = read("Panel.cmd").split("choice /C ", 1)[1].split("exit /b", 1)[0]
        menu = re.findall(r"^if errorlevel (\d+) goto (\w+)$", dispatch, re.M)
        rows = dict(re.findall(r"^\| (\d+) \| ([^|]+?) \|", guide, re.M))
        labels = dict(re.findall(r"^echo +(\d+) +(.+?)(?: +- .*)?$", read("Panel.cmd"), re.M))
        modes = {"game": "Live game", "demo": "Demo", "restart": "Restart demo",
                 "check": "Run tests", "monza": "Monza demo", "library": "Session library"}
        self.assertEqual(labels, {key: modes[mode] for key, mode in menu})
        self.assertEqual(rows, labels)
        tabs = re.search(r"const tabs\s*=\s*\[(.*?)\]", read("web/src/main.tsx"), re.S)
        self.assertIsNotNone(tabs)
        for tab in re.findall(r"""['"]([^'"]+)['"]""", tabs[1]):
            self.assertIn(f"**{tab}**", guide)
        for field, value in [("IP Address", HOST), ("Port", DEFAULT_PORT), ("Format", PACKET_FORMAT)]:
            self.assertIn(f"| UDP {field} | `{value}` |", guide)
        http = re.search(r'add_argument\("--http".*?default=(\d+)', read("hud.py"))
        self.assertIsNotNone(http)
        self.assertIn(f"http://{HOST}:{http[1]}/", guide)
        for ms in LAPS:
            self.assertIn(lap_time(ms), guide)
        self.assertIn(f"{(LAPS[1] - LAPS[0]) / 1000:+.3f} s", guide)
        for label in ("Sectors", "Full lap", "S1", "S2", "S3"):
            self.assertIn(f"**{label}**", guide)
        from terminal_view import TRACKS
        rows = re.findall(r"\| (\d+) \| ([^|\n]+) (?=\|)", read(DOCS / "12-sektorler.md"))
        self.assertEqual({int(key): name for key, name in rows}, TRACKS)

    def test_packaged_interface(self):
        source = read("web/index.html")
        page = read("web/dist/index.html")
        for html in (source, page, read("report_template.html"), read("ornekler/Ornek-Rapor.html")):
            self.assertIn('<html lang="en">', html)
        bundle = re.search(r'src="/(assets/[^"]+\.js)"', page)
        self.assertIsNotNone(bundle)
        script = read("web/dist/" + bundle[1])
        guide = read("KULLANIM.md")
        for label in ("Live dashboard", "Lap analysis", "Tyre sets", "Record", "Stop",
                      "Restart playback", "Sectors", "Full lap", "Time delta", "Throttle",
                      "My laps", "F1 2025 fastest", "Sessions", "Recordings", "Samples", "Refresh",
                      "Compare laps", "Export HTML", "Save details", "Back to library"):
            self.assertIn(label, script)
            self.assertIn(f"**{label}**", guide)

    def test_documented_options(self):
        # Read CLI help without executing commands from the documentation.
        switches = set(re.findall(r'"(--[\w-]+)" goto', read("Panel.cmd")))
        documented = set(re.findall(r'Panel\.cmd (--[\w-]+)', read(DOCS / "TERMINAL.md")))
        self.assertEqual(documented, switches)
        tools = ["analyze.py", "listen_udp.py", "send_demo.py", "check.py"]
        if all(find_spec(name) for name in ("fastapi", "uvicorn", "websockets")):
            tools.append("hud.py")
        examples = "\n".join(read(p) for p in documents())
        for script in tools:
            result = subprocess.run([sys.executable, "-B", "-X", "utf8", script, "--help"],
                                    cwd=ROOT, timeout=15, check=True, capture_output=True, encoding="utf-8")
            flags = set(re.findall(r"(?<!\w)--?[\w-]+", result.stdout))
            for line in examples.splitlines():
                if "python.exe .\\" + script in line:
                    given = set(re.findall(r"(?<!\w)--?[\w-]+", line))
                    self.assertFalse(given - flags, line)

    def test_protocol_tables(self):
        page = read(DOCS / "ALANLAR.md")
        packets = re.findall(r"^\| (\d+) \| \[(\w+)\]\(#\w+\) \| (\d+) \|", page, re.M)
        self.assertEqual(packets, [(str(i), s.layout.__name__, str(s.size)) for i, s in PACKETS.items()])
        codes = re.findall(r"^\| ([A-Z]{4}) \| (.*) \|$", page, re.M)
        self.assertCountEqual([c for c, _ in codes], EVENTS)
        for code, text in codes:
            record = EVENTS[code][1]
            self.assertIn(record.__name__ if record else "No extra fields", text)

        tables = dict(re.findall(r"^## (\w+)\n\n(\d+ bytes?\n.*?)(?=^## |\Z)", page, re.M | re.S))
        structs = {s.__name__: s for s in layouts.Record.__subclasses__()}
        self.assertEqual(set(tables), set(structs))
        for name, struct in structs.items():
            with self.subTest(structure=name):
                size = ct.sizeof(struct)
                self.assertTrue(tables[name].startswith(f"{size} {'byte' if size == 1 else 'bytes'}\n"))
                rows = re.findall(r"^\| (\d+) \| (\d+) \| `(\w+)` \| `([\w\[\]]+)` \|$",
                                  tables[name], re.M)
                expected = []
                for field, dtype in struct._fields_:
                    offset = getattr(struct, field).offset
                    size = ct.sizeof(dtype)
                    shape = ""
                    while issubclass(dtype, ct.Array):
                        shape += f"[{dtype._length_}]"
                        dtype = dtype._type_
                    base = next((key for key, value in vars(layouts).items() if value is dtype), None)
                    expected.append((str(offset), str(size), field, f"{base}{shape}"))
                self.assertEqual(rows, expected)
