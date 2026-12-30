"""Build an offline lap report aligned by track distance from a Pitwall recording."""

import argparse
from bisect import bisect_left
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field
from html import escape
import math
from pathlib import Path
from string import Template
from typing import NamedTuple

import capture
from protocol import CAR_COUNT, decode, event_details, player_sample
from race_reference import fastest_lap
from terminal_view import TRACKS, compound, lap_time
from timeline import Timeline


class Point(NamedTuple):
    distance: float
    ms: int
    speed: int
    throttle: float
    brake: float
    session_time: float


def sector_time(row, number):
    """Combine EA's minute and millisecond fields into a single duration."""
    minutes = getattr(row, f"m_sector{number}TimeMinutesPart")
    ms = getattr(row, f"m_sector{number}TimeMSPart")
    return (minutes * 60000 + ms or None) if ms < 60000 else None


def history_times(row):
    flags = row.m_lapValidBitFlags
    return tuple(sector_time(row, i) if flags & (1 << i) else None for i in (1, 2, 3))


@dataclass
class Lap:
    points: list[Point] = field(default_factory=list)
    time_ms: int = 0
    invalid: bool = False
    pit: bool = False
    rewound: bool = False
    tyre: str = "—"
    first_two: tuple = (None, None)
    history: tuple | None = None

    def splits(self):
        """Respect sector validity flags in session history. Otherwise derive S3 from the remaining lap time."""
        if self.history is not None:
            return self.history
        s1, s2 = self.first_two
        remaining = self.time_ms - s1 - s2 if s1 and s2 else 0
        return (s1, s2, remaining if remaining > 0 else None)

    @property
    def derived_s3(self):
        return self.history is None and self.splits()[2] is not None

    def issue(self, length):
        if self.rewound:
            return "Mid-lap rewind"
        if self.invalid:
            return "Invalid lap"
        if self.pit:
            return "Pit lap"
        if not self.time_ms:
            return "Time unconfirmed"
        if len(self.points) < 10:
            return "Too few samples"
        if not length:
            return "Missing track length"
        if self.points[0].distance > 0.03 * length or self.points[-1].distance < 0.97 * length:
            return "Incomplete lap"
        if any(b.distance - a.distance > 0.03 * length for a, b in zip(self.points, self.points[1:])):
            return "Data gap"
        return ""


