"""F1 25 • UDP 2025, v1. Alan adları EA'nın teknik tablosuyla eşleşir.

Kaynak: https://forums.ea.com/blog/f1-games-game-info-hub-en/ea-sports%E2%84%A2-f1%C2%AE25-2026-season-pack-udp-specification/12187347
Dizi kapasitesi sabittir. Geçerli eleman sayısı ayrıca pakette gelir.
"""

import ctypes as ct

u8, i8 = ct.c_uint8, ct.c_int8
u16, i16 = ct.c_uint16, ct.c_int16
u32, u64 = ct.c_uint32, ct.c_uint64
f32, f64, char = ct.c_float, ct.c_double, ct.c_char


class Record(ct.LittleEndianStructure):
    _pack_ = 1


class PacketHeader(Record):
    _fields_ = [
        ("m_packetFormat", u16),
        ("m_gameYear", u8),
        ("m_gameMajorVersion", u8),
        ("m_gameMinorVersion", u8),
        ("m_packetVersion", u8),
        ("m_packetId", u8),
        ("m_sessionUID", u64),
        ("m_sessionTime", f32),
        ("m_frameIdentifier", u32),
        ("m_overallFrameIdentifier", u32),
        ("m_playerCarIndex", u8),
        ("m_secondaryPlayerCarIndex", u8),
    ]


class CarMotionData(Record):
    _fields_ = [
        ("m_worldPositionX", f32),
        ("m_worldPositionY", f32),
        ("m_worldPositionZ", f32),
        ("m_worldVelocityX", f32),
        ("m_worldVelocityY", f32),
        ("m_worldVelocityZ", f32),
        ("m_worldForwardDirX", i16),
        ("m_worldForwardDirY", i16),
        ("m_worldForwardDirZ", i16),
        ("m_worldRightDirX", i16),
        ("m_worldRightDirY", i16),
        ("m_worldRightDirZ", i16),
        ("m_gForceLateral", f32),
        ("m_gForceLongitudinal", f32),
        ("m_gForceVertical", f32),
        ("m_yaw", f32),
        ("m_pitch", f32),
        ("m_roll", f32),
    ]


class PacketMotionData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_carMotionData", CarMotionData * 22),
    ]


class MarshalZone(Record):
    _fields_ = [
        ("m_zoneStart", f32),
        ("m_zoneFlag", i8),
    ]


class WeatherForecastSample(Record):
    _fields_ = [
        ("m_sessionType", u8),
        ("m_timeOffset", u8),
        ("m_weather", u8),
        ("m_trackTemperature", i8),
        ("m_trackTemperatureChange", i8),
        ("m_airTemperature", i8),
        ("m_airTemperatureChange", i8),
        ("m_rainPercentage", u8),
    ]


