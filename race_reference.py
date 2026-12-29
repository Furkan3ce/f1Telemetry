"""Read the fastest 2025 Grand Prix lap for the active F1 25 track."""

from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import re
import sqlite3

from terminal_view import TRACKS

DATABASE = Path(__file__).resolve().parent / "reference" / "F1_2025.sqlite"


class ReferenceUnavailable(ValueError):
    """Missing reference data must leave local lap analysis available."""


@dataclass(frozen=True)
class FastestLap:
    driver: str
    n: int
    ms: int
    tyre: str | None
    splits: tuple[int, int, int]
    # Game distance in metres, elapsed ms, km/h, throttle %, binary brake display.
    points: list[tuple[float, int, int, int, int]]


def fastest_lap(track_id: int, length: int) -> FastestLap:
    if length <= 0:
        raise ReferenceUnavailable("Waiting for the track length.")
    if track_id in (39, 40, 41):
        raise ReferenceUnavailable("Reverse layouts have no 2025 Grand Prix lap.")
    if track_id not in TRACKS:
        raise ReferenceUnavailable("No 2025 race lap for this layout.")
    try:
        # Match the session's numeric ID, never a translated name or guessed length.
        with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
            row = db.execute("""
                SELECT driver, lap_number, lap_ms, compound, sector1_ms, sector2_ms, sector3_ms
                FROM reference_laps JOIN laps USING (track_id, driver, lap_number)
                WHERE track_id = ? AND role = 'fastest' AND clean = 1
            """, (track_id,)).fetchone()
            if row is None:
                raise ReferenceUnavailable("No clean 2025 fastest lap for this track.")
            points = db.execute("""
                SELECT round(progress * ?, 2), elapsed_ms, speed_kmh, throttle_pct, brake_display
                FROM pitwall_points
                WHERE track_id = ? AND role = 'fastest' ORDER BY sample
            """, (length, track_id)).fetchall()
    except sqlite3.Error as error:
        raise ReferenceUnavailable("Cannot read reference/F1_2025.sqlite. Check the installation.") from error

    driver, number, ms, compound, *splits = row
    if not (isinstance(driver, str) and re.fullmatch("[A-Z]{3}", driver)
            and all(isinstance(t, int) and t > 0 for t in (number, ms, *splits))
            and sum(splits) == ms and (compound is None or isinstance(compound, str))):
        raise ReferenceUnavailable("Invalid 2025 reference timing.")
    if (len(points) < 10 or points[0][:2] != (0, 0) or points[-1][:2] != (length, ms)
            or any(not all(isinstance(v, (int, float)) for v in point)
                   or not 0 <= point[2] <= 400 or not 0 <= point[3] <= 100
                   or point[4] not in (0, 100) for point in points)
            or any(not 0 < b[0] - a[0] <= length * .03 or b[1] < a[1]
                   for a, b in zip(points, points[1:]))):
        raise ReferenceUnavailable("Incomplete 2025 reference telemetry.")
    return FastestLap(driver, number, ms, compound.title() if compound else None, tuple(splits), points)
