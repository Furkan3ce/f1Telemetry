"""Index closed PWL files locally. The source recordings always remain intact."""

from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
from threading import Lock
import zlib

from analyze import Run, read_runs, render
from hud_data import lap_points
from race_reference import fastest_lap
from terminal_view import TRACKS

SAMPLES = ("monza.pwl", "monza-practice.pwl")
SESSION_TYPES = (
    "Unknown", "Practice 1", "Practice 2", "Practice 3", "Short practice",
    "Qualifying 1", "Qualifying 2", "Qualifying 3", "Short qualifying", "One-shot qualifying",
    "Sprint shootout 1", "Sprint shootout 2", "Sprint shootout 3", "Short sprint shootout",
    "One-shot sprint shootout", "Race", "Race 2", "Race 3", "Time trial",
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS recordings (
    id INTEGER PRIMARY KEY, file TEXT NOT NULL, sample INTEGER NOT NULL,
    size INTEGER NOT NULL, modified INTEGER NOT NULL, present INTEGER NOT NULL DEFAULT 1,
    demo INTEGER NOT NULL, rejected INTEGER NOT NULL, error TEXT,
    UNIQUE (file, sample)
);
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recording INTEGER NOT NULL REFERENCES recordings ON DELETE CASCADE,
    uid TEXT NOT NULL, track INTEGER NOT NULL, length INTEGER NOT NULL,
    kind INTEGER NOT NULL, s2 REAL, s3 REAL, title TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '', favourite INTEGER,
    UNIQUE (recording, uid)
);
CREATE TABLE IF NOT EXISTS laps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session INTEGER NOT NULL REFERENCES sessions ON DELETE CASCADE,
    n INTEGER NOT NULL, ms INTEGER NOT NULL, tyre TEXT NOT NULL, issue TEXT,
    split1 INTEGER, split2 INTEGER, split3 INTEGER, derived INTEGER NOT NULL,
    trace BLOB, UNIQUE (session, n)
);
"""


class LibraryError(ValueError):
    """The dashboard can display this explanation and continue recording."""


def summary(row):
    return dict(id=row["id"], n=row["n"], ms=row["ms"], tyre=row["tyre"],
                issue=row["issue"], valid=not row["issue"], derivedS3=bool(row["derived"]),
                splits=[row["split1"], row["split2"], row["split3"]])


def layout(row):
    if row["track"] in TRACKS:
        return TRACKS[row["track"]]
    if row["demo"] and row["track"] == -1 and row["length"] == 3500:
        return "Demo circuit"
    return "Unknown track"


def boundaries(row):
    return [row["s2"], row["s3"]] if row["s2"] is not None else None


class SessionLibrary:
    def __init__(self, root: Path):
        self.folder = root / "recordings"
        self.examples = root / "ornekler"
        self.index = self.folder / "library.sqlite3"
        self.scan_lock = Lock()

    @contextmanager
    def connect(self):
        self.folder.mkdir(exist_ok=True)
        db = sqlite3.connect(self.index, timeout=5)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript(SCHEMA)
            yield db
        finally:
            db.close()

    def index_file(self, db, path, sample):
        stat = path.stat()
        key = (path.name, sample)
        stamp = stat.st_size, stat.st_mtime_ns
        old = db.execute("SELECT id,size,modified,present FROM recordings WHERE file=? AND sample=?", key).fetchone()
        if old and (old["size"], old["modified"]) == stamp:
            if not old["present"]:
                with db:
                    db.execute("UPDATE recordings SET present=1 WHERE id=?", (old["id"],))
            return

        # No write transaction is held while decoding large streams.
        try:
            demo, runs, rejected = read_runs(path)
            error = None if runs else "No player laps in this recording."
        except ValueError as exc:
            demo, runs, rejected, error = False, {}, 0, str(exc)
        after = path.stat()
        if stamp != (after.st_size, after.st_mtime_ns):
            raise OSError("Recording is still changing.")

        with db:
            if old:
                db.execute("DELETE FROM recordings WHERE id=?", (old["id"],))
            recording = db.execute("""
                INSERT INTO recordings(file,sample,size,modified,demo,rejected,error)
                VALUES(?,?,?,?,?,?,?)
            """, (*key, *stamp, demo, rejected, error)).lastrowid
            for uid, run in runs.items():
                # Session IDs are unsigned 64-bit values. Store them losslessly as text.
                session = db.execute("""
                    INSERT INTO sessions(recording,uid,track,length,kind,s2,s3)
                    VALUES(?,?,?,?,?,?,?)
                """, (recording, str(uid), run.track, run.length, run.session_type,
                      *(run.boundaries or (None, None)))).lastrowid
                for n, lap in sorted(run.laps.items()):
                    issue = lap.issue(run.length) or None
                    trace = None
                    if not issue:
                        points = json.dumps(lap_points(lap), separators=(",", ":"), allow_nan=False)
                        trace = zlib.compress(points.encode(), 1)
                    db.execute("""
                        INSERT INTO laps(session,n,ms,tyre,issue,split1,split2,split3,derived,trace)
                        VALUES(?,?,?,?,?,?,?,?,?,?)
                    """, (session, n, lap.time_ms, lap.tyre, issue, *lap.splits(), lap.derived_s3, trace))

    def index_closed(self, path):
        with self.scan_lock, self.connect() as db:
            if not path.is_symlink() and path.is_file():
                self.index_file(db, path, False)

    def refresh(self, active=lambda: None):
        with self.scan_lock, self.connect() as db:
            seen, problems = set(), []
            files = [(p, False) for p in self.folder.glob("*.pwl")]
            files.extend((self.examples / name, True) for name in SAMPLES)
            for path, sample in files:
                if path == active() or path.is_symlink() or not path.is_file():
                    continue
                try:
                    self.index_file(db, path, sample)
                except OSError:
                    problems.append(dict(file=path.name, sample=sample, reason="File unavailable. Try Refresh."))
                    continue
                seen.add((path.name, sample))
            # Hide absent files without removing notes if the file returns unchanged.
            with db:
                for row in db.execute("SELECT id,file,sample,error FROM recordings WHERE present=1").fetchall():
                    if (row["file"], row["sample"]) not in seen:
                        db.execute("UPDATE recordings SET present=0 WHERE id=?", (row["id"],))
                    elif row["error"]:
                        problems.append(dict(file=row["file"], sample=bool(row["sample"]), reason=row["error"]))
            sessions = []
            for row in db.execute("""
                SELECT s.*,r.file,r.sample,r.modified,r.demo,r.rejected FROM sessions s
                JOIN recordings r ON r.id=s.recording WHERE r.present=1
                ORDER BY r.sample, r.modified DESC, s.id DESC
            """):
                laps = db.execute("""
                    SELECT id,n,ms,tyre,issue,split1,split2,split3,derived FROM laps
                    WHERE session=? ORDER BY n
                """, (row["id"],))
                kind = row["kind"]
                sessions.append(dict(
                    id=row["id"], uid=row["uid"], file=row["file"], sample=bool(row["sample"]),
                    demo=bool(row["demo"]), modified=row["modified"] // 1_000_000,
                    title=row["title"], notes=row["notes"], favourite=row["favourite"],
                    track=layout(row), trackId=row["track"], length=row["length"],
                    kind=SESSION_TYPES[kind] if 0 <= kind < len(SESSION_TYPES) else f"Session {kind}",
                    boundaries=boundaries(row), rejected=row["rejected"], laps=[summary(lap) for lap in laps]))
            return dict(sessions=sessions, problems=problems)

    def edit(self, session, title, notes, favourite):
        if len(title) > 80 or len(notes) > 1000:
            raise LibraryError("Use up to 80 characters for a name and 1,000 for notes.")
        with self.connect() as db, db:
            if favourite is not None and not db.execute(
                    "SELECT 1 FROM laps WHERE session=? AND n=? AND issue IS NULL", (session, favourite)).fetchone():
                raise LibraryError("Choose a ready lap from this session.")
            changed = db.execute("""
                UPDATE sessions SET title=?,notes=?,favourite=? WHERE id=? AND recording IN
                (SELECT id FROM recordings WHERE present=1 AND sample=0)
            """, (title.strip(), notes.strip(), favourite, session))
            if not changed.rowcount:
                raise LibraryError("Only saved recordings can be edited. Refresh the library.")

    def selected(self, db, lap_id):
        row = db.execute("""
            SELECT l.*,s.track,s.length,s.uid,s.s2,s.s3,s.title,r.file,r.sample,r.demo,
                   r.modified,r.size,r.rejected,r.id AS recording_id
            FROM laps l JOIN sessions s ON l.session=s.id JOIN recordings r ON r.id=s.recording
            WHERE l.id=? AND r.present=1
        """, (lap_id,)).fetchone()
        if row is None:
            raise LibraryError("Recording not found. Refresh the library.")
        if row["issue"] or layout(row) == "Unknown track":
            raise LibraryError("Choose a ready lap on a known track.")
        name = row["file"]
        path = (self.examples if row["sample"] else self.folder) / name
        if path.name != name or path.is_symlink():
            raise LibraryError("Invalid recording path.")
        try:
            stat = path.stat()
        except OSError:
            stat = None
        if not stat or (row["size"], row["modified"]) != (stat.st_size, stat.st_mtime_ns):
            raise LibraryError("Recording changed or moved. Refresh the library.")
        return row, path

    def compare(self, a, b, *, report=False):
        with self.connect() as db:
            right, path_b = self.selected(db, b)
            left, path_a = self.selected(db, a) if a is not None else (None, None)
        edges = boundaries(right)
        if left is not None:
            if left["session"] == right["session"]:
                raise LibraryError("Choose laps from two different sessions.")
            if any(left[k] != right[k] for k in ("track", "length", "sample", "demo")):
                raise LibraryError("Choose two sessions on the same layout with the same track length.")
            if not boundaries(left) or not edges:
                edges = None
            elif any(abs(x-y) > 1 for x, y in zip(boundaries(left), edges)):
                raise LibraryError("Sector boundaries differ between these sessions.")
        if report:
            return self.report(left, path_a, right, path_b, edges)

        def trace(row):
            return dict(summary(row), points=json.loads(zlib.decompress(row["trace"])))

        first = trace(left) if left is not None else fastest_lap(right["track"], right["length"])
        return dict(first=first, second=trace(right), length=right["length"], boundaries=edges)

    @staticmethod
    def report(left, path_a, right, path_b, edges):
        # HTML uses every matched sample. Read each distinct recording only once.
        def describe(row):
            label = (row["title"] + " · ") if row["title"] else ""
            return f"{label}{row['file']} · UID {row['uid']}"

        def get_lap(runs, row):
            session = runs.get(int(row["uid"]))
            lap = session.laps.get(row["n"]) if session else None
            if not lap or lap.issue(row["length"]) or lap.time_ms != row["ms"]:
                raise LibraryError("This lap changed. Refresh the library.")
            return lap

        _, runs_b, rejected = read_runs(path_b)
        run = Run()
        run.track, run.length, run.boundaries = right["track"], right["length"], edges
        source = "SYNTHETIC · " if right["demo"] else ""
        if left is None:
            run.laps[right["n"]] = get_lap(runs_b, right)
            return render(run, None, layout(right), source + describe(right), rejected, f1_fastest=right["n"])
        if path_a == path_b:
            runs_a = runs_b
        else:
            _, runs_a, extra = read_runs(path_a)
            rejected += extra
        run.laps[1], run.laps[2] = get_lap(runs_a, left), get_lap(runs_b, right)
        labels = {1: f"A · Lap {left['n']}", 2: f"B · Lap {right['n']}"}
        return render(run, [1, 2], layout(right), source + "A · " + describe(left) + " / B · " + describe(right),
                      rejected, lap_labels=labels)
