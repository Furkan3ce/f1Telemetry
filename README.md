# Pitwall Live · F1 25

Pitwall turns F1 25 telemetry into a local race engineering dashboard. Watch the car as you drive, record a session and compare two laps by distance to see where you gained or lost time.

[Dashboard version](web/package.json) **1.4.0** · Windows · Python 3.10+ · F1 25 UDP format **2025**

## Compare two Monza sessions

1. Extract the entire project and double-click [Panel.cmd](Panel.cmd). The first run downloads the Python dependencies. The web interface is already built.
2. Press **6** for **Session library**, then choose **Samples → Compare laps**.
3. Select **S2**. The practice lap loses `+0.600 s` here against the simulated race lap. [Compare your recordings](KULLANIM.md#library) or [try a real F1 reference](KULLANIM.md#fastest).

For your own laps, [configure F1 25](KULLANIM.md#game) and choose **1** on the same PC. The dashboard and UDP listener run on `127.0.0.1`.

| View | What you can check |
|---|---|
| Live dashboard | Speed, gear, pedal inputs, lap timing, tyre temperatures and wear |
| Lap analysis | Compare your own laps or use the fastest 2025 Grand Prix race lap on 24 standard layouts |
| Tyre sets | Fitted and spare sets, remaining life and estimated lap delta |
| Sessions | Find personal bests, compare laps from different sessions and export a report |

## Guides and reference

- [User guide](KULLANIM.md) · [Recording and replay](KULLANIM.md#recording) · [Sector comparison](KULLANIM.md#sectors) · [Troubleshooting](KULLANIM.md#troubleshooting)
- [Terminal commands and exports](docs/TERMINAL.md) · [Sample HTML report](ornekler/Ornek-Rapor.html)
- [UDP packets, event codes and field offsets](docs/ALANLAR.md) · [Python data structures](layouts.py)

## Lessons in Turkish

The lessons follow a packet from the game to the browser. You can complete the exercises with the [included demos](KULLANIM.md#demo).

| Lesson | What you will learn |
|---|---|
| [01 · UDP and headers](docs/01-udp.md) | Identify a packet from its first bytes. |
| [02 · Player car](docs/02-oyuncu.md) | Find your speed, gear and throttle among 22 cars. |
| [03 · Driving inputs and tyres](docs/03-arac.md) | Map the four wheels to their positions on the car. |
| [04 · Packets and events](docs/04-paketler.md) | Decode event details using the event code. |
| [05 · Live state](docs/05-durum.md) | Combine packets that arrive at different rates. |
| [05B · Demo generation](docs/05b-demo.md) | Reproduce the same drive without the game. |
| [06 · Raw recordings](docs/06-kayit.md) | Store packets with their original timing. |
| [07 · Lap analysis](docs/07-analiz.md) | Locate a time loss by comparing laps at the same distance. |
| [08 · Testing](docs/08-test.md) | Separate automated checks from in-game testing. |
| [09 · Restarts and rewinds](docs/09-restart.md) | Keep separate attempts at the same lap from mixing. |
| [10 · Python server](docs/10-sunucu.md) | Send telemetry to the browser with FastAPI and WebSockets. |
| [11 · React and TypeScript](docs/11-panel.md) | Plot live telemetry and lap comparisons. |
| [12 · Tracks and sectors](docs/12-sektorler.md) | Read sector boundaries and calculate sector deltas. |
| [13 · Interface language](docs/13-arayuz-dili.md) | Trace a label from the packet decoder to the dashboard and report. |
| [14 · Real race telemetry](docs/14-gercek-tur.md) | Match a track, scale reference distances and interpret the time delta. |
| [15 · Session library](docs/15-seans-kutuphanesi.md) | Index recordings in SQLite and compare laps across sessions. |
