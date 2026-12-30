# Pitwall Live user guide

[Start](#panel) · [Demos](#demo) · [Game settings](#game) · [Record and replay](#recording) · [Session library](#library) · [Same session](#analysis) · [F1 2025 fastest](#fastest) · [Sectors](#sectors) · [Troubleshooting](#troubleshooting)

<a id="panel"></a>
## Open the dashboard

On Windows, extract the entire ZIP into a folder you can write to. Install Python 3.10 or later and connect to the internet for the first launch. Double-click **[Panel.cmd](Panel.cmd)**. The launcher installs the Python dependencies in `.venv`. The dashboard comes prebuilt. Run **Live game** on the PC running F1 25.

| Key | Menu option | What it does |
|---|---|---|
| 1 | Live game | Listen to F1 25 and optionally record your drive. |
| 2 | Demo | Play two clean laps without starting F1 25. |
| 3 | Restart demo | Watch an invalid second lap get restarted and completed. |
| 4 | Run tests | Run the automated checks and show the result in the command window. |
| 5 | Monza demo | Compare a synthetic player lap with the fastest lap of the 2025 Italian Grand Prix. |
| 6 | Session library | Browse saved laps and [compare two sessions](#library) offline. No game or UDP port required. |

Keep the command window open while you use the dashboard. To quit, press `Ctrl+C` in that window. Closing the browser tab leaves the server running. To switch modes, stop the server and open `Panel.cmd` again.

<a id="demo"></a>
## Try the demos

**2 · Demo** takes about 16 seconds at 1×. Use the speed selector at the top right to slow down or speed up playback. The play button changes between **Pause**, **Resume** and **Play again**. **Restart playback** returns to the start of the recording.

**3 · Restart demo** takes about 20 seconds at 1×. Look for **Invalid** on lap two around 10 seconds in. At about 12 seconds, **Lap restarted** appears. The live chart and lap timer reset while the first lap stays in the results.

After demo 2 or 3, open **Lap analysis → My laps**. You should see two laps marked **Ready**. Both demos use a fictional circuit, so the real race option is disabled. The simulation compresses the drive into a short playback while preserving the lap times below.

| Selection | A · Lap 1 | B · Lap 2 | B − A |
|---|---:|---:|---:|
| Full lap | `1:20.000` | `1:21.600` | `+1.600 s` |
| S1 | `26.000` | `26.000` | `0.000 s` |
| S2 | `26.000` | `27.600` | `+1.600 s` |
| S3 | `28.000` | `28.000` | `0.000 s` |

**5 · Monza demo** takes about 8 seconds at 1×. It contains one synthetic player lap. Follow the [race comparison](#fastest) to see how it compares with the real race lap.

<a id="oyun"></a>
<a id="game"></a>
## Connect F1 25

In the game, go to **Game Options → Settings → Telemetry Settings**. Use these settings for the default local connection.

| Game setting | Value |
|---|---|
| UDP Telemetry | On |
| UDP Broadcast Mode | Off |
| UDP IP Address | `127.0.0.1` |
| UDP Port | `20777` |
| UDP Send Rate | `20 Hz` recommended |
| UDP Format | `2025` |

Choose **1 · Live game** in the launcher. **Waiting for data** changes to **Live** once car telemetry arrives. To save the entire drive, select **Record** before you go out on track.

- **Live dashboard** shows speed, gear, engine speed, DRS, fuel, ERS and steering. The **Telemetry** chart shows speed on the left axis and throttle and brake on the right. Choose a window of 5, 10 or 20 seconds.
- **Lap timing** highlights a sector in purple when it matches or beats the corresponding sector of your best lap.
- **Tyre status** shows the front of the car at the top. Switch between **Inner** and **Surface** temperatures. Each wheel also shows wear as a percentage and pressure in psi.
- **Tyre sets** lists the fitted compound, spare sets and remaining life. A negative **Lap delta** means the game expects that set to be faster than the fitted set.

<a id="kayit"></a>
<a id="recording"></a>
## Record, replay and start another run

1. In **Live game**, select **Record** before the start line. Complete one clean lap per session for the library or two in the same session for **My laps**. Keep driving for a few seconds after crossing the line so the game can confirm your final time.
2. Select **Stop** to close the file. The footer shows its name. Each capture gets a separate timestamped file under `recordings`, for example `recordings/session-20261211-143012-123456.pwl`.
3. To record another run, select **Record** again. **Keep your previous recordings and reports.** The live lap list continues across recordings within the same game session.
4. To review a single recording, stop the server with `Ctrl+C` and drag the `.pwl` file onto `Panel.cmd`. Playback opens in your browser.

<a id="library"></a>
## Compare laps from different sessions

Press **6 · Session library** for **Offline mode** or open the **Sessions** tab during live driving, a demo or replay. **Stop** closes a live recording and adds it to the library. You can browse earlier sessions while recording.

**Try it first** — Choose **Samples** or **Try sample laps**. Leave **A** on Monza · Race and **B** on Monza · Practice 1. Select **Compare laps**. Both are simulated lap 1, each from its own file. Neither counts towards your personal bests.

| Selection | A · Race | B · Practice 1 | B − A |
|---|---:|---:|---:|
| Full lap | `1:21.501` | `1:22.101` | `+0.600 s` |
| S1 | `26.810` | `26.810` | `0.000 s` |
| S2 | `27.981` | `28.581` | `+0.600 s` |
| S3 | `26.710` | `26.710` | `0.000 s` |

**Use your own recordings**

1. Choose **Recordings** and a track. The library scans completed `.pwl` files directly inside `recordings`. To add a file from elsewhere, copy it there under a unique name and select **Refresh**. A file containing multiple game sessions can appear in several rows.
2. Expand a row in **Session list** to check lap times and [eligibility](#analysis). Use **Session name**, **Notes** and **Favourite lap** to mark a useful run, then **Save details**. Choose **Use fastest lap** to clear the star. The date comes from the file’s last modification time on your PC.
3. Choose a session and a **Ready** lap for **A** (reference), then a different session and lap for **B** (comparison). The row buttons **A** and **B** select the favourite or fastest eligible lap. The date, session type and compound filters narrow the list. With a compound selected, the row buttons choose the fastest eligible lap on that compound. **Personal bests** covers the whole selected layout. Its sector times may come from different laps.
4. Select **Compare laps**. Positive **Time delta** means B is slower. Select a [sector](#sectors) and switch between **Brake**, **Throttle** and **Speed** to investigate. **Back to library** keeps your pair. Use **Swap laps** to reverse the comparison.
5. **Export HTML** downloads a standalone report through your browser. The report includes recording filenames, session identifiers and saved names. Notes stay local. Keep both source files available during export.

Both laps must share a track ID, direction and length. When both sessions have sector boundaries, they must agree within one metre. If either lacks boundaries you can compare the full lap. With only one eligible session on a supported layout, use [**F1 2025 fastest**](#fastest) as A.

**Backups** — Close Pitwall and copy the entire `recordings` folder. It holds the original `.pwl` files for replay and reports, plus `library.sqlite3` for the index, names, notes and favourites. Keep filenames and modification times intact. Renaming or replacing a recording can detach its saved details. The index can be rebuilt from raw recordings, but the annotations exist only in the database.

<a id="analiz"></a>
<a id="analysis"></a>
## Compare two laps in the same session

Open **Lap analysis** and choose **My laps**. Choose the reference lap as **A** and the lap you want to examine as **B**. The **Time delta** chart plots B − A at the same distance along the track. A rising line means B is losing time. A falling line means B is gaining time.

In the two-lap demo the gap opens between roughly 1,640 and 2,190 m. Compare **Brake**, **Throttle** and **Speed** over that stretch to see how the two laps differ.

| What happened | What to expect |
|---|---|
| You restarted a lap near the line | Once Pitwall detects the restart, it discards the abandoned attempt and keeps earlier completed laps. |
| You rewound to the middle of a lap | The affected lap is marked **Mid-lap rewind** and excluded from comparisons. |
| You restarted the entire session | The live list switches to the new session. Saved recordings remain on disk. |

If a lap is missing from the selectors, check the **Analysis** column. A **Ready** lap has a confirmed time, a known track length and at least ten paired measurements. Samples must cover the first and last 3% of the lap with no gap larger than 3% of the track length. Invalid laps, pit laps and mid-lap rewinds are excluded.

<a id="fastest"></a>
## Compare with the fastest 2025 race lap

1. Choose **5 · Monza demo**, drive in **Live game** or replay a recording from one of the 24 standard Grand Prix layouts. Wait for one player lap marked **Ready**.
2. Open **Lap analysis** and select **F1 2025 fastest**. Pitwall matches the session’s track automatically. **A** shows the real driver code, lap number, time and compound when available. Choose your lap in **B**.
3. Select **Time delta**. A positive finish gap means your lap was slower. A negative gap means it was faster. Switch to **My laps** to compare laps from your session.

In the Monza demo, **A** is NOR’s lap 53 (`1:20.901`). **B** is a simulated lap (`1:21.501`). Select **S2** to see the entire `+0.600 s` loss. A took `27.381 s` and B took `27.981 s`. S1 and S3 each show `0.000 s`. The real lap stays out of your personal lap list and best time.

**How to read the charts** — Pitwall scales the race trace to the game track length. Individual braking points and sector boundaries can differ between the game and the real circuit. The sector cards compare recorded times directly. On **Brake**, the race trace shows the brake switch as on (100) or off (0). Your trace shows pedal input as a percentage. Use the race trace to compare braking locations.

The reference comes from the main 2025 Grand Prix race. Fuel load, tyres, track conditions and game physics may differ from your session. The [bundled data](docs/ALANLAR.md#reference) works offline. [Export a race comparison](docs/TERMINAL.md#fastest).

<a id="sektorler"></a>
<a id="sectors"></a>
## Focus on a sector

**Sectors** starts enabled. The browser remembers your choice for this dashboard address. On the **Live dashboard**, dashed lines mark observed sector crossings. The lap progress bar marks the sector boundaries by distance.

1. Choose a comparison in **Lap analysis** or the [session library](#library). **Full lap**, **S1**, **S2** and **S3** show both times and the B − A difference. With one complete lap in **My laps**, each card shows its time.
2. Select **S2**. The selected distance range stays in view as you switch charts. **Time delta** starts from zero at the sector entry.
3. In the two-lap demo, select **S3**. Both laps take 28 seconds here, so the sector delta is zero. Select **Full lap** to see the gap carried over from S2.

The cards use recorded sector times. `S3*` means Pitwall calculated the third sector by subtracting S1 and S2 from your lap time while game session history was unavailable. The chart interpolates between samples and may end just before the line.

**Keyboard controls** — Use `Tab` to focus a button or card and `Enter` or `Space` to select it. Focus the analysis chart and press an arrow key (left or right) to move 10 m. Hold `Shift` for 100 m. `Home` and `End` jump to the ends of the selected range. `Esc` hides the readout.

<a id="sorunlar"></a>
<a id="troubleshooting"></a>
## Troubleshooting

| Symptom | What to check |
|---|---|
| The browser did not open | Choose 1, 2, 3, 5 or 6, keep the command window open and [open the local dashboard](http://127.0.0.1:8765/). |
| A session is missing | Select **Stop** if still recording. Check **Recordings**, the selected layout and file warnings. Use **Clear filters** if shown, then **Refresh**. Leave time for the first scan of a large folder. |
| **Compare laps** is unavailable | Check that both sessions have a **Ready** lap on the same known layout. For two laps in one session, use [**My laps**](#analysis). |
| A port is in use | Close the previous server or any listener using the same port. You can also [change ports](docs/TERMINAL.md#port). |
| **Waiting for data** or `—` in place of values | Drive on track and check the [UDP settings](#game). Values return when fresh packets arrive. |
| **Tyre sets** is empty | Wait for the player’s tyre set packet. Some modes omit it. |
| **Time delta** is disabled | Check the [comparison criteria](#analysis). **My laps** needs two **Ready** laps. **F1 2025 fastest** needs one. |
| **F1 2025 fastest** is disabled | Check the message beside the selector. Reverse layouts and the fictional demo circuit have no race reference. For a database error, check `reference/F1_2025.sqlite` and reopen **Lap analysis**. **My laps** remains available. |
| Sector cards are missing or disabled | Enable **Sectors**. If the game sends no valid boundary distances, only the full lap can be plotted. |
| A sector time shows `—` | No valid split is available yet. Cross the line and wait for session history. |
| First launch failed | Check Python and your internet connection, then [verify setup](docs/TERMINAL.md#setup). |

[Export HTML or JSONL](docs/TERMINAL.md#export) · [Packet reference](docs/ALANLAR.md) · [Lessons in Turkish](README.md)
