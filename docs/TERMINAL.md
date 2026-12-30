# Terminal commands and file tools

For [everyday use](../KULLANIM.md), open `Panel.cmd`. Use the commands below to inspect packets, export recordings or troubleshoot a connection.

Open the project folder in File Explorer, type `powershell` in the address bar and press Enter. These examples use the `.venv` created by the launcher. Run each command separately.

## Choose a mode directly

| Task | PowerShell command |
|---|---|
| Live game | `.\Panel.cmd --game` |
| Two clean laps | `.\Panel.cmd --demo` |
| Restart demo | `.\Panel.cmd --restart` |
| Monza demo | `.\Panel.cmd --monza` |
| Session library without UDP | `.\Panel.cmd --library` |
| Run tests | `.\Panel.cmd --check` |
| Replay a recording | `.\Panel.cmd .\ornekler\demo.pwl` |

<a id="rapor"></a>
<a id="export"></a>
## Create an HTML report or JSONL export

The first command creates a standalone HTML report. The second writes one JSON object per decoded packet, including its fields and elapsed time.

```powershell
.\.venv\Scripts\python.exe .\analyze.py .\ornekler\demo.pwl --laps 1 2 -o comparison.html
.\.venv\Scripts\python.exe .\listen_udp.py --replay .\ornekler\demo.pwl --speed 0 --export demo.jsonl
```

For your own session, replace `.\ornekler\demo.pwl` with a file under `recordings`. Quote paths containing spaces. Choose a new output name each time. The tools refuse to overwrite existing files.