class PacketSessionData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_weather", u8),
        ("m_trackTemperature", i8),
        ("m_airTemperature", i8),
        ("m_totalLaps", u8),
        ("m_trackLength", u16),
        ("m_sessionType", u8),
        ("m_trackId", i8),
        ("m_formula", u8),
        ("m_sessionTimeLeft", u16),
        ("m_sessionDuration", u16),
        ("m_pitSpeedLimit", u8),
        ("m_gamePaused", u8),
        ("m_isSpectating", u8),
        ("m_spectatorCarIndex", u8),
        ("m_sliProNativeSupport", u8),
        ("m_numMarshalZones", u8),
        ("m_marshalZones", MarshalZone * 21),
        ("m_safetyCarStatus", u8),
        ("m_networkGame", u8),
        ("m_numWeatherForecastSamples", u8),
        ("m_weatherForecastSamples", WeatherForecastSample * 64),
        ("m_forecastAccuracy", u8),
        ("m_aiDifficulty", u8),
        ("m_seasonLinkIdentifier", u32),
        ("m_weekendLinkIdentifier", u32),
        ("m_sessionLinkIdentifier", u32),
        ("m_pitStopWindowIdealLap", u8),
        ("m_pitStopWindowLatestLap", u8),
        ("m_pitStopRejoinPosition", u8),
        ("m_steeringAssist", u8),
        ("m_brakingAssist", u8),
        ("m_gearboxAssist", u8),
        ("m_pitAssist", u8),
        ("m_pitReleaseAssist", u8),
        ("m_ERSAssist", u8),
        ("m_DRSAssist", u8),
        ("m_dynamicRacingLine", u8),
        ("m_dynamicRacingLineType", u8),
        ("m_gameMode", u8),
        ("m_ruleSet", u8),
        ("m_timeOfDay", u32),
        ("m_sessionLength", u8),
        ("m_speedUnitsLeadPlayer", u8),
        ("m_temperatureUnitsLeadPlayer", u8),
        ("m_speedUnitsSecondaryPlayer", u8),
        ("m_temperatureUnitsSecondaryPlayer", u8),
        ("m_numSafetyCarPeriods", u8),
        ("m_numVirtualSafetyCarPeriods", u8),
        ("m_numRedFlagPeriods", u8),
        ("m_equalCarPerformance", u8),
        ("m_recoveryMode", u8),
        ("m_flashbackLimit", u8),
        ("m_surfaceType", u8),
        ("m_lowFuelMode", u8),
        ("m_raceStarts", u8),
        ("m_tyreTemperature", u8),
        ("m_pitLaneTyreSim", u8),
        ("m_carDamage", u8),
        ("m_carDamageRate", u8),
        ("m_collisions", u8),
        ("m_collisionsOffForFirstLapOnly", u8),
        ("m_mpUnsafePitRelease", u8),
        ("m_mpOffForGriefing", u8),
        ("m_cornerCuttingStringency", u8),
        ("m_parcFermeRules", u8),
        ("m_pitStopExperience", u8),
        ("m_safetyCar", u8),
        ("m_safetyCarExperience", u8),
        ("m_formationLap", u8),
        ("m_formationLapExperience", u8),
        ("m_redFlags", u8),
        ("m_affectsLicenceLevelSolo", u8),
        ("m_affectsLicenceLevelMP", u8),
        ("m_numSessionsInWeekend", u8),
        ("m_weekendStructure", u8 * 12),
        ("m_sector2LapDistanceStart", f32),
        ("m_sector3LapDistanceStart", f32),
    ]


class LapData(Record):
    _fields_ = [
        ("m_lastLapTimeInMS", u32),
        ("m_currentLapTimeInMS", u32),
        ("m_sector1TimeMSPart", u16),
        ("m_sector1TimeMinutesPart", u8),
        ("m_sector2TimeMSPart", u16),
        ("m_sector2TimeMinutesPart", u8),
        ("m_deltaToCarInFrontMSPart", u16),
        ("m_deltaToCarInFrontMinutesPart", u8),
        ("m_deltaToRaceLeaderMSPart", u16),
        ("m_deltaToRaceLeaderMinutesPart", u8),
        ("m_lapDistance", f32),
        ("m_totalDistance", f32),
        ("m_safetyCarDelta", f32),
        ("m_carPosition", u8),
        ("m_currentLapNum", u8),
        ("m_pitStatus", u8),
        ("m_numPitStops", u8),
        ("m_sector", u8),
        ("m_currentLapInvalid", u8),
        ("m_penalties", u8),
        ("m_totalWarnings", u8),
        ("m_cornerCuttingWarnings", u8),
        ("m_numUnservedDriveThroughPens", u8),
        ("m_numUnservedStopGoPens", u8),
        ("m_gridPosition", u8),
        ("m_driverStatus", u8),
        ("m_resultStatus", u8),
        ("m_pitLaneTimerActive", u8),
        ("m_pitLaneTimeInLaneInMS", u16),
        ("m_pitStopTimerInMS", u16),
        ("m_pitStopShouldServePen", u8),
        ("m_speedTrapFastestSpeed", f32),
        ("m_speedTrapFastestLap", u8),
    ]


class PacketLapData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_lapData", LapData * 22),
        ("m_timeTrialPBCarIdx", u8),
        ("m_timeTrialRivalCarIdx", u8),
    ]


class PacketEventData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_eventStringCode", char * 4),
        ("m_eventDetails", u8 * 12),
    ]


class LiveryColour(Record):
    _fields_ = [
        ("red", u8),
        ("green", u8),
        ("blue", u8),
    ]


