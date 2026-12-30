"""Run local tests once or whenever source files change."""

import argparse
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def snapshot():
    patterns = ("*.py", "tests/*.py", "*.md", "docs/*.md", "Panel.cmd", "report_template.html",
                "web/package.json", "web/src/*.tsx", "web/src/*.ts", "web/src/*.css", "ornekler/*.pwl")
    files = (path for pattern in patterns for path in ROOT.glob(pattern))
    return {path: path.stat().st_mtime_ns for path in files if path.exists()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--watch", action="store_true", help="Rerun tests when files change")
    args = parser.parse_args()
    previous = None
    while True:
        current = snapshot()
        if current != previous:
            previous = current
            result = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "unittest",
                                     "discover", "-s", "tests", "-v"], cwd=ROOT)
            if not args.watch:
                return result.returncode
            print("Watching for changes. Press Ctrl+C to exit.", flush=True)
        time.sleep(1)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        pass