- `--laps` takes the reference lap first and the comparison lap second. By default, the report uses the fastest eligible lap and the last other eligible lap.
- Without `-o`, the report uses the recording’s base name and folder. Keep the `.pwl` for replay.
- If the recording contains multiple sessions, the tool lists their UIDs. Add the one you want, for example `--session 1234`.
- Open the [sample HTML report](../ornekler/Ornek-Rapor.html) in your browser. **Sectors** toggles the split table and chart markers together. For a closer look at one sector, use [Lap analysis](../KULLANIM.md#sectors).

<a id="fastest"></a>
## Export the fastest race lap against your lap

```powershell
.\.venv\Scripts\python.exe .\analyze.py .\ornekler\monza.pwl --f1-fastest 1 -o monza-comparison.html
```

The number after `--f1-fastest` is your recorded lap number. The tool looks up the fastest clean 2025 race lap for the recording’s track as A and uses your selected lap as B. The [Monza sample](../ornekler/Monza-2025.html) shows a finish gap of `+0.600 s`. With your own recording, choose a [valid, complete lap](../KULLANIM.md#analysis). Use only one of `--f1-fastest` and `--laps`. If the track has no race reference, the command explains why and leaves the output path untouched.

<a id="queries"></a>
## Inspect dashboard lap data

While the dashboard is running at its default address, open a second PowerShell window.

```powershell
$laps = Invoke-RestMethod http://127.0.0.1:8765/api/laps
$laps | Select-Object n,ms,tyre,issue,valid,splits,derivedS3
$reference = Invoke-RestMethod http://127.0.0.1:8765/api/reference
$reference.lap | Select-Object driver,n,ms,tyre,splits
```

The two-lap demo returns player times of `80000` and `81600` ms. With the Monza demo, the player time is `81501` ms and the reference is `NOR`, lap `53`, `80901` ms. If no reference is available, read `$reference.reason`.

<a id="library"></a>
## Inspect a saved pair

Start `.\Panel.cmd --library` and run these commands in another PowerShell window. Use the database lap IDs from the response. Both example laps have the same in-game lap number.

```powershell
$url = 'http://127.0.0.1:8765/api/library'
$library = Invoke-RestMethod $url
$library.problems
$samples = $library.sessions | Where-Object { $_.sample }
$a = ($samples | Where-Object { $_.file -eq 'monza.pwl' }).laps[0].id
$b = ($samples | Where-Object { $_.file -eq 'monza-practice.pwl' }).laps[0].id
$pair = Invoke-RestMethod "$url/compare?a=$a&b=$b"
$pair.second.ms - $pair.first.ms
```

Expect `600` milliseconds. Omit `a` to use the fastest supported 2025 race lap as A. To download a full report, use [Export HTML](../KULLANIM.md#library). The [field reference](ALANLAR.md#library) explains which values come from the index.

<a id="paket"></a>
<a id="packets"></a>
## Inspect packets

```powershell
.\.venv\Scripts\python.exe .\listen_udp.py --demo --headers --speed 0
.\.venv\Scripts\python.exe .\listen_udp.py --demo --compact
.\.venv\Scripts\python.exe .\listen_udp.py --demo --tyres
.\.venv\Scripts\python.exe .\listen_udp.py --replay .\ornekler\restart.pwl --inspect 6 --speed 0
```

| Option | What to expect |
|---|---|
| `--headers` | Counts by packet type. The two-lap demo contains 1,778 packets across 16 types. |
| `--compact` | The player’s speed, gear and throttle. |
| `--tyres` | Fitted and spare tyre sets. |
| `--inspect 6` | The first Car Telemetry packet as JSON, then the program exits. Choose any ID from the [field reference](ALANLAR.md). |
| `--speed 0` | Skip playback delays in demo or replay mode. |

<a id="udp"></a>
## Test UDP without the dashboard

Stop any dashboard that is listening on the same UDP port. The first example listens to the game for 30 seconds. The second starts a separate recording. Press `Ctrl+C` to finish it.

```powershell
.\.venv\Scripts\python.exe .\listen_udp.py --headers --duration 30
.\.venv\Scripts\python.exe .\listen_udp.py --record test.pwl
```

To test the UDP connection without F1 25, open two PowerShell windows in the project folder. Start the listener in the first window.

```powershell
.\.venv\Scripts\python.exe .\listen_udp.py --port 20778 --headers
```

Run the sender in the second window. Once it finishes, stop the listener with `Ctrl+C`.

```powershell
.\.venv\Scripts\python.exe .\send_demo.py --port 20778
```

The listener treats these packets as live input. To create a recording marked as synthetic, use the built-in demo.

```powershell
.\.venv\Scripts\python.exe .\listen_udp.py --demo --record practice.pwl --speed 0
```

<a id="port"></a>
## Change a port

The UDP port receives packets from the game. The HTTP port serves the browser dashboard. These options apply only to the current run.

```powershell
.\.venv\Scripts\python.exe .\hud.py --port 20778 --open
.\.venv\Scripts\python.exe .\hud.py --http 8766 --open
```

For the first command, set the game’s UDP port to `20778` too. The second command leaves the game settings unchanged and opens `http://127.0.0.1:8766/`.

<a id="kurulum"></a>
<a id="setup"></a>
## Check the first launch

Run `.\Panel.cmd` in PowerShell to read any error messages. If the launcher could not create the environment, check that your Windows installation of Python 3.10 or later includes `venv` and `pip`. With the `py` launcher, you can create the environment manually.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\Panel.cmd --check
```

If `py` is unavailable, use `python -m venv .venv` for the first command. Check for `OK` at the end of the test output. If any tests were skipped, read the reason next to each one.

<a id="build"></a>
## Rebuild the web interface

The packaged dashboard is ready to use. For frontend development, install Node.js 22 and npm. Run `npm.cmd ci` on first setup and when the lockfile changes. The build checks TypeScript and refreshes `web/dist`.

```powershell
Set-Location .\web
npm.cmd ci
npm.cmd run build
Set-Location ..
```

Refresh the running dashboard or [start a demo](../KULLANIM.md#demo).

<a id="watch"></a>
## Rerun tests on changes

```powershell
.\.venv\Scripts\python.exe .\check.py --watch
```

Leave the command window open while you edit the project. Press `Ctrl+C` to stop watching.

[User guide](../KULLANIM.md) · [Test coverage lesson in Turkish](08-test.md)