class Run:
    def __init__(self):
        self.laps = defaultdict(Lap)
        self.pending = OrderedDict()
        self.length = 0
        self.track = -1
        self.session_type = 0
        self.boundaries = None
        self.tyre = "—"
        self.timeline = Timeline()

    def rewind(self, target):
        self.pending.clear()
        for number, lap in list(self.laps.items()):
            if not lap.points or lap.points[0].session_time >= target:
                del self.laps[number]
            elif lap.points[-1].session_time >= target:
                lap.points = [p for p in lap.points if p.session_time < target]
                lap.rewound = True
                lap.time_ms = 0
                lap.first_two, lap.history = (None, None), None
        self.tyre = "—"

    def consume(self, packet, action=None):
        header = packet.m_header
        kind, player = header.m_packetId, header.m_playerCarIndex
        if action is None:
            action = self.timeline.observe(packet)
        if action == "skip":
            return
        if action == "session":
            self.laps.clear()
            self.pending.clear()
            self.tyre = "—"
            self.length, self.track, self.boundaries = 0, -1, None
            self.session_type = 0
        if action in ("restart", "partial"):
            timing = packet.m_lapData[player]
            number = timing.m_currentLapNum
            # Telemetry may have arrived before lap data for this frame.
            key = (player, header.m_overallFrameIdentifier, header.m_frameIdentifier)
            current = self.pending.get(key, {})
            self.pending.clear()
            self.pending[key] = current
            for n in list(self.laps):
                if n >= number:
                    del self.laps[n]
            if action == "partial":
                self.laps[number].rewound = True
        if kind == 1:
            self.length, self.track = packet.m_trackLength, packet.m_trackId
            self.session_type = packet.m_sessionType
            s2, s3 = packet.m_sector2LapDistanceStart, packet.m_sector3LapDistanceStart
            self.boundaries = (s2, s3) if 0 < s2 < s3 < self.length else None
        elif kind == 3 and packet.m_eventStringCode == b"FLBK":
            target = event_details(packet)[2]["flashbackSessionTime"]
            if target is not None:
                self.rewind(target)
        elif player >= CAR_COUNT:
            return
        elif kind == 7:
            self.tyre = compound(packet.m_carStatusData[player])
        elif kind == 11 and packet.m_carIdx == player:
            for i in range(min(packet.m_numLaps, 100)):
                record = packet.m_lapHistoryData[i]
                if record.m_lapTimeInMS and (record.m_lapValidBitFlags & 1 or i + 1 < packet.m_numLaps):
                    lap = self.laps[i + 1]
                    lap.time_ms = record.m_lapTimeInMS
                    lap.history = history_times(record)
                    lap.invalid |= not bool(record.m_lapValidBitFlags & 1)
        elif kind in (2, 6):
            # UDP packets can arrive out of order. Match both the player and the game frame.
            key = (player, header.m_overallFrameIdentifier, header.m_frameIdentifier)
            pair = self.pending.setdefault(key, {})
            if kind == 2:
                timing = packet.m_lapData[player]
                number = timing.m_currentLapNum
                if not number:
                    self.pending.pop(key, None)
                    return
                lap = self.laps[number]
                if timing.m_sector in (1, 2):
                    s1 = sector_time(timing, 1) or lap.first_two[0]
                    s2 = sector_time(timing, 2) if timing.m_sector == 2 else None
                    lap.first_two = s1, s2 or lap.first_two[1]
                lap.invalid |= bool(timing.m_currentLapInvalid)
                lap.pit |= bool(timing.m_pitStatus or timing.m_driverStatus in (2, 3))
                if timing.m_lastLapTimeInMS and number > 1:
                    self.laps[number - 1].time_ms = timing.m_lastLapTimeInMS
                pair[2] = timing
            else:
                pair[6] = player_sample(packet)
            if len(pair) == 2:
                self.pending.pop(key)
                self.add_point(pair[2], pair[6], header.m_sessionTime)
            if len(self.pending) > 256:
                self.pending.popitem(last=False)

    def add_point(self, timing, car, timestamp):
        distance = timing.m_lapDistance
        if not math.isfinite(distance) or distance < 0 or (self.length and distance > self.length + 10):
            return
        lap = self.laps[timing.m_currentLapNum]
        if lap.points and (distance <= lap.points[-1].distance or timing.m_currentLapTimeInMS < lap.points[-1].ms):
            return
        if lap.tyre == "—":
            lap.tyre = self.tyre
        lap.points.append(Point(distance, timing.m_currentLapTimeInMS, car.speed_kmh,
                                car.throttle * 100, car.brake * 100, timestamp))


def read_runs(path):
    runs = defaultdict(Run)
    rejected = 0
    with path.open("rb") as stream:
        demo = capture.read_header(stream)
        for _, data in capture.entries(stream):
            try:
                packet = decode(data)
                runs[packet.m_header.m_sessionUID].consume(packet)
            except ValueError:
                rejected += 1
    return demo, {uid: run for uid, run in runs.items() if run.laps}, rejected


def time_delta(reference, comparison):
    """Subtract lap A's elapsed time from lap B's at matching distances, in seconds."""
    distances = [p.distance for p in reference]
    result = []
    for p in comparison:
        i = bisect_left(distances, p.distance)
        if i >= len(reference):
            break
        if reference[i].distance == p.distance:
            ref_ms = reference[i].ms
        elif i:
            a, b = reference[i - 1], reference[i]
            fraction = (p.distance - a.distance) / (b.distance - a.distance)
            ref_ms = a.ms + fraction * (b.ms - a.ms)
        else:
            continue
        result.append((p.distance, (p.ms - ref_ms) / 1000))
    return result


