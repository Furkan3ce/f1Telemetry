"""Pitwall ham kaydından çevrimdışı, mesafeye göre hizalanmış tur raporu."""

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
from terminal_view import TRACKS, compound, lap_time
from timeline import Timeline


class Point(NamedTuple):
    distance: float
    ms: int
    speed: int
    throttle: float
    brake: float
    session_time: float


@dataclass
class Lap:
    points: list[Point] = field(default_factory=list)
    time_ms: int = 0
    invalid: bool = False
    pit: bool = False
    rewound: bool = False
    tyre: str = "—"

    def issue(self, length):
        if self.rewound:
            return "Geri sarma"
        if self.invalid:
            return "Geçersiz tur"
        if self.pit:
            return "Pit turu"
        if not self.time_ms:
            return "Süre kesinleşmedi"
        if len(self.points) < 10:
            return "Yetersiz örnek"
        if not length:
            return "Pist uzunluğu eksik"
        if self.points[0].distance > 0.03 * length or self.points[-1].distance < 0.97 * length:
            return "Eksik tur"
        if any(b.distance - a.distance > 0.03 * length for a, b in zip(self.points, self.points[1:])):
            return "Veri boşluğu"
        return ""


class Run:
    def __init__(self):
        self.laps = defaultdict(Lap)
        self.pending = OrderedDict()
        self.length = 0
        self.track = -1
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
        if action in ("restart", "partial"):
            timing = packet.m_lapData[player]
            number = timing.m_currentLapNum
            # Telemetri bu karede tur paketinden önce ulaşmış olabilir.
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
                    lap.invalid |= not bool(record.m_lapValidBitFlags & 1)
        elif kind in (2, 6):
            # UDP sırası değişebilir. Yalnız aynı oyuncu ve oyun karesini birleştir.
            key = (player, header.m_overallFrameIdentifier, header.m_frameIdentifier)
            pair = self.pending.setdefault(key, {})
            if kind == 2:
                timing = packet.m_lapData[player]
                number = timing.m_currentLapNum
                if not number:
                    self.pending.pop(key, None)
                    return
                lap = self.laps[number]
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
    """Ortak mesafelerde ikinci turun geçen süresinden ilkini çıkar (saniye)."""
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


def chart(title, unit, series, length, low, high):
    width, height = 1000, 170
    parts = [f'<section><h2>{title} <small>{unit}</small></h2>',
             f'<svg viewBox="0 0 1080 225" role="img" aria-label="{title}, {unit}">']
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


def render(run, selected, title, source, rejected):
    laps = sorted(run.laps.items())
    usable = [n for n, lap in laps if not lap.issue(run.length)]
    if selected:
        if len(set(selected)) != 2 or not set(selected).issubset(usable):
            raise ValueError(f"İki farklı, geçerli ve tam tur seç. Uygun turlar: {usable}")
    elif usable:
        best = min(usable, key=lambda n: run.laps[n].time_ms)
        selected = [best] + [n for n in usable if n != best][-1:]
    else:
        selected = []

    charts, legend, rows = [], [], []
    selected_laps = [run.laps[n] for n in selected]
    note = "İki tam, geçerli tur kaydettiğinde zaman farkı grafiği de oluşur."
    for idx, n in enumerate(selected):
        lap = run.laps[n]
        legend.append(f'<span class="key{idx}">Tur {n} · {lap_time(lap.time_ms)} · {lap.tyre}</span>')
    if selected:
        for field_name, label, unit in (("speed", "Hız", "km/sa"), ("throttle", "Gaz", "%"), ("brake", "Fren", "%")):
            series = [[(p.distance, getattr(p, field_name)) for p in lap.points] for lap in selected_laps]
            cap = 100
            if field_name == "speed":
                cap = max(40, math.ceil(max(v for line in series for _, v in line) / 40) * 40)
            charts.append(chart(label, unit, series, run.length, 0, cap))
    if len(selected) == 2:
        first, second = selected_laps
        delta = time_delta(first.points, second.points)
        bound = max(0.1, math.ceil(max(abs(v) for _, v in delta) * 10) / 10)
        charts.insert(1, chart(f"Zaman farkı · Tur {selected[1]} − Tur {selected[0]}", "s",
                               [delta], run.length, -bound, bound))
        gap = (second.time_ms - first.time_ms) / 1000
        note = (f"Finiş farkı {gap:+.3f} s. Grafikte pozitif değer, {selected[1]}. turun "
                f"aynı mesafeye {selected[0]}. turdan daha geç ulaştığını gösterir.")
    elif not selected:
        note = "Karşılaştırmaya uygun tur bulunamadı. Aşağıdaki tabloda her turun durumu yer alıyor."

    for n, lap in laps:
        peak = max((p.speed for p in lap.points), default="—")
        rows.append(f"<tr><td>{n}</td><td>{lap_time(lap.time_ms)}</td><td>{lap.tyre}</td>"
                    f"<td>{peak}</td><td>{len(lap.points)}</td><td>{lap.issue(run.length) or 'Geçerli'}</td></tr>")
    template = Template(Path(__file__).with_name("report_template.html").read_text(encoding="utf-8"))
    return template.substitute(title=escape(title), source=escape(source), legend="".join(legend),
                               count=len(usable), length=run.length or "—", rejected=rejected,
                               note=note, charts="".join(charts), rows="".join(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="Yeni HTML dosyası")
    parser.add_argument("--laps", nargs=2, type=int, metavar=("REFERANS", "TUR"))
    parser.add_argument("--session", type=int, help="Seans UID")
    args = parser.parse_args()
    try:
        demo, runs, rejected = read_runs(args.recording)
        if not runs:
            raise ValueError("Kayıtta oyuncuya ait tur verisi bulunamadı.")
        if len(runs) > 1 and args.session is None:
            raise ValueError(f"Bir seans seçmek için --session kullan. UID listesi: {list(runs)}")
        uid = args.session if args.session is not None else next(iter(runs))
        if uid not in runs:
            raise ValueError(f"Bu UID bulunamadı. Seanslar: {list(runs)}")
        run = runs[uid]
        label = "DEMO · SENTETİK" if demo else "YEREL KAYIT"
        track = TRACKS.get(run.track, "Örnek pist" if demo else "Pist bilgisi yok")
        page = render(run, args.laps, track, f"{label} / {args.recording.name} / UID {uid}", rejected)
        output = args.output or args.recording.with_suffix(".html")
        with output.open("x", encoding="utf-8") as file:
            file.write(page)
        print(f"Rapor hazır · {output.resolve()}")
    except FileExistsError:
        parser.error("Rapor zaten var. -o ile yeni bir dosya adı seç.")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
