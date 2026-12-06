-- All tunable numbers (design doc section 15). Every value is a [TUNE] starting value.
return {
	StartingCash = 1000,
	MaxPlayers = 20,

	Spawn = { IntervalMin = 75, IntervalMax = 105, Countdown = 15, DespawnAfter = 120,
		RadiusSize = 300, InteractRange = 12, MaxActiveSpawns = 2 },
	RarityWeights = { Stock = 50, Street = 28, Sport = 14, Super = 6, Hyper = 2 },
	BidCaps = { Stock = 2000, Street = 8000, Sport = 25000, Super = 80000, Hyper = 200000 },

	Steal = { JackSpeedThreshold = 10, JackHoldTime = 2, JackRange = 15, UnlockHitsNeeded = 3,
		DealershipLockTime = 120 },

	Chase = { ZoneRadius = 800, JoinWindow = 30, MaxChasers = 5, StolenCarHP = 100,
		DamagePerHit = 10, HitMinRelSpeed = 20, HitCooldown = 1,
		Phase2HP = 50, OwnerHitsToRecover = 5, MaxDuration = 480, CutsceneTime = 5 },

	Economy = { InstantSellPercent = 0.5, SalesTax = 0.10,
		ProtectionDays = 3, ProtectionMinPricePercent = 0.5, ProtectionMinOwnedHours = 24,
		CashLockPercent = 0.30, LockDays = 7 },

	Freeze = { Duration = 5, UsesPerDay = 1, DurationDays = 7 },

	-- Hold drift to slide (rear grip x the car's TuneDriftGrip, from its DriftAbility stat); MinDriftTime of real drifting gives +BoostPercent top speed for BoostDuration, then BoostCooldown.
	-- A "real" drift needs speed >= MinSpeed (studs/s) and a slip angle between MinSlipAngle and MaxSlipAngle (degrees;
	-- above that it is a spin). During the boost the car is pushed forward at BoostAccel (studs/s^2) up to the raised limit.
	-- Assist (forgiving drift): while held, a yaw torque pulls the slide back once it passes AssistSlipAngle and damps
	-- spinning. AssistStrength 0 turns it off.
	Drift = { MinDriftTime = 1, BoostPercent = 0.10, BoostDuration = 2, BoostCooldown = 5,
		MinSlipAngle = 15, MaxSlipAngle = 70, MinSpeed = 30, BoostAccel = 30,
		AssistSlipAngle = 40, AssistStrength = 1,
		-- While held and steering, a yaw torque aims for DriftTargetSlip degrees x steering amount (PD gains in 1/s^2).
		DriftTargetSlip = 30, DriftKp = 10, DriftKd = 4, DriftMaxYawAccel = 8,
		-- In a real drift (held, MinSlipAngle..MaxSlipAngle) under throttle, speed falls at most to SpeedRetention x
		-- per second (0.9: 100 km/h -> ~81 after 2 s, ~73 after 3 s). A push of up to RetentionMaxAccel (studs/s^2)
		-- makes up the difference. Spins (> MaxSlipAngle) and lifting off get no help.
		SpeedRetention = 0.9, RetentionMaxAccel = 40 },

	-- One full day takes CycleMinutes real minutes. Night is ClockTime >= NightStart or < NightEnd.
	DayNight = { CycleMinutes = 20, NightStart = 18.5, NightEnd = 6.0 },

	-- EnterRange: studs from the car for the "Drive" prompt (the seat sits inside the body, so touching it can't seat you).
	Vehicle = { TestCarCooldown = 3, EnterRange = 16 },

	-- SpawnCooldown/PickCooldown: seconds between requests. RequestRange: max studs from your own garage to spawn a car.
	-- PromptRange: studs for the "Garage" menu prompt on the terminal.
	Garage = { SpawnCooldown = 3, PickCooldown = 1, RequestRange = 40, PromptRange = 10 },
}