def chart(title, unit, series, length, low, high, boundaries=None):
    width, height = 1000, 170
    parts = [f'<section><h2>{title} <small>{unit}</small></h2>',
             f'<svg viewBox="0 -16 1080 241" role="img" aria-label="{title}, {unit}">']
    if boundaries:
        edges = (0, *boundaries, length)
        parts.append('<g class="trackMarks">')
        for i, (start, end) in enumerate(zip(edges, edges[1:]), 1):
            x = 56 + start / length * width
            center = 56 + (start + end) / (2 * length) * width
            if i > 1:
                parts.append(f'<path d="M{x:.2f} 10v176"/>')
            parts.append(f'<text x="{center:.2f}" y="2" text-anchor="middle">S{i}</text>')
        parts.append('</g>')
    for i in range(5):
        y = 16 + i * height / 4
        value = high - i * (high - low) / 4
        label = f"{value:.2f}" if unit == "s" else f"{value:.0f}"
        parts.append(f'<path class="grid" d="M56 {y}h{width}"/>'
                     f'<text x="46" y="{y + 5}" text-anchor="end">{label}</text>')
    for i in range(6):
        x = 56 + i * width / 5
        anchor = "end" if i == 5 else "middle"
        parts.append(f'<text x="{x}" y="211" text-anchor="{anchor}">{length * i / 5:.0f} m</text>')
    if low < 0 < high:
        base = 16 + high / (high - low) * height
        parts.append(f'<path class="zero" d="M56 {base}h{width}"/>')
    for idx, points in enumerate(series):
        coords = " ".join(f"{56 + distance / length * width:.2f},{16 + (high - value) / (high - low) * height:.2f}"
                          for distance, value in points)
        parts.append(f'<polyline class="line{idx}" points="{coords}"/>')
    parts.append("</svg></section>")
    return "".join(parts)


def split_summary(run, laps, names):
    if not laps:
        return ""
    edges = (0, *run.boundaries, run.length) if run.boundaries else None
    labels = ["Sector", "Distance", *names]
    if len(laps) == 2:
        labels.append(f"{names[1]} − {names[0]}")
    parts = ['<input id="showSectors" type="checkbox" checked>',
             '<label for="showSectors">Sectors</label>',
             '<div class="table splitSummary"><table><thead><tr>',
             *(f'<th scope="col">{label}</th>' for label in labels), '</tr></thead><tbody>']
    for i in range(3):
        meters = f"{round(edges[i], 1):g}–{round(edges[i+1], 1):g} m" if edges else "—"
        parts.append(f'<tr><th scope="row">S{i+1}</th><td>{meters}</td>')
        values = [lap.splits()[i] for lap in laps]
        for lap, value in zip(laps, values):
            star = "*" if i == 2 and lap.derived_s3 else ""
            parts.append(f"<td>{lap_time(value)}{star}</td>")
        if len(values) == 2:
            gap = f"{(values[1]-values[0])/1000:+.3f} s" if all(values) else "—"
            parts.append(f"<td>{gap}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table>")
    if not edges:
        parts.append("<small>Sector boundaries in this recording are missing or invalid.</small>")
    if any(lap.derived_s3 for lap in laps):
        parts.append("<small>* S3 is calculated as lap time minus S1 and S2.</small>")
    parts.append("</div>")
    return "".join(parts)


