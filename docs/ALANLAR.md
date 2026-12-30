# Pitwall Live · F1 25 UDP 2025 field reference

[Inspect packets](TERMINAL.md#packets) · [Events lesson in Turkish](04-paketler.md) · [User guide](../KULLANIM.md)

The tables follow [layouts.py](../layouts.py). Each offset starts at byte zero of its containing structure. For multidimensional arrays, the outer index comes first. The prefixes `u` and `i` denote unsigned and signed integers. `f32` and `f64` are floating-point types. Numeric suffixes give the width in bits. A `char[32]` name holds up to 32 bytes of UTF-8 data. All numbers use little-endian byte order.

| ID | Structure | Bytes | Contents |
|---:|---|---:|---|
| 0 | [PacketMotionData](#packetmotiondata) | 1349 | Motion, position and g-forces |
| 1 | [PacketSessionData](#packetsessiondata) | 753 | Track, weather, rules and session settings |
| 2 | [PacketLapData](#packetlapdata) | 1285 | Lap, sector, position and pit status |
| 3 | [PacketEventData](#packeteventdata) | 45 | Event code and details |
| 4 | [PacketParticipantsData](#packetparticipantsdata) | 1284 | Drivers, names and colours |
| 5 | [PacketCarSetupData](#packetcarsetupdata) | 1133 | Car setup |
| 6 | [PacketCarTelemetryData](#packetcartelemetrydata) | 1352 | Pedals, engine, tyres, brakes and DRS |
| 7 | [PacketCarStatusData](#packetcarstatusdata) | 1239 | Fuel, ERS and tyre compounds |
| 8 | [PacketFinalClassificationData](#packetfinalclassificationdata) | 1042 | Race results and stints |
| 9 | [PacketLobbyInfoData](#packetlobbyinfodata) | 954 | Lobby players |
| 10 | [PacketCarDamageData](#packetcardamagedata) | 1041 | Wear, damage and faults |
| 11 | [PacketSessionHistoryData](#packetsessionhistorydata) | 1460 | Lap history and sector times |
| 12 | [PacketTyreSetsData](#packettyresetsdata) | 231 | Fitted and available tyre sets |
| 13 | [PacketMotionExData](#packetmotionexdata) | 273 | Suspension, slip and forces |
| 14 | [PacketTimeTrialData](#packettimetrialdata) | 101 | Time Trial, personal best and rival laps |
| 15 | [PacketLapPositionsData](#packetlappositionsdata) | 1131 | Car positions by lap |

Use the ID column to [inspect a single packet](TERMINAL.md#packets). For example, ID 6 carries speed, throttle and brake inputs. To inspect an entire recording, [export it as JSONL](TERMINAL.md#export).

For [sector comparisons](../KULLANIM.md#sectors), Pitwall reads track boundaries from [PacketSessionData](#packetsessiondata), live crossings from [LapData](#lapdata) and confirmed splits from [LapHistoryData](#laphistorydata). The [track ID table and worked example](12-sektorler.md) are in Turkish.

<a id="reference"></a>
## Real race reference

[race_reference.py](../race_reference.py) opens [F1_2025.sqlite](../reference/F1_2025.sqlite) read-only. The session packet supplies `m_trackId` and `m_trackLength`. Only the 24 standard 2025 race layouts match. The application reads `role = 'fastest'` and `clean = 1`. The database excludes first laps, pit laps, deleted or disqualified laps, non-green track conditions and inaccurate timing from its clean sample.

| Response field | Meaning |
|---|---|
| `trackId`, `length` | Active game track ID and length in metres |
| `lap.driver`, `lap.n`, `lap.tyre` | Race driver code, race lap number and compound when known |
| `lap.ms`, `lap.splits` | Recorded lap and individual sector times in milliseconds |
| `lap.points` | Each sample contains distance in game metres, elapsed ms, km/h, throttle % and a brake switch displayed as 0 or 100 |
| `reason` | Explanation when the reference is unavailable |

The [dashboard query](TERMINAL.md#queries) uses `GET /api/reference` separately from player laps. The `pitwall_points` view keeps usable samples, normalises distance to lap progress and scales elapsed time to the recorded finish time. The chart multiplies progress by game track length. Its sector markers come from the game. The two sets of recorded sector times remain independent of this alignment.

The source is [TracingInsights’ 2025 race data](https://github.com/TracingInsights/2025/tree/dfb3ea3) based on FastF1. The bundled database contains the source notes and Apache 2.0 licence in `metadata`. The Monza demo adapts this trace to simulate a player losing 600 ms in the second sector. [Read the analysis guide](../KULLANIM.md#fastest).

<a id="library"></a>
## Session library

[session_library.py](../session_library.py) indexes closed PWL files in `recordings/library.sqlite3`. The [bundled race reference](#reference) stays read-only. [Session types in EA’s UDP specification](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/4/Data%20Output%20from%20F1%2025%20v3.pdf#page=27) describe the game’s `m_sessionType` codes.

| Index fields | Source and meaning |
|---|---|
| `recordings.file`, `size`, `modified`, `present` | Filename, byte count, last modification time in nanoseconds since the Unix epoch and availability at the latest scan. The API returns milliseconds for the browser. |
| `recordings.sample`, `demo`, `rejected`, `error` | Included example flag, synthetic source flag in the PWL header, rejected packet count and file-level failure message |
| `sessions.recording`, `uid` | File key and [PacketHeader](#packetheader) field `m_sessionUID`. Decimal text preserves the entire unsigned 64-bit identifier. |
| `sessions.track`, `length`, `kind`, `s2`, `s3` | [Session packet](#packetsessiondata) track ID, metres, session type and distances to the starts of S2 and S3. The API exposes a type label and a `boundaries` pair when available. |
| `sessions.title`, `notes`, `favourite` | Optional user label (80 characters), notes (1,000 characters) and preferred eligible lap number within this session |
| `laps.id`, `session`, `n` | Library lap ID, parent session key and in-game lap number |
| `laps.ms`, `split1`, `split2`, `split3`, `derived` | Lap and sector times in milliseconds. `derived` is true when S3 was inferred from the lap and first two splits. |
| `laps.tyre`, `issue`, `trace` | Compound label, exclusion reason (null for eligible laps) and compressed display samples for eligible laps |

`GET /api/library` returns session summaries and file problems. [Requesting a pair](TERMINAL.md#library) returns `first`, `second`, `length` and `boundaries`. Sample columns are metres, elapsed milliseconds, km/h, throttle % and brake %. The [library report](../KULLANIM.md#library) reads full player measurements from the original files.

## Event codes

Packet ID 3 reserves 12 bytes for event details. The event code determines how many bytes to read. For example, `SGSV` uses the first five.

| Event | Detail structure |
|---|---|
| SSTA | No extra fields |
| SEND | No extra fields |
| FTLP | [FastestLap](#fastestlap) |
| RTMT | [Retirement](#retirement) |
| DRSE | No extra fields |
| DRSD | [DRSDisabled](#drsdisabled) |
| TMPT | [TeamMateInPits](#teammateinpits) |
| CHQF | No extra fields |
| RCWN | [RaceWinner](#racewinner) |
| PENA | [Penalty](#penalty) |
| SPTP | [SpeedTrap](#speedtrap) |
| STLG | [StartLights](#startlights) |
| LGOT | No extra fields |
| DTSV | [DriveThroughPenaltyServed](#drivethroughpenaltyserved) |
| SGSV | [StopGoPenaltyServed](#stopgopenaltyserved) |
| FLBK | [Flashback](#flashback) |
| BUTN | [Buttons](#buttons) |
| RDFL | No extra fields |
| OVTK | [Overtake](#overtake) |
| SCAR | [SafetyCar](#safetycar) |
| COLL | [Collision](#collision) |

For units, bit flags, track IDs, driver IDs and rule codes, see the [EA v3 specification](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/4/Data%20Output%20from%20F1%2025%20v3.pdf). Field names follow [EA’s structure definitions](https://forums.ea.com/t5/s/tghpe58374/attachments/tghpe58374/f1-games-game-info-hub-en/61/5/F1%2025%20Telemetry%20Output%20Structures.txt). In JSON, `m_eventStringCode` is a string and `m_eventDetails` contains the decoded event object. `packetName` and `eventName` provide readable labels.

## PacketHeader

29 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 2 | `m_packetFormat` | `u16` |
| 2 | 1 | `m_gameYear` | `u8` |
| 3 | 1 | `m_gameMajorVersion` | `u8` |
| 4 | 1 | `m_gameMinorVersion` | `u8` |
| 5 | 1 | `m_packetVersion` | `u8` |
| 6 | 1 | `m_packetId` | `u8` |
| 7 | 8 | `m_sessionUID` | `u64` |
| 15 | 4 | `m_sessionTime` | `f32` |
| 19 | 4 | `m_frameIdentifier` | `u32` |
| 23 | 4 | `m_overallFrameIdentifier` | `u32` |
| 27 | 1 | `m_playerCarIndex` | `u8` |
| 28 | 1 | `m_secondaryPlayerCarIndex` | `u8` |

## CarMotionData

60 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 4 | `m_worldPositionX` | `f32` |
| 4 | 4 | `m_worldPositionY` | `f32` |
| 8 | 4 | `m_worldPositionZ` | `f32` |
| 12 | 4 | `m_worldVelocityX` | `f32` |
| 16 | 4 | `m_worldVelocityY` | `f32` |
| 20 | 4 | `m_worldVelocityZ` | `f32` |
| 24 | 2 | `m_worldForwardDirX` | `i16` |
| 26 | 2 | `m_worldForwardDirY` | `i16` |
| 28 | 2 | `m_worldForwardDirZ` | `i16` |
| 30 | 2 | `m_worldRightDirX` | `i16` |
| 32 | 2 | `m_worldRightDirY` | `i16` |
| 34 | 2 | `m_worldRightDirZ` | `i16` |
| 36 | 4 | `m_gForceLateral` | `f32` |
| 40 | 4 | `m_gForceLongitudinal` | `f32` |
| 44 | 4 | `m_gForceVertical` | `f32` |
| 48 | 4 | `m_yaw` | `f32` |
| 52 | 4 | `m_pitch` | `f32` |
| 56 | 4 | `m_roll` | `f32` |

## PacketMotionData

1349 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1320 | `m_carMotionData` | `CarMotionData[22]` |

## MarshalZone

5 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 4 | `m_zoneStart` | `f32` |
| 4 | 1 | `m_zoneFlag` | `i8` |

## WeatherForecastSample

8 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_sessionType` | `u8` |
| 1 | 1 | `m_timeOffset` | `u8` |
| 2 | 1 | `m_weather` | `u8` |
| 3 | 1 | `m_trackTemperature` | `i8` |
| 4 | 1 | `m_trackTemperatureChange` | `i8` |
| 5 | 1 | `m_airTemperature` | `i8` |
| 6 | 1 | `m_airTemperatureChange` | `i8` |
| 7 | 1 | `m_rainPercentage` | `u8` |

## PacketSessionData

753 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1 | `m_weather` | `u8` |
| 30 | 1 | `m_trackTemperature` | `i8` |
| 31 | 1 | `m_airTemperature` | `i8` |
| 32 | 1 | `m_totalLaps` | `u8` |
| 33 | 2 | `m_trackLength` | `u16` |
| 35 | 1 | `m_sessionType` | `u8` |
| 36 | 1 | `m_trackId` | `i8` |
| 37 | 1 | `m_formula` | `u8` |
| 38 | 2 | `m_sessionTimeLeft` | `u16` |
| 40 | 2 | `m_sessionDuration` | `u16` |
| 42 | 1 | `m_pitSpeedLimit` | `u8` |
| 43 | 1 | `m_gamePaused` | `u8` |
| 44 | 1 | `m_isSpectating` | `u8` |
| 45 | 1 | `m_spectatorCarIndex` | `u8` |
| 46 | 1 | `m_sliProNativeSupport` | `u8` |
| 47 | 1 | `m_numMarshalZones` | `u8` |
| 48 | 105 | `m_marshalZones` | `MarshalZone[21]` |
| 153 | 1 | `m_safetyCarStatus` | `u8` |
| 154 | 1 | `m_networkGame` | `u8` |
| 155 | 1 | `m_numWeatherForecastSamples` | `u8` |
| 156 | 512 | `m_weatherForecastSamples` | `WeatherForecastSample[64]` |
| 668 | 1 | `m_forecastAccuracy` | `u8` |
| 669 | 1 | `m_aiDifficulty` | `u8` |
| 670 | 4 | `m_seasonLinkIdentifier` | `u32` |
| 674 | 4 | `m_weekendLinkIdentifier` | `u32` |
| 678 | 4 | `m_sessionLinkIdentifier` | `u32` |
| 682 | 1 | `m_pitStopWindowIdealLap` | `u8` |
| 683 | 1 | `m_pitStopWindowLatestLap` | `u8` |
| 684 | 1 | `m_pitStopRejoinPosition` | `u8` |
| 685 | 1 | `m_steeringAssist` | `u8` |
| 686 | 1 | `m_brakingAssist` | `u8` |
| 687 | 1 | `m_gearboxAssist` | `u8` |
| 688 | 1 | `m_pitAssist` | `u8` |
| 689 | 1 | `m_pitReleaseAssist` | `u8` |
| 690 | 1 | `m_ERSAssist` | `u8` |
| 691 | 1 | `m_DRSAssist` | `u8` |
| 692 | 1 | `m_dynamicRacingLine` | `u8` |
| 693 | 1 | `m_dynamicRacingLineType` | `u8` |
| 694 | 1 | `m_gameMode` | `u8` |
| 695 | 1 | `m_ruleSet` | `u8` |
| 696 | 4 | `m_timeOfDay` | `u32` |
| 700 | 1 | `m_sessionLength` | `u8` |
| 701 | 1 | `m_speedUnitsLeadPlayer` | `u8` |
| 702 | 1 | `m_temperatureUnitsLeadPlayer` | `u8` |
| 703 | 1 | `m_speedUnitsSecondaryPlayer` | `u8` |
| 704 | 1 | `m_temperatureUnitsSecondaryPlayer` | `u8` |
| 705 | 1 | `m_numSafetyCarPeriods` | `u8` |
| 706 | 1 | `m_numVirtualSafetyCarPeriods` | `u8` |
| 707 | 1 | `m_numRedFlagPeriods` | `u8` |
| 708 | 1 | `m_equalCarPerformance` | `u8` |
| 709 | 1 | `m_recoveryMode` | `u8` |
| 710 | 1 | `m_flashbackLimit` | `u8` |
| 711 | 1 | `m_surfaceType` | `u8` |
| 712 | 1 | `m_lowFuelMode` | `u8` |
| 713 | 1 | `m_raceStarts` | `u8` |
| 714 | 1 | `m_tyreTemperature` | `u8` |
| 715 | 1 | `m_pitLaneTyreSim` | `u8` |
| 716 | 1 | `m_carDamage` | `u8` |
| 717 | 1 | `m_carDamageRate` | `u8` |
| 718 | 1 | `m_collisions` | `u8` |
| 719 | 1 | `m_collisionsOffForFirstLapOnly` | `u8` |
| 720 | 1 | `m_mpUnsafePitRelease` | `u8` |
| 721 | 1 | `m_mpOffForGriefing` | `u8` |
| 722 | 1 | `m_cornerCuttingStringency` | `u8` |
| 723 | 1 | `m_parcFermeRules` | `u8` |
| 724 | 1 | `m_pitStopExperience` | `u8` |
| 725 | 1 | `m_safetyCar` | `u8` |
| 726 | 1 | `m_safetyCarExperience` | `u8` |
| 727 | 1 | `m_formationLap` | `u8` |
| 728 | 1 | `m_formationLapExperience` | `u8` |
| 729 | 1 | `m_redFlags` | `u8` |
| 730 | 1 | `m_affectsLicenceLevelSolo` | `u8` |
| 731 | 1 | `m_affectsLicenceLevelMP` | `u8` |
| 732 | 1 | `m_numSessionsInWeekend` | `u8` |
| 733 | 12 | `m_weekendStructure` | `u8[12]` |
| 745 | 4 | `m_sector2LapDistanceStart` | `f32` |
| 749 | 4 | `m_sector3LapDistanceStart` | `f32` |

## LapData

57 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 4 | `m_lastLapTimeInMS` | `u32` |
| 4 | 4 | `m_currentLapTimeInMS` | `u32` |
| 8 | 2 | `m_sector1TimeMSPart` | `u16` |
| 10 | 1 | `m_sector1TimeMinutesPart` | `u8` |
| 11 | 2 | `m_sector2TimeMSPart` | `u16` |
| 13 | 1 | `m_sector2TimeMinutesPart` | `u8` |
| 14 | 2 | `m_deltaToCarInFrontMSPart` | `u16` |
| 16 | 1 | `m_deltaToCarInFrontMinutesPart` | `u8` |
| 17 | 2 | `m_deltaToRaceLeaderMSPart` | `u16` |
| 19 | 1 | `m_deltaToRaceLeaderMinutesPart` | `u8` |
| 20 | 4 | `m_lapDistance` | `f32` |
| 24 | 4 | `m_totalDistance` | `f32` |
| 28 | 4 | `m_safetyCarDelta` | `f32` |
| 32 | 1 | `m_carPosition` | `u8` |
| 33 | 1 | `m_currentLapNum` | `u8` |
| 34 | 1 | `m_pitStatus` | `u8` |
| 35 | 1 | `m_numPitStops` | `u8` |
| 36 | 1 | `m_sector` | `u8` |
| 37 | 1 | `m_currentLapInvalid` | `u8` |
| 38 | 1 | `m_penalties` | `u8` |
| 39 | 1 | `m_totalWarnings` | `u8` |
| 40 | 1 | `m_cornerCuttingWarnings` | `u8` |
| 41 | 1 | `m_numUnservedDriveThroughPens` | `u8` |
| 42 | 1 | `m_numUnservedStopGoPens` | `u8` |
| 43 | 1 | `m_gridPosition` | `u8` |
| 44 | 1 | `m_driverStatus` | `u8` |
| 45 | 1 | `m_resultStatus` | `u8` |
| 46 | 1 | `m_pitLaneTimerActive` | `u8` |
| 47 | 2 | `m_pitLaneTimeInLaneInMS` | `u16` |
| 49 | 2 | `m_pitStopTimerInMS` | `u16` |
| 51 | 1 | `m_pitStopShouldServePen` | `u8` |
| 52 | 4 | `m_speedTrapFastestSpeed` | `f32` |
| 56 | 1 | `m_speedTrapFastestLap` | `u8` |

## PacketLapData

1285 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1254 | `m_lapData` | `LapData[22]` |
| 1283 | 1 | `m_timeTrialPBCarIdx` | `u8` |
| 1284 | 1 | `m_timeTrialRivalCarIdx` | `u8` |

## PacketEventData

45 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 4 | `m_eventStringCode` | `char[4]` |
| 33 | 12 | `m_eventDetails` | `u8[12]` |

## LiveryColour

3 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `red` | `u8` |
| 1 | 1 | `green` | `u8` |
| 2 | 1 | `blue` | `u8` |

## ParticipantData

57 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_aiControlled` | `u8` |
| 1 | 1 | `m_driverId` | `u8` |
| 2 | 1 | `m_networkId` | `u8` |
| 3 | 1 | `m_teamId` | `u8` |
| 4 | 1 | `m_myTeam` | `u8` |
| 5 | 1 | `m_raceNumber` | `u8` |
| 6 | 1 | `m_nationality` | `u8` |
| 7 | 32 | `m_name` | `char[32]` |
| 39 | 1 | `m_yourTelemetry` | `u8` |
| 40 | 1 | `m_showOnlineNames` | `u8` |
| 41 | 2 | `m_techLevel` | `u16` |
| 43 | 1 | `m_platform` | `u8` |
| 44 | 1 | `m_numColours` | `u8` |
| 45 | 12 | `m_liveryColours` | `LiveryColour[4]` |

## PacketParticipantsData

1284 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1 | `m_numActiveCars` | `u8` |
| 30 | 1254 | `m_participants` | `ParticipantData[22]` |

## CarSetupData

50 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_frontWing` | `u8` |
| 1 | 1 | `m_rearWing` | `u8` |
| 2 | 1 | `m_onThrottle` | `u8` |
| 3 | 1 | `m_offThrottle` | `u8` |
| 4 | 4 | `m_frontCamber` | `f32` |
| 8 | 4 | `m_rearCamber` | `f32` |
| 12 | 4 | `m_frontToe` | `f32` |
| 16 | 4 | `m_rearToe` | `f32` |
| 20 | 1 | `m_frontSuspension` | `u8` |
| 21 | 1 | `m_rearSuspension` | `u8` |
| 22 | 1 | `m_frontAntiRollBar` | `u8` |
| 23 | 1 | `m_rearAntiRollBar` | `u8` |
| 24 | 1 | `m_frontSuspensionHeight` | `u8` |
| 25 | 1 | `m_rearSuspensionHeight` | `u8` |
| 26 | 1 | `m_brakePressure` | `u8` |
| 27 | 1 | `m_brakeBias` | `u8` |
| 28 | 1 | `m_engineBraking` | `u8` |
| 29 | 4 | `m_rearLeftTyrePressure` | `f32` |
| 33 | 4 | `m_rearRightTyrePressure` | `f32` |
| 37 | 4 | `m_frontLeftTyrePressure` | `f32` |
| 41 | 4 | `m_frontRightTyrePressure` | `f32` |
| 45 | 1 | `m_ballast` | `u8` |
| 46 | 4 | `m_fuelLoad` | `f32` |

## PacketCarSetupData

1133 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1100 | `m_carSetupData` | `CarSetupData[22]` |
| 1129 | 4 | `m_nextFrontWingValue` | `f32` |

## CarTelemetryData

60 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 2 | `m_speed` | `u16` |
| 2 | 4 | `m_throttle` | `f32` |
| 6 | 4 | `m_steer` | `f32` |
| 10 | 4 | `m_brake` | `f32` |
| 14 | 1 | `m_clutch` | `u8` |
| 15 | 1 | `m_gear` | `i8` |
| 16 | 2 | `m_engineRPM` | `u16` |
| 18 | 1 | `m_drs` | `u8` |
| 19 | 1 | `m_revLightsPercent` | `u8` |
| 20 | 2 | `m_revLightsBitValue` | `u16` |
| 22 | 8 | `m_brakesTemperature` | `u16[4]` |
| 30 | 4 | `m_tyresSurfaceTemperature` | `u8[4]` |
| 34 | 4 | `m_tyresInnerTemperature` | `u8[4]` |
| 38 | 2 | `m_engineTemperature` | `u16` |
| 40 | 16 | `m_tyresPressure` | `f32[4]` |
| 56 | 4 | `m_surfaceType` | `u8[4]` |

## PacketCarTelemetryData

1352 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1320 | `m_carTelemetryData` | `CarTelemetryData[22]` |
| 1349 | 1 | `m_mfdPanelIndex` | `u8` |
| 1350 | 1 | `m_mfdPanelIndexSecondaryPlayer` | `u8` |
| 1351 | 1 | `m_suggestedGear` | `i8` |

## CarStatusData

55 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_tractionControl` | `u8` |
| 1 | 1 | `m_antiLockBrakes` | `u8` |
| 2 | 1 | `m_fuelMix` | `u8` |
| 3 | 1 | `m_frontBrakeBias` | `u8` |
| 4 | 1 | `m_pitLimiterStatus` | `u8` |
| 5 | 4 | `m_fuelInTank` | `f32` |
| 9 | 4 | `m_fuelCapacity` | `f32` |
| 13 | 4 | `m_fuelRemainingLaps` | `f32` |
| 17 | 2 | `m_maxRPM` | `u16` |
| 19 | 2 | `m_idleRPM` | `u16` |
| 21 | 1 | `m_maxGears` | `u8` |
| 22 | 1 | `m_drsAllowed` | `u8` |
| 23 | 2 | `m_drsActivationDistance` | `u16` |
| 25 | 1 | `m_actualTyreCompound` | `u8` |
| 26 | 1 | `m_visualTyreCompound` | `u8` |
| 27 | 1 | `m_tyresAgeLaps` | `u8` |
| 28 | 1 | `m_vehicleFIAFlags` | `i8` |
| 29 | 4 | `m_enginePowerICE` | `f32` |
| 33 | 4 | `m_enginePowerMGUK` | `f32` |
| 37 | 4 | `m_ersStoreEnergy` | `f32` |
| 41 | 1 | `m_ersDeployMode` | `u8` |
| 42 | 4 | `m_ersHarvestedThisLapMGUK` | `f32` |
| 46 | 4 | `m_ersHarvestedThisLapMGUH` | `f32` |
| 50 | 4 | `m_ersDeployedThisLap` | `f32` |
| 54 | 1 | `m_networkPaused` | `u8` |

## PacketCarStatusData

1239 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1210 | `m_carStatusData` | `CarStatusData[22]` |

## FinalClassificationData

46 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_position` | `u8` |
| 1 | 1 | `m_numLaps` | `u8` |
| 2 | 1 | `m_gridPosition` | `u8` |
| 3 | 1 | `m_points` | `u8` |
| 4 | 1 | `m_numPitStops` | `u8` |
| 5 | 1 | `m_resultStatus` | `u8` |
| 6 | 1 | `m_resultReason` | `u8` |
| 7 | 4 | `m_bestLapTimeInMS` | `u32` |
| 11 | 8 | `m_totalRaceTime` | `f64` |
| 19 | 1 | `m_penaltiesTime` | `u8` |
| 20 | 1 | `m_numPenalties` | `u8` |
| 21 | 1 | `m_numTyreStints` | `u8` |
| 22 | 8 | `m_tyreStintsActual` | `u8[8]` |
| 30 | 8 | `m_tyreStintsVisual` | `u8[8]` |
| 38 | 8 | `m_tyreStintsEndLaps` | `u8[8]` |

## PacketFinalClassificationData

1042 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1 | `m_numCars` | `u8` |
| 30 | 1012 | `m_classificationData` | `FinalClassificationData[22]` |

## LobbyInfoData

42 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_aiControlled` | `u8` |
| 1 | 1 | `m_teamId` | `u8` |
| 2 | 1 | `m_nationality` | `u8` |
| 3 | 1 | `m_platform` | `u8` |
| 4 | 32 | `m_name` | `char[32]` |
| 36 | 1 | `m_carNumber` | `u8` |
| 37 | 1 | `m_yourTelemetry` | `u8` |
| 38 | 1 | `m_showOnlineNames` | `u8` |
| 39 | 2 | `m_techLevel` | `u16` |
| 41 | 1 | `m_readyStatus` | `u8` |

## PacketLobbyInfoData

954 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1 | `m_numPlayers` | `u8` |
| 30 | 924 | `m_lobbyPlayers` | `LobbyInfoData[22]` |

## CarDamageData

46 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 16 | `m_tyresWear` | `f32[4]` |
| 16 | 4 | `m_tyresDamage` | `u8[4]` |
| 20 | 4 | `m_brakesDamage` | `u8[4]` |
| 24 | 4 | `m_tyreBlisters` | `u8[4]` |
| 28 | 1 | `m_frontLeftWingDamage` | `u8` |
| 29 | 1 | `m_frontRightWingDamage` | `u8` |
| 30 | 1 | `m_rearWingDamage` | `u8` |
| 31 | 1 | `m_floorDamage` | `u8` |
| 32 | 1 | `m_diffuserDamage` | `u8` |
| 33 | 1 | `m_sidepodDamage` | `u8` |
| 34 | 1 | `m_drsFault` | `u8` |
| 35 | 1 | `m_ersFault` | `u8` |
| 36 | 1 | `m_gearBoxDamage` | `u8` |
| 37 | 1 | `m_engineDamage` | `u8` |
| 38 | 1 | `m_engineMGUHWear` | `u8` |
| 39 | 1 | `m_engineESWear` | `u8` |
| 40 | 1 | `m_engineCEWear` | `u8` |
| 41 | 1 | `m_engineICEWear` | `u8` |
| 42 | 1 | `m_engineMGUKWear` | `u8` |
| 43 | 1 | `m_engineTCWear` | `u8` |
| 44 | 1 | `m_engineBlown` | `u8` |
| 45 | 1 | `m_engineSeized` | `u8` |

## PacketCarDamageData

1041 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1012 | `m_carDamageData` | `CarDamageData[22]` |

## LapHistoryData

14 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 4 | `m_lapTimeInMS` | `u32` |
| 4 | 2 | `m_sector1TimeMSPart` | `u16` |
| 6 | 1 | `m_sector1TimeMinutesPart` | `u8` |
| 7 | 2 | `m_sector2TimeMSPart` | `u16` |
| 9 | 1 | `m_sector2TimeMinutesPart` | `u8` |
| 10 | 2 | `m_sector3TimeMSPart` | `u16` |
| 12 | 1 | `m_sector3TimeMinutesPart` | `u8` |
| 13 | 1 | `m_lapValidBitFlags` | `u8` |

## TyreStintHistoryData

3 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_endLap` | `u8` |
| 1 | 1 | `m_tyreActualCompound` | `u8` |
| 2 | 1 | `m_tyreVisualCompound` | `u8` |

## PacketSessionHistoryData

1460 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1 | `m_carIdx` | `u8` |
| 30 | 1 | `m_numLaps` | `u8` |
| 31 | 1 | `m_numTyreStints` | `u8` |
| 32 | 1 | `m_bestLapTimeLapNum` | `u8` |
| 33 | 1 | `m_bestSector1LapNum` | `u8` |
| 34 | 1 | `m_bestSector2LapNum` | `u8` |
| 35 | 1 | `m_bestSector3LapNum` | `u8` |
| 36 | 1400 | `m_lapHistoryData` | `LapHistoryData[100]` |
| 1436 | 24 | `m_tyreStintsHistoryData` | `TyreStintHistoryData[8]` |

## TyreSetData

10 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_actualTyreCompound` | `u8` |
| 1 | 1 | `m_visualTyreCompound` | `u8` |
| 2 | 1 | `m_wear` | `u8` |
| 3 | 1 | `m_available` | `u8` |
| 4 | 1 | `m_recommendedSession` | `u8` |
| 5 | 1 | `m_lifeSpan` | `u8` |
| 6 | 1 | `m_usableLife` | `u8` |
| 7 | 2 | `m_lapDeltaTime` | `i16` |
| 9 | 1 | `m_fitted` | `u8` |

## PacketTyreSetsData

231 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1 | `m_carIdx` | `u8` |
| 30 | 200 | `m_tyreSetData` | `TyreSetData[20]` |
| 230 | 1 | `m_fittedIdx` | `u8` |

## PacketMotionExData

273 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 16 | `m_suspensionPosition` | `f32[4]` |
| 45 | 16 | `m_suspensionVelocity` | `f32[4]` |
| 61 | 16 | `m_suspensionAcceleration` | `f32[4]` |
| 77 | 16 | `m_wheelSpeed` | `f32[4]` |
| 93 | 16 | `m_wheelSlipRatio` | `f32[4]` |
| 109 | 16 | `m_wheelSlipAngle` | `f32[4]` |
| 125 | 16 | `m_wheelLatForce` | `f32[4]` |
| 141 | 16 | `m_wheelLongForce` | `f32[4]` |
| 157 | 4 | `m_heightOfCOGAboveGround` | `f32` |
| 161 | 4 | `m_localVelocityX` | `f32` |
| 165 | 4 | `m_localVelocityY` | `f32` |
| 169 | 4 | `m_localVelocityZ` | `f32` |
| 173 | 4 | `m_angularVelocityX` | `f32` |
| 177 | 4 | `m_angularVelocityY` | `f32` |
| 181 | 4 | `m_angularVelocityZ` | `f32` |
| 185 | 4 | `m_angularAccelerationX` | `f32` |
| 189 | 4 | `m_angularAccelerationY` | `f32` |
| 193 | 4 | `m_angularAccelerationZ` | `f32` |
| 197 | 4 | `m_frontWheelsAngle` | `f32` |
| 201 | 16 | `m_wheelVertForce` | `f32[4]` |
| 217 | 4 | `m_frontAeroHeight` | `f32` |
| 221 | 4 | `m_rearAeroHeight` | `f32` |
| 225 | 4 | `m_frontRollAngle` | `f32` |
| 229 | 4 | `m_rearRollAngle` | `f32` |
| 233 | 4 | `m_chassisYaw` | `f32` |
| 237 | 4 | `m_chassisPitch` | `f32` |
| 241 | 16 | `m_wheelCamber` | `f32[4]` |
| 257 | 16 | `m_wheelCamberGain` | `f32[4]` |

## TimeTrialDataSet

24 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `m_carIdx` | `u8` |
| 1 | 1 | `m_teamId` | `u8` |
| 2 | 4 | `m_lapTimeInMS` | `u32` |
| 6 | 4 | `m_sector1TimeInMS` | `u32` |
| 10 | 4 | `m_sector2TimeInMS` | `u32` |
| 14 | 4 | `m_sector3TimeInMS` | `u32` |
| 18 | 1 | `m_tractionControl` | `u8` |
| 19 | 1 | `m_gearboxAssist` | `u8` |
| 20 | 1 | `m_antiLockBrakes` | `u8` |
| 21 | 1 | `m_equalCarPerformance` | `u8` |
| 22 | 1 | `m_customSetup` | `u8` |
| 23 | 1 | `m_valid` | `u8` |

## PacketTimeTrialData

101 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 24 | `m_playerSessionBestDataSet` | `TimeTrialDataSet` |
| 53 | 24 | `m_personalBestDataSet` | `TimeTrialDataSet` |
| 77 | 24 | `m_rivalDataSet` | `TimeTrialDataSet` |

## PacketLapPositionsData

1131 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 29 | `m_header` | `PacketHeader` |
| 29 | 1 | `m_numLaps` | `u8` |
| 30 | 1 | `m_lapStart` | `u8` |
| 31 | 1100 | `m_positionForVehicleIdx` | `u8[50][22]` |

## FastestLap

5 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicleIdx` | `u8` |
| 1 | 4 | `lapTime` | `f32` |

## Retirement

2 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicleIdx` | `u8` |
| 1 | 1 | `reason` | `u8` |

## DRSDisabled

1 byte

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `reason` | `u8` |

## TeamMateInPits

1 byte

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicleIdx` | `u8` |

## RaceWinner

1 byte

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicleIdx` | `u8` |

## Penalty

7 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `penaltyType` | `u8` |
| 1 | 1 | `infringementType` | `u8` |
| 2 | 1 | `vehicleIdx` | `u8` |
| 3 | 1 | `otherVehicleIdx` | `u8` |
| 4 | 1 | `time` | `u8` |
| 5 | 1 | `lapNum` | `u8` |
| 6 | 1 | `placesGained` | `u8` |

## SpeedTrap

12 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicleIdx` | `u8` |
| 1 | 4 | `speed` | `f32` |
| 5 | 1 | `isOverallFastestInSession` | `u8` |
| 6 | 1 | `isDriverFastestInSession` | `u8` |
| 7 | 1 | `fastestVehicleIdxInSession` | `u8` |
| 8 | 4 | `fastestSpeedInSession` | `f32` |

## StartLights

1 byte

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `numLights` | `u8` |

## DriveThroughPenaltyServed

1 byte

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicleIdx` | `u8` |

## StopGoPenaltyServed

5 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicleIdx` | `u8` |
| 1 | 4 | `stopTime` | `f32` |

## Flashback

8 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 4 | `flashbackFrameIdentifier` | `u32` |
| 4 | 4 | `flashbackSessionTime` | `f32` |

## Buttons

4 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 4 | `buttonStatus` | `u32` |

## Overtake

2 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `overtakingVehicleIdx` | `u8` |
| 1 | 1 | `beingOvertakenVehicleIdx` | `u8` |

## SafetyCar

2 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `safetyCarType` | `u8` |
| 1 | 1 | `eventType` | `u8` |

## Collision

2 bytes

| Offset | Bytes | Field | Type |
|---:|---:|---|---|
| 0 | 1 | `vehicle1Idx` | `u8` |
| 1 | 1 | `vehicle2Idx` | `u8` |