class ParticipantData(Record):
    _fields_ = [
        ("m_aiControlled", u8),
        ("m_driverId", u8),
        ("m_networkId", u8),
        ("m_teamId", u8),
        ("m_myTeam", u8),
        ("m_raceNumber", u8),
        ("m_nationality", u8),
        ("m_name", char * 32),
        ("m_yourTelemetry", u8),
        ("m_showOnlineNames", u8),
        ("m_techLevel", u16),
        ("m_platform", u8),
        ("m_numColours", u8),
        ("m_liveryColours", LiveryColour * 4),
    ]


class PacketParticipantsData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_numActiveCars", u8),
        ("m_participants", ParticipantData * 22),
    ]


class CarSetupData(Record):
    _fields_ = [
        ("m_frontWing", u8),
        ("m_rearWing", u8),
        ("m_onThrottle", u8),
        ("m_offThrottle", u8),
        ("m_frontCamber", f32),
        ("m_rearCamber", f32),
        ("m_frontToe", f32),
        ("m_rearToe", f32),
        ("m_frontSuspension", u8),
        ("m_rearSuspension", u8),
        ("m_frontAntiRollBar", u8),
        ("m_rearAntiRollBar", u8),
        ("m_frontSuspensionHeight", u8),
        ("m_rearSuspensionHeight", u8),
        ("m_brakePressure", u8),
        ("m_brakeBias", u8),
        ("m_engineBraking", u8),
        ("m_rearLeftTyrePressure", f32),
        ("m_rearRightTyrePressure", f32),
        ("m_frontLeftTyrePressure", f32),
        ("m_frontRightTyrePressure", f32),
        ("m_ballast", u8),
        ("m_fuelLoad", f32),
    ]


class PacketCarSetupData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_carSetupData", CarSetupData * 22),
        ("m_nextFrontWingValue", f32),
    ]


class CarTelemetryData(Record):
    _fields_ = [
        ("m_speed", u16),
        ("m_throttle", f32),
        ("m_steer", f32),
        ("m_brake", f32),
        ("m_clutch", u8),
        ("m_gear", i8),
        ("m_engineRPM", u16),
        ("m_drs", u8),
        ("m_revLightsPercent", u8),
        ("m_revLightsBitValue", u16),
        ("m_brakesTemperature", u16 * 4),
        ("m_tyresSurfaceTemperature", u8 * 4),
        ("m_tyresInnerTemperature", u8 * 4),
        ("m_engineTemperature", u16),
        ("m_tyresPressure", f32 * 4),
        ("m_surfaceType", u8 * 4),
    ]


class PacketCarTelemetryData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_carTelemetryData", CarTelemetryData * 22),
        ("m_mfdPanelIndex", u8),
        ("m_mfdPanelIndexSecondaryPlayer", u8),
        ("m_suggestedGear", i8),
    ]


class CarStatusData(Record):
    _fields_ = [
        ("m_tractionControl", u8),
        ("m_antiLockBrakes", u8),
        ("m_fuelMix", u8),
        ("m_frontBrakeBias", u8),
        ("m_pitLimiterStatus", u8),
        ("m_fuelInTank", f32),
        ("m_fuelCapacity", f32),
        ("m_fuelRemainingLaps", f32),
        ("m_maxRPM", u16),
        ("m_idleRPM", u16),
        ("m_maxGears", u8),
        ("m_drsAllowed", u8),
        ("m_drsActivationDistance", u16),
        ("m_actualTyreCompound", u8),
        ("m_visualTyreCompound", u8),
        ("m_tyresAgeLaps", u8),
        ("m_vehicleFIAFlags", i8),
        ("m_enginePowerICE", f32),
        ("m_enginePowerMGUK", f32),
        ("m_ersStoreEnergy", f32),
        ("m_ersDeployMode", u8),
        ("m_ersHarvestedThisLapMGUK", f32),
        ("m_ersHarvestedThisLapMGUH", f32),
        ("m_ersDeployedThisLap", f32),
        ("m_networkPaused", u8),
    ]


class PacketCarStatusData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_carStatusData", CarStatusData * 22),
    ]