def render(run, selected, title, source, rejected, *, f1_fastest=None, lap_labels=None):
    laps = sorted(run.laps.items())
    usable = [n for n, lap in laps if not lap.issue(run.length)]
    if f1_fastest is not None:
        if selected or f1_fastest not in usable:
            raise ValueError(f"Choose one complete, valid player lap from {usable}.")
        selected = [f1_fastest]
    elif selected:
        if len(set(selected)) != 2 or not set(selected).issubset(usable):
            raise ValueError(f"Choose two different complete, valid laps from {usable}.")
    elif usable:
        best = min(usable, key=lambda n: run.laps[n].time_ms)
        selected = [best] + [n for n in usable if n != best][-1:]
    else:
        selected = []

    charts, legend, rows = [], [], []
    selected_laps = [run.laps[n] for n in selected]
    names = [lap_labels[n] if lap_labels else f"Lap {n}" for n in selected]
    if f1_fastest is not None:
        race = fastest_lap(run.track, run.length)
        names = [f"A · {race.driver} 2025 · Lap {race.n}", f"B · Lap {f1_fastest}"]
        selected_laps.insert(0, Lap(time_ms=race.ms, history=race.splits, tyre=race.tyre or "—",
                                    points=[Point(*p, p[1] / 1000) for p in race.points]))
    note = "Record two complete, valid laps to see the time delta chart."
    for idx, lap in enumerate(selected_laps):
        legend.append(f'<span class="key{idx}">{names[idx]} · {lap_time(lap.time_ms)} · {escape(lap.tyre)}</span>')
    if selected:
        for field_name, label, unit in (("speed", "Speed", "km/h"), ("throttle", "Throttle", "%"), ("brake", "Brake", "%")):
            series = [[(p.distance, getattr(p, field_name)) for p in lap.points] for lap in selected_laps]
            if field_name == "brake" and f1_fastest is not None:
                # Preserve on/off transitions instead of interpolating pedal pressure.
                samples = series[0]
                steps = [samples[0]]
                for (_, previous), (distance, value) in zip(samples, samples[1:]):
                    if previous != value:
                        steps.append((distance, previous))
                    steps.append((distance, value))
                series[0] = steps
                label, unit = "Brake", "A on/off · B %"
            cap = 100
            if field_name == "speed":
                cap = max(40, math.ceil(max(v for line in series for _, v in line) / 40) * 40)
            charts.append(chart(label, unit, series, run.length, 0, cap, run.boundaries))
    if len(selected_laps) == 2:
        first, second = selected_laps
        delta = time_delta(first.points, second.points)
        bound = max(0.1, math.ceil(max(abs(v) for _, v in delta) * 10) / 10)
        charts.insert(1, chart(f"Time delta · {names[1]} − {names[0]}", "s",
                               [delta], run.length, -bound, bound, run.boundaries))
        gap = (second.time_ms - first.time_ms) / 1000
        if f1_fastest is not None:
            note = (f"Finish gap {gap:+.3f} s. Positive means your lap was slower than the fastest "
                    "2025 Grand Prix race lap. The race trace is scaled to the game track length. "
                    "Sector cards use recorded times. Race braking is on (100) or off (0). "
                    "Race data from TracingInsights / FastF1.")
        elif lap_labels:
            note = f"Finish gap {gap:+.3f} s. A positive delta means B was slower than A."
        else:
            note = (f"Finish gap {gap:+.3f} s. A positive delta means lap {selected[1]} reached "
                    f"the same distance later than lap {selected[0]}.")
    elif not selected:
        note = "No laps qualify for comparison. Check the status of each lap in the table below."

    for n, lap in laps:
        peak = max((p.speed for p in lap.points), default="—")
        label = lap_labels[n] if lap_labels else n
        rows.append(f"<tr><td>{label}</td><td>{lap_time(lap.time_ms)}</td><td>{escape(lap.tyre)}</td>"
                    f"<td>{peak}</td><td>{len(lap.points)}</td><td>{lap.issue(run.length) or 'Valid'}</td></tr>")
    template = Template(Path(__file__).with_name("report_template.html").read_text(encoding="utf-8"))
    return template.substitute(title=escape(title), source=escape(source), legend="".join(legend),
                               count=len(usable), length=run.length or "—", rejected=rejected,
                               note=note, sectors=split_summary(run, selected_laps, names),
                               charts="".join(charts), rows="".join(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="New HTML file")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--laps", nargs=2, type=int, metavar=("REFERENCE", "LAP"))
    selection.add_argument("--f1-fastest", type=int, metavar="LAP",
                           help="Compare the 2025 race fastest lap (A) with a recorded player lap (B)")
    parser.add_argument("--session", type=int, help="Session UID")
    args = parser.parse_args()
    try:
        demo, runs, rejected = read_runs(args.recording)
        if not runs:
            raise ValueError("No player lap data found in this recording.")
        if len(runs) > 1 and args.session is None:
            raise ValueError(f"Use --session to select a UID from {list(runs)}.")
        uid = args.session if args.session is not None else next(iter(runs))
        if uid not in runs:
            raise ValueError(f"Unknown UID. Select a session from {list(runs)}.")
        run = runs[uid]
        label = "DEMO · SYNTHETIC" if demo else "LOCAL RECORDING"
        track = TRACKS.get(run.track, "Demo circuit" if demo else "Unknown track")
        page = render(run, args.laps, track, f"{label} / {args.recording.name} / UID {uid}", rejected,
                      f1_fastest=args.f1_fastest)
        output = args.output or args.recording.with_suffix(".html")
        with output.open("x", encoding="utf-8") as file:
            file.write(page)
        print(f"Report saved · {output.resolve()}")
    except FileExistsError:
        parser.error("Report already exists. Choose a new filename with -o.")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
