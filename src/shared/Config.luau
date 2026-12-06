-- All tunable numbers (design doc section 15). Every value is a [TUNE] starting value.
return {
	StartingCash = 1000,
	MaxPlayers = 20,

	Spawn = { IntervalMin = 120, IntervalMax = 180, Countdown = 15, DespawnAfter = 60,
		RadiusSize = 300, InteractRange = 12 },
	RarityWeights = { Stock = 50, Street = 28, Sport = 14, Super = 6, Hyper = 2 },
	BidCaps = { Stock = 2000, Street = 8000, Sport = 25000, Super = 80000, Hyper = 200000 },

	Steal = { JackSpeedThreshold = 10, JackHoldTime = 2, JackRange = 15, UnlockHitsNeeded = 3,
		DealershipLockTime = 120 },

	Chase = { ZoneRadius = 400, JoinWindow = 30, MaxChasers = 5, StolenCarHP = 100,
		DamagePerHit = 10, HitMinRelSpeed = 20, HitCooldown = 1,
		Phase2HP = 50, OwnerHitsToRecover = 5, MaxDuration = 480, CutsceneTime = 5 },

	Economy = { InstantSellPercent = 0.5, SalesTax = 0.10,
		ProtectionDays = 3, ProtectionMinPricePercent = 0.5, ProtectionMinOwnedHours = 24,
		CashLockPercent = 0.30, LockDays = 7 },

	Freeze = { Duration = 5, UsesPerDay = 1, DurationDays = 7 },
}