class FinalClassificationData(Record):
    _fields_ = [
        ("m_position", u8),
        ("m_numLaps", u8),
        ("m_gridPosition", u8),
        ("m_points", u8),
        ("m_numPitStops", u8),
        ("m_resultStatus", u8),
        ("m_resultReason", u8),
        ("m_bestLapTimeInMS", u32),
        ("m_totalRaceTime", f64),
        ("m_penaltiesTime", u8),
        ("m_numPenalties", u8),
        ("m_numTyreStints", u8),
        ("m_tyreStintsActual", u8 * 8),
        ("m_tyreStintsVisual", u8 * 8),
        ("m_tyreStintsEndLaps", u8 * 8),
    ]


class PacketFinalClassificationData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_numCars", u8),
        ("m_classificationData", FinalClassificationData * 22),
    ]


class LobbyInfoData(Record):
    _fields_ = [
        ("m_aiControlled", u8),
        ("m_teamId", u8),
        ("m_nationality", u8),
        ("m_platform", u8),
        ("m_name", char * 32),
        ("m_carNumber", u8),
        ("m_yourTelemetry", u8),
        ("m_showOnlineNames", u8),
        ("m_techLevel", u16),
        ("m_readyStatus", u8),
    ]


class PacketLobbyInfoData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_numPlayers", u8),
        ("m_lobbyPlayers", LobbyInfoData * 22),
    ]


class CarDamageData(Record):
    _fields_ = [
        ("m_tyresWear", f32 * 4),
        ("m_tyresDamage", u8 * 4),
        ("m_brakesDamage", u8 * 4),
        ("m_tyreBlisters", u8 * 4),
        ("m_frontLeftWingDamage", u8),
        ("m_frontRightWingDamage", u8),
        ("m_rearWingDamage", u8),
        ("m_floorDamage", u8),
        ("m_diffuserDamage", u8),
        ("m_sidepodDamage", u8),
        ("m_drsFault", u8),
        ("m_ersFault", u8),
        ("m_gearBoxDamage", u8),
        ("m_engineDamage", u8),
        ("m_engineMGUHWear", u8),
        ("m_engineESWear", u8),
        ("m_engineCEWear", u8),
        ("m_engineICEWear", u8),
        ("m_engineMGUKWear", u8),
        ("m_engineTCWear", u8),
        ("m_engineBlown", u8),
        ("m_engineSeized", u8),
    ]


class PacketCarDamageData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_carDamageData", CarDamageData * 22),
    ]


class LapHistoryData(Record):
    _fields_ = [
        ("m_lapTimeInMS", u32),
        ("m_sector1TimeMSPart", u16),
        ("m_sector1TimeMinutesPart", u8),
        ("m_sector2TimeMSPart", u16),
        ("m_sector2TimeMinutesPart", u8),
        ("m_sector3TimeMSPart", u16),
        ("m_sector3TimeMinutesPart", u8),
        ("m_lapValidBitFlags", u8),
    ]


class TyreStintHistoryData(Record):
    _fields_ = [
        ("m_endLap", u8),
        ("m_tyreActualCompound", u8),
        ("m_tyreVisualCompound", u8),
    ]


class PacketSessionHistoryData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_carIdx", u8),
        ("m_numLaps", u8),
        ("m_numTyreStints", u8),
        ("m_bestLapTimeLapNum", u8),
        ("m_bestSector1LapNum", u8),
        ("m_bestSector2LapNum", u8),
        ("m_bestSector3LapNum", u8),
        ("m_lapHistoryData", LapHistoryData * 100),
        ("m_tyreStintsHistoryData", TyreStintHistoryData * 8),
    ]


class TyreSetData(Record):
    _fields_ = [
        ("m_actualTyreCompound", u8),
        ("m_visualTyreCompound", u8),
        ("m_wear", u8),
        ("m_available", u8),
        ("m_recommendedSession", u8),
        ("m_lifeSpan", u8),
        ("m_usableLife", u8),
        ("m_lapDeltaTime", i16),
        ("m_fitted", u8),
    ]


class PacketTyreSetsData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_carIdx", u8),
        ("m_tyreSetData", TyreSetData * 20),
        ("m_fittedIdx", u8),
    ]


