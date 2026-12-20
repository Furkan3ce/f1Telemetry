# Pitwall Live user guide

[Start](#panel) · [Demo](#demo) · [Game settings](#game) · [Record and replay](#recording) · [Compare laps](#analysis) · [Sectors](#sectors) · [Troubleshooting](#troubleshooting)

<a id="panel"></a>
## Open the dashboard

On the Windows PC running F1 25, extract the entire ZIP into a folder you can write to. Install Python 3.10 or later and connect to the internet for the first launch. Double-click **[Panel.cmd](Panel.cmd)**. The launcher installs the Python dependencies in `.venv`. The dashboard comes prebuilt.

| Key | Menu option | What it does |
|---|---|---|
| 1 | Live game | Listen to F1 25 and optionally record your drive. |
| 2 | Demo | Play two clean laps without starting F1 25. |
| 3 | Restart demo | Watch an invalid second lap get restarted and completed. |
| 4 | Run tests | Run the automated checks and show the result in the command window. |

Keep the command window open while you use the dashboard. To quit, press `Ctrl+C` in that window. Closing the browser tab leaves the server running. To switch modes, stop the server and open `Panel.cmd` again.

<a id="demo"></a>
## Try the demos

**2 · Demo** takes about 16 seconds at 1×. Use the speed selector at the top right to slow down or speed up playback. The play button changes between **Pause**, **Resume** and **Play again**. **Restart playback** returns to the start of the recording.

**3 · Restart demo** takes about 20 seconds at 1×. Look for **Invalid** on lap two around 10 seconds in. At about 12 seconds, **Lap restarted** appears. The live chart and lap timer reset while the first lap stays in the results.

After either demo, open **Lap analysis**. You should see two laps marked **Ready**. The simulation compresses the drive into a short playback while preserving the lap times below.

| Selection | A · Lap 1 | B · Lap 2 | B − A |
|---|---:|---:|---:|
| Full lap | `1:20.000` | `1:21.600` | `+1.600 s` |
| S1 | `26.000` | `26.000` | `0.000 s` |
| S2 | `26.000` | `27.600` | `+1.600 s` |
| S3 | `28.000` | `28.000` | `0.000 s` |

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

1. In **Live game**, select **Record**. Complete two clean laps and keep driving for a few seconds after crossing the line so the game can confirm your final time.
2. Select **Stop** to close the file. The footer shows its name. Each capture gets a separate timestamped file under `recordings`, for example `recordings/session-20261211-143012-123456.pwl`.
3. To record another run, select **Record** again. **Keep your previous recordings and reports.** The live lap list continues across recordings within the same game session.
4. To review a single recording, stop the server with `Ctrl+C` and drag the `.pwl` file onto `Panel.cmd`. Playback opens in your browser.

<a id="analiz"></a>
<a id="analysis"></a>
## Compare two laps

Open **Lap analysis**. Choose the reference lap as **A** and the lap you want to examine as **B**. The **Time delta** chart plots B − A at the same distance along the track. A rising line means B is losing time. A falling line means B is gaining time.

In the demo the gap opens between roughly 1,640 and 2,190 m. Compare **Brake**, **Throttle** and **Speed** over that stretch to see how the two laps differ.

| What happened | What to expect |
|---|---|
| You restarted a lap near the line | Once Pitwall detects the restart, it discards the abandoned attempt and keeps earlier completed laps. |
| You rewound to the middle of a lap | The affected lap is marked **Mid-lap rewind** and excluded from comparisons. |
| You restarted the entire session | The live list switches to the new session. Saved recordings remain on disk. |

If a lap is missing from the selectors, check the **Analysis** column. A **Ready** lap has a confirmed time, a known track length and at least ten paired measurements. Samples must cover the first and last 3% of the lap with no gap larger than 3% of the track length. Invalid laps, pit laps and mid-lap rewinds are excluded.

<a id="sektorler"></a>
<a id="sectors"></a>
## Focus on a sector

**Sectors** starts enabled. The browser remembers your choice for this dashboard address. On the **Live dashboard**, dashed lines mark observed sector crossings. The lap progress bar marks the sector boundaries by distance.

1. In **Lap analysis**, select two laps. **Full lap**, **S1**, **S2** and **S3** show both times and the B − A difference. With one complete lap, each card shows its time.
2. Select **S2**. The selected distance range stays in view as you switch charts. **Time delta** starts from zero at the sector entry.
3. In the demo, select **S3**. Both laps take 28 seconds here, so the sector delta is zero. Select **Full lap** to see the gap carried over from S2.

The cards use the game’s timing data. `S3*` means Pitwall calculated the third sector by subtracting S1 and S2 from the lap time while session history was unavailable. The chart interpolates between samples and may end just before the line.

**Keyboard controls** — Use `Tab` to focus a button or card and `Enter` or `Space` to select it. Focus the analysis chart and press an arrow key (left or right) to move 10 m. Hold `Shift` for 100 m. `Home` and `End` jump to the ends of the selected range. `Esc` hides the readout.

<a id="sorunlar"></a>
<a id="troubleshooting"></a>
## Troubleshooting

| Symptom | What to check |
|---|---|
| The browser did not open | Choose 1, 2 or 3, keep the command window open and [open the local dashboard](http://127.0.0.1:8765/). |
| A port is in use | Close the previous server or any listener using the same port. You can also [change ports](docs/TERMINAL.md#port). |
| **Waiting for data** or `—` in place of values | Drive on track and check the [UDP settings](#game). Values return when fresh packets arrive. |
| **Tyre sets** is empty | Wait for the player’s tyre set packet. Some modes omit it. |
| **Time delta** is disabled | Wait for two complete laps marked **Ready**. Check the [comparison criteria](#analysis). |
| Sector cards are missing or disabled | Enable **Sectors**. If the game sends no valid boundary distances, only the full lap can be plotted. |
| A sector time shows `—` | No valid split is available yet. Cross the line and wait for session history. |
| First launch failed | Check Python and your internet connection, then [verify setup](docs/TERMINAL.md#setup). |

[Export HTML or JSONL](docs/TERMINAL.md#export) · [Packet reference](docs/ALANLAR.md) · [Lessons in Turkish](README.md)