class PacketMotionExData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_suspensionPosition", f32 * 4),
        ("m_suspensionVelocity", f32 * 4),
        ("m_suspensionAcceleration", f32 * 4),
        ("m_wheelSpeed", f32 * 4),
        ("m_wheelSlipRatio", f32 * 4),
        ("m_wheelSlipAngle", f32 * 4),
        ("m_wheelLatForce", f32 * 4),
        ("m_wheelLongForce", f32 * 4),
        ("m_heightOfCOGAboveGround", f32),
        ("m_localVelocityX", f32),
        ("m_localVelocityY", f32),
        ("m_localVelocityZ", f32),
        ("m_angularVelocityX", f32),
        ("m_angularVelocityY", f32),
        ("m_angularVelocityZ", f32),
        ("m_angularAccelerationX", f32),
        ("m_angularAccelerationY", f32),
        ("m_angularAccelerationZ", f32),
        ("m_frontWheelsAngle", f32),
        ("m_wheelVertForce", f32 * 4),
        ("m_frontAeroHeight", f32),
        ("m_rearAeroHeight", f32),
        ("m_frontRollAngle", f32),
        ("m_rearRollAngle", f32),
        ("m_chassisYaw", f32),
        ("m_chassisPitch", f32),
        ("m_wheelCamber", f32 * 4),
        ("m_wheelCamberGain", f32 * 4),
    ]


class TimeTrialDataSet(Record):
    _fields_ = [
        ("m_carIdx", u8),
        ("m_teamId", u8),
        ("m_lapTimeInMS", u32),
        ("m_sector1TimeInMS", u32),
        ("m_sector2TimeInMS", u32),
        ("m_sector3TimeInMS", u32),
        ("m_tractionControl", u8),
        ("m_gearboxAssist", u8),
        ("m_antiLockBrakes", u8),
        ("m_equalCarPerformance", u8),
        ("m_customSetup", u8),
        ("m_valid", u8),
    ]


class PacketTimeTrialData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_playerSessionBestDataSet", TimeTrialDataSet),
        ("m_personalBestDataSet", TimeTrialDataSet),
        ("m_rivalDataSet", TimeTrialDataSet),
    ]


class PacketLapPositionsData(Record):
    _fields_ = [
        ("m_header", PacketHeader),
        ("m_numLaps", u8),
        ("m_lapStart", u8),
        ("m_positionForVehicleIdx", u8 * 22 * 50),
    ]


class FastestLap(Record):
    _fields_ = [
        ("vehicleIdx", u8),
        ("lapTime", f32),
    ]


class Retirement(Record):
    _fields_ = [
        ("vehicleIdx", u8),
        ("reason", u8),
    ]


class DRSDisabled(Record):
    _fields_ = [
        ("reason", u8),
    ]


class TeamMateInPits(Record):
    _fields_ = [
        ("vehicleIdx", u8),
    ]


class RaceWinner(Record):
    _fields_ = [
        ("vehicleIdx", u8),
    ]


class Penalty(Record):
    _fields_ = [
        ("penaltyType", u8),
        ("infringementType", u8),
        ("vehicleIdx", u8),
        ("otherVehicleIdx", u8),
        ("time", u8),
        ("lapNum", u8),
        ("placesGained", u8),
    ]


class SpeedTrap(Record):
    _fields_ = [
        ("vehicleIdx", u8),
        ("speed", f32),
        ("isOverallFastestInSession", u8),
        ("isDriverFastestInSession", u8),
        ("fastestVehicleIdxInSession", u8),
        ("fastestSpeedInSession", f32),
    ]


class StartLights(Record):
    _fields_ = [
        ("numLights", u8),
    ]


class DriveThroughPenaltyServed(Record):
    _fields_ = [
        ("vehicleIdx", u8),
    ]


class StopGoPenaltyServed(Record):
    _fields_ = [
        ("vehicleIdx", u8),
        ("stopTime", f32),
    ]


class Flashback(Record):
    _fields_ = [
        ("flashbackFrameIdentifier", u32),
        ("flashbackSessionTime", f32),
    ]


class Buttons(Record):
    _fields_ = [
        ("buttonStatus", u32),
    ]


class Overtake(Record):
    _fields_ = [
        ("overtakingVehicleIdx", u8),
        ("beingOvertakenVehicleIdx", u8),
    ]


class SafetyCar(Record):
    _fields_ = [
        ("safetyCarType", u8),
        ("eventType", u8),
    ]


class Collision(Record):
    _fields_ = [
        ("vehicle1Idx", u8),
        ("vehicle2Idx", u8),
    ]
