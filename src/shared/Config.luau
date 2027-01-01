-- All tunable numbers (design doc section 15). Every value is a [TUNE] starting value.
-- Every price, payout and money amount (car values in CarCatalog, earnings, caps, contract pay, chase rewards, sell %)
-- is a PLACEHOLDER: the owner retunes them all in the final polish (Phase 12). Keep them here, never in services or UI text.
return {
	StartingCash = 1000,
	MaxPlayers = 20,

	-- World car spawns. ZoneJitter: max studs the alert circle's centre is moved off the real spot (circle = RadiusSize).
	-- Bids: the first bid is at least the car's BaseValue, each next bid beats the top bid by MinBidStep, and no bid may
	-- exceed the bidder's cash (no maximum). BidRateLimit: seconds between bids per player.
	Spawn = { IntervalMin = 75, IntervalMax = 105, Countdown = 15, DespawnAfter = 120,
		RadiusSize = 300, InteractRange = 12, MaxActiveSpawns = 2,
		ZoneJitter = 150, MinBidStep = 50, BidRateLimit = 0.3 },
	-- AlertStyle: how big the spawn alert's entrance is (1 = slides in .. 5 = flash and shine, SpawnAlertController).
	AlertStyle = { Stock = 1, Street = 2, Sport = 3, Super = 4, Hyper = 5 },
	RarityWeights = { Stock = 50, Street = 28, Sport = 14, Super = 6, Hyper = 2 },

	-- Unlock bar: the marker crosses the bar at MarkerSpeed bar-widths per second; UnlockZone is the target's width as a
	-- fraction of the bar (Hyper is meant to be really hard). MinPressGap/UnlockTimeout/MaxUnlockPresses bound a
	-- plausible attempt (MaxUnlockPresses = tries per attempt). RetryCooldown: seconds before the same player can
	-- start a new unlock on the same car after a failed attempt. AbandonTime: a stolen (Hot) car with no driver for this long is removed
	-- (a stolen player car goes back to its owner's garage). Jack*: a driven player car can be broken into after it stays
	-- below JackSpeedThreshold (studs/s) for JackHoldTime with the thief on foot within JackRange; the steal cancels if it
	-- speeds up again or the thief gets farther than JackRange.
	-- DeliverTime / DeliverTimeRare: s from the start of the chase a thief has to deliver a stolen PLAYER car
	-- (DeliverTimeRare for Chase.Rarities), else it goes back to its owner's garage. Stolen spawn cars have no deadline.
	Steal = { DeliverTime = 120, DeliverTimeRare = 300, JackSpeedThreshold = 10, JackHoldTime = 2, JackRange = 15, UnlockHitsNeeded = 3,
		DealershipLockTime = 60,
		UnlockZone = { Stock = 0.25, Street = 0.21, Sport = 0.17, Super = 0.14, Hyper = 0.07 },
		MarkerSpeed = 1.0, MinPressGap = 0.15, UnlockTimeout = 30, MaxUnlockPresses = 5, RetryCooldown = 10,
		AbandonTime = 30 },

	-- StealAlarm: alarm sound asset for the owner's steal alert ("rbxassetid://..."). Empty = banner only.
	-- Crash: car-to-car crash sound (CrashController). Empty = no sound (camera shake and sparks still play).
	Sounds = { StealAlarm = "rbxassetid://9073758730", Crash = "rbxassetid://7340406517" },

	-- Crashes between two driven cars (CrashController). Each driver sets their own car to the two-car result, heavier
	-- cars move less. Above CarImpact.GentleSpeed: Restitution (0 = cars stop together, 1 = full bounce) and feedback
	-- (sound, shake, sparks; Cooldown s per car); below it the cars just push (restitution 0). MaxKnock: cap on the
	-- speed change (studs/s, flat only, so it can't launch). Hits above HardSpeed also spin you: SpinPerSpeed rad/s
	-- per stud/s of closing speed, at most MaxSpin. Shake: studs per stud/s of closing speed, at most MaxShake.
	-- Lookahead: s added to twice your ping when guessing where another driver's car really is (Roblox's interpolation
	-- buffer: measured 0.19-0.25 s behind its owner at 5 ms ping, 2026-12-09). ContactMargin: studs of gap that already count
	-- as touching. MaxSnap: most studs your car is moved in one frame to meet the other bumper or back out of an overlap.
	Crash = { Restitution = 0.3, MaxKnock = 120, HardSpeed = 30, SpinPerSpeed = 0.03, MaxSpin = 1.5, Cooldown = 0.6,
		ShakePerSpeed = 0.02, MaxShake = 1.2, ShakeTime = 0.4, Lookahead = 0.22, ContactMargin = 0.3, MaxSnap = 3 },

	-- Studio playtests only (never active in a live server): the dev panel (toggle key, "+cash" amount, fly speeds).
	Studio = { TestCashAmount = 10000, DevPanelKey = "F4", FlySpeedMin = 16, FlySpeedMax = 300, FlySpeedDefault = 80 },

	-- PvP chases (ChaseService, PHASE5_PLAN.md). A chase starts on any player-car steal and on a spawn-car steal of a
	-- rarity in Rarities. Player-car chases first hold the car for CutsceneTime s while the owner picks a car; then the
	-- chase starts: players in ZoneRadius can join for JoinWindow s (MaxChasers). A hit: the hulls within HitRange studs
	-- on the server and a peak closing speed >= HitMinRelSpeed over the last HitWindow s (samples faster than the car's
	-- top speed x MaxPlausibleSpeedFactor ignored), or a "would they have hit" (below); one per contact and per
	-- HitCooldown s; -DamagePerHit HP. HP 0 in phase 1: the top hitter takes the car (phase 2, Phase2HP; the owner wins
	-- at OwnerHitsToRecover phase-2 hits).
	-- Cash: HitReward per chaser hit once the car has travelled MinRewardDistance, at most MaxRewardPerChase per chase
	-- and PairRewardCap per PairRewardWindow s off one holder; the owner gets OwnerHitShare of it (OwnerShareCap).
	Chase = { ZoneRadius = 800, JoinWindow = 30, MaxChasers = 5, StolenCarHP = 100,
		DamagePerHit = 10, HitMinRelSpeed = 20, HitCooldown = 1,
		-- MaxDuration: s chasers may chase (from the start of phase 1); a spawn-car chase ends then and the thief keeps
		-- the car. A player car's chase lasts until its Steal.DeliverTime(Rare) deadline: for Super/Hyper the last
		-- part is owner-only.
		Phase2HP = 50, OwnerHitsToRecover = 5, MaxDuration = 120, CutsceneTime = 7,
		Phase2Duration = 60, -- s: phase 2's own timer, from the handover (same length as the new holder's store lock)
		Rarities = { Super = true, Hyper = true }, HitRange = 1.5, HitWindow = 0.3, MaxPlausibleSpeedFactor = 1.3,
		-- "Would they have hit": a car whose speed changes by HitJumpSpeed within HitJumpSpan s was just knocked on its
		-- driver's screen (brakes lose ~5 studs/s in that time). The server takes both cars from just before that and
		-- moves them on with their speed and turn rate (at most HitMaxTurn rad/s) for HitProjectTime s + both pings x
		-- HitProjectPerPing (at most HitProjectMax): a hit if the hulls would overlap, closing at >= HitMinRelSpeed.
		-- Each screen reacts to the other car early by its lag, so on the server the cars often stop short without ever
		-- touching. A jump of the rammer's own car only looks HitProjectSelf s ahead, whatever the pings (a modded
		-- client could fake its own jump and its own lag; measured: 0.05-0.47 s at 90-200 ms ping).
		HitJumpSpeed = 10, HitJumpSpan = 0.07, HitJumpTime = 0.1, HitMaxTurn = 3, HitProjectTime = 0.25, HitProjectPerPing = 1,
		HitProjectMax = 0.7, HitProjectSelf = 0.35,
		HitReward = 50, MaxRewardPerChase = 300, OwnerHitShare = 0.1, OwnerShareCap = 150,
		MinRewardDistance = 300, PairRewardCap = 600, PairRewardWindow = 3600,
		UpdateRate = 2 }, -- Hz of ChaseUpdate (map markers, zone ring, HUD) to participants and players in the zone

	-- Mini map: SizePC / SizeMobile px circle, StudsPerPixel at the small map's scale, DotRate Hz of PlayerDots.
	Map = { SizePC = 220, SizeMobile = 140, StudsPerPixel = 6, BigMapKey = "M", DotRate = 1 },

	-- SellCooldown: seconds between instant sells. StolenSellHold: seconds after a stolen car is delivered before it can be
	-- sold or listed. SalesTax: share of a showroom/marketplace sale the seller pays (Phase 7). Purchase protection: a
	-- bought car can't be stolen for ProtectionDays if the price was >= ProtectionMinPricePercent x value, the seller had
	-- owned it >= ProtectionMinOwnedHours, and it hadn't been protected in the last ProtectionCooldownDays.
	Economy = { InstantSellPercent = 0.5, SellCooldown = 1, StolenSellHold = 600, SalesTax = 0.025,
		ProtectionDays = 3, ProtectionMinPricePercent = 1.0, ProtectionMinOwnedHours = 24, ProtectionCooldownDays = 7,
		CashLockPercent = 0.30, LockDays = 7 },

	-- Plots never given to a player, with old and new dealerships (PlotId). D19: its street lies 2-4 studs above the garage.
	BlockedPlots = { "D19" },
	-- New dealerships (DealershipKit, DEALERSHIP_V2_PLAN.md). New: false = the old ones from the place. Styles: the outside by
	-- the plot marker's District. LampColor: lamps outside, in the garage and City's light lines.
	-- Free sizes for cars: garage lane 10.9 wide between bench and glass, its opening 11.2 high; display platform 18 x 10.
	-- TestSave: phone tests in the published CarGame_MapV2 only (true has no effect in any other place): everyone gets four floors and
	-- 16 cars in a save that lives in the server's memory. Real saves and the real leaderboard are not read or written.
	Dealership = { New = true, TestSave = false, LampColor = Color3.fromRGB(160, 84, 50), Styles = {
		Shinbaya = "Neon", Kirigaoka = "Japanese", Bamboo = "Japanese", Hanazono = "Japanese", Hanamori = "Japanese",
		Forest = "Lodge", Farmland = "Barn", Outskirts = "Barn", Midtown = "City", Ginmon = "City", Kita = "City",
		TekkoYard = "Harbour", Docks = "Harbour" } },
	-- [TUNE] Dealership upgrades (PHASE9_PLAN.md §2, §3, §8), bought from SORA. ALL PRICES ARE PLACEHOLDERS (the owner sets
	-- every money value later). Garage: Sizes[level + 1] cars (level 0 = Sizes[1]); Prices[n] buys level n. Displays:
	-- StartDisplays free, then DisplayPrices[n] buys display n, one at a time, DisplaysPerFloor per floor; a full floor
	-- unlocks buying the next floor (FloorPrices[n], floor 1 is free), up to MaxFloors. Cooldown: s between buys.
	-- ShowroomCooldown: s between "put a car on a display" changes.
	Upgrades = {
		Garage = { Sizes = { 5, 7, 9, 11, 13, 16 }, Prices = { 5000, 12000, 25000, 45000, 80000 } },
		StartDisplays = 2, DisplaysPerFloor = 4, MaxFloors = 4,
		DisplayPrices = { 0, 0, 2000, 4000, 6000, 7000, 8000, 9000, 12000, 14000, 16000, 18000, 22000, 25000, 28000, 31000 },
		FloorPrices = { 0, 20000, 45000, 90000 },
		StaffPrice = 30000, Cooldown = 1, ShowroomCooldown = 0.5,
	},
	-- Dealership escalators (FloorService): Speed in studs/s along the slope; step lines are drawn within AnimateRange.
	Escalator = { Speed = 6, AnimateRange = 150 },
	-- [TUNE] Dealership staff (StaffService, PHASE9_PLAN.md §4). Count staff per plot; they exist only while a visitor
	-- is within ActiveRange (studs) of the desk. Customers use the desk within PromptRange and pick within PickRange.
	-- An escort waits at each landing until the customer is within FollowRange (up to WaitForCustomer s), gives up if
	-- they're over LostRange away for LostTime s, then waits by the car until they're within ArriveRange (up to
	-- WaitAtCar s) and stays StayAtCar s. Cooldown: s between picks.
	Staff = { Count = 6, ActiveRange = 150, PromptRange = 8, PickRange = 15, WalkSpeed = 14, FollowRange = 16,
		WaitForCustomer = 30, LostRange = 60, LostTime = 3, ArriveRange = 14, WaitAtCar = 45, StayAtCar = 8, Cooldown = 2 },
	-- Showroom labels (LabelSightController): line-of-sight checks per second, fade time (s), see-through parts a ray
	-- may pass before it counts as blocked.
	LabelSight = { Rate = 8, FadeTime = 0.15, MaxPassThrough = 6 },
	-- [TUNE] Car paint in the garage (ShopService, PHASE9_PLAN.md §5). ColourPrice: each colour, bought once per category
	-- (PLACEHOLDER). Palette: the 16 colours of every category. DefaultRim: the rims' colour until one is applied.
	-- PromptRange: studs for the garage's Store and Customize prompts. The car must be in the garage, slower than MaxSpeed
	-- studs/s, with its owner within UseRange studs. Cooldowns: s between buys / applies per player.
	Customize = { ColourPrice = 500, PromptRange = 20, UseRange = 30, MaxSpeed = 2, BuyCooldown = 1, ApplyCooldown = 0.5,
		DefaultRim = Color3.fromRGB(70, 72, 80),
		Palette = {
			{ Name = "Crimson", Color = Color3.fromRGB(220, 30, 45) },
			{ Name = "Sunset", Color = Color3.fromRGB(255, 110, 30) },
			{ Name = "Amber", Color = Color3.fromRGB(255, 180, 0) },
			{ Name = "Lemon", Color = Color3.fromRGB(240, 230, 40) },
			{ Name = "Lime", Color = Color3.fromRGB(140, 230, 40) },
			{ Name = "Emerald", Color = Color3.fromRGB(20, 190, 90) },
			{ Name = "Teal", Color = Color3.fromRGB(0, 200, 180) },
			{ Name = "Cyan", Color = Color3.fromRGB(40, 200, 255) },
			{ Name = "Electric Blue", Color = Color3.fromRGB(30, 100, 255) },
			{ Name = "Indigo", Color = Color3.fromRGB(80, 50, 200) },
			{ Name = "Violet", Color = Color3.fromRGB(150, 60, 230) },
			{ Name = "Magenta", Color = Color3.fromRGB(230, 40, 200) },
			{ Name = "Hot Pink", Color = Color3.fromRGB(255, 80, 150) },
			{ Name = "Pearl", Color = Color3.fromRGB(240, 240, 245) },
			{ Name = "Graphite", Color = Color3.fromRGB(70, 72, 80) },
			{ Name = "Midnight", Color = Color3.fromRGB(18, 18, 24) },
		},
	},

	-- [TUNE] Showroom trading (PHASE7_PLAN.md): listed cars stand on display spots (Spots in the marketplace building,
	-- your showroom's displays), priced >= ListingMinPercent x value. MaxListings: cars per player at the MARKETPLACE
	-- (Phase 9: showroom for-sale cars have no limit but the displays).
	-- Buyers use the car's prompt (PromptRange) and must be within BuyRange studs of it (server check). Cooldowns: s per
	-- player. TradeLogSize: sales kept in each player's data.
	-- PriceSteps: the borders of SORA Market's price filter.
	Market = { PriceSteps = { 5000, 25000, 100000 }, Spots = 24, MaxListings = 3, ListingMinPercent = 0.5, BuyRange = 15, PromptRange = 12, ListCooldown = 2,
		UnlistCooldown = 1, BuyCooldown = 1, OfferCooldown = 0.5, TradeLogSize = 20 },

	-- [TUNE] SORA, the in-game pad (PHASE8_PLAN.md). Key / GamepadKey open and close it. MarketRefresh: s between Market
	-- app refreshes while it's open. DriveWidth: share of the screen width it takes on a phone while you drive (the
	-- A-Chassis steer and pedal buttons at both edges stay uncovered: 0.5 measured on an iPhone 13, 2026-12-13). CityListRange: a car parked out in the city can be listed from SORA only with no other player
	-- within this many studs of it. RequestCooldown: s between pad data requests per player.
	Pad = { Key = "I", GamepadKey = "ButtonY", MarketRefresh = 5, DriveWidth = 0.5, CityListRange = 100,
		RequestCooldown = 1 },
	-- [TUNE] SORA step B (PHASE8_PLAN.md §4-§7, §10). Leaderboard: all-servers top Top by net worth (OrderedDataStore);
	-- a player's value is written at most every WriteEvery s (only if it changed) and on leave, the top list is read
	-- every ReadEvery s per server. Alerts: entries kept.
	Leaderboard = { Top = 10, WriteEvery = 300, ReadEvery = 300, Cooldown = 2 },
	Alerts = { Keep = 50 },
	-- [TUNE] SORA step C (PHASE8_PLAN.md §8, §12). Daily challenges: Count different challenges from the pool
	-- (shared/Challenges) every Length s per player, counted from when the set was given; Reward by difficulty, paid
	-- on completion. A listing counts for "sell or list" once it has stayed listed ListMinTime s (or sold).
	-- Photo mode: the camera orbits within MaxDistance studs of your car or character; it starts only below MaxSpeed
	-- studs/s.
	Daily = { Length = 86400, Count = 3, Reward = { Easy = 300, Medium = 1000, Hard = 3000 }, ListMinTime = 300 },
	-- Roblox user ids that may use the free cam (F7) in live servers, besides the place's owner (FreeCam.luau)
	FreeCamUsers = {} :: { number },
	Photo = { MaxDistance = 40, MinDistance = 6, MaxSpeed = 5 },
	-- Player settings (SORA Settings app): number = { default, min, max }; boolean = default; text = { default, choices... }.
	-- The server keeps only these keys and clamps every value (PadService). SettingsCooldown: s between saves.
	Settings = {
		MusicVolume = { 0.5, 0, 1 }, EffectsVolume = { 1, 0, 1 }, EngineVolume = { 1, 0, 1 },
		CrashShake = true, FieldOfView = { 70, 60, 90 },
		MiniMap = true, MapSize = { "Normal", "Small", "Normal", "Large" },
		KeyHints = true, SpeedUnit = { "km/h", "km/h", "mph" },
		SpawnAlerts = true, ChaseInvites = true,
		ButtonSize = { 1, 0.8, 1.4 }, LeftHanded = false, LowEffects = false,
		CinemaLook = true, -- LookController
		MotionEffects = true, -- MotionController: wider view and streaks at speed
		RainEffects = true, -- WeatherController: rain, wet roads and the rain sky on this screen
		ShowcaseCamera = true, -- CarBeautyController: circles your car when you sit still
	},
	SettingsCooldown = 2,
	MapSizeScale = { Small = 0.75, Normal = 1, Large = 1.3 },

	-- [TUNE] Car earnings (PHASE6_PLAN.md §B). Every owned car adds PerTick[key] to its stored cash every Tick s while its
	-- owner is in the game (key "Beginner" for the beginner car, else its rarity), up to CapTicks ticks' worth (240 = 2 h).
	-- Driving it CollectDistance[key] studs in one go pays it all out. The server measures the drive at 5 Hz: a sample
	-- counts only while the owner drives, upright (UpVector.Y >= MinUpright), with ground within GroundRay studs below,
	-- and no faster than the car's top speed x SpeedFactor (a teleport counts 0). BarDistance: studs the cash bar above
	-- the car shows from.
	CarEarnings = { Tick = 30, CapTicks = 240,
		PerTick = { Beginner = 3, Stock = 5, Street = 12, Sport = 30, Super = 70, Hyper = 160 },
		CollectDistance = { Beginner = 3000, Stock = 4000, Street = 6000, Sport = 9000, Super = 13000, Hyper = 18000 },
		SpeedFactor = 1.3, MinUpright = 0.5, GroundRay = 10, BarDistance = 400 },

	-- [TUNE] Contracts (PHASE6_PLAN.md §C), from the contract board at your garage terminal. Drive one of your own cars
	-- through up to Checkpoints car-spawn points in order, each one further along toward the last. The route's driven
	-- length (garage -> checkpoints) picks the length (Length bands, studs) and Pay. Hot contracts pay HotMultiplier x
	-- and have their own cap; the car has HotHP and other players' cars ram it with the chase hit check (Config.Chase
	-- DamagePerHit). At HP 0 the contract fails and the top rammer takes the car (if their garage has room). No beginner
	-- cars on Hot.
	-- Caps: HourlyCap / HotHourlyCap paid per player over the last CapWindow s. A leg fails the contract if it's done
	-- faster than its straight length / (the car's top speed x SpeedFactor), or if the car really travelled less than
	-- LegDistanceShare of that length on it (5 Hz samples; steps faster than top speed x SpeedFactor count 0, so a
	-- teleport after waiting out the time still fails). CheckpointRadius: studs. AbandonTime: s out of the car before
	-- the contract fails (the car stays). MarkerDistance: studs the Hot marker shows from. MapRate: Hz of Hot positions.
	Contracts = { Pay = { Short = 300, Medium = 450, Long = 600 }, HotMultiplier = 5, HotHP = 150,
		HourlyCap = 2400, HotHourlyCap = 4500, CapWindow = 3600,
		Length = { Short = { 700, 1600 }, Medium = { 1600, 2800 }, Long = { 2800, 4500 } },
		Checkpoints = 3, CheckpointRadius = 45, SpeedFactor = 1.3, LegDistanceShare = 0.8, AbandonTime = 60,
		TakeCooldown = 2, MarkerDistance = 2000, MapRate = 2 },

	Freeze = { Duration = 5, UsesPerDay = 1, DurationDays = 7 },

	-- Hold drift to slide (rear grip x the car's TuneDriftGrip, from its DriftAbility stat); MinDriftTime of real drifting gives +BoostPercent top speed for BoostDuration, then BoostCooldown.
	-- A "real" drift needs speed >= MinSpeed (studs/s) and a slip angle between MinSlipAngle and MaxSlipAngle (degrees;
	-- above that it is a spin). During the boost the car is pushed forward at BoostAccel (studs/s^2) up to the raised limit.
	-- How the car turns and slides: Handling below.
	Drift = { MinDriftTime = 1, BoostPercent = 0.10, BoostDuration = 2, BoostCooldown = 5,
		MinSlipAngle = 15, MaxSlipAngle = 70, MinSpeed = 30, BoostAccel = 30,
		-- In a real drift (held, MinSlipAngle..MaxSlipAngle) under throttle, speed falls at most to SpeedRetention x
		-- per second (0.9: 100 km/h -> ~81 after 2 s, ~73 after 3 s). A push of up to RetentionMaxAccel (studs/s^2)
		-- makes up the difference. Spins (> MaxSlipAngle) and lifting off get no help.
		SpeedRetention = 0.9, RetentionMaxAccel = 40 },

	-- [TUNE] Arcade handling (shared/HandlingLogic, applied by DriftController). Per car: CarStats TuneTurnGrip, TuneDriftAngle.
	-- MinRadius: studs, the tightest circle. TurnSnap (1/s): how fast the car takes up the turn a key asks for; MaxTurnAccel
	-- (rad/s^2) and MaxTurnRate (rad/s) limit it. SideGrip (1/s): how fast sideways sliding stops. FullSpeed: studs/s from which it all works.
	-- DriftMinSpeed: studs/s to start a drift. DriftBuild: s from straight to a full drift (the body follows the tyres).
	-- DriftSnap (1/s), MaxDriftTurnRate (rad/s), DriftTurnAccel (rad/s^2): how the nose follows. DriftTurn: rad/s the car's
	-- path turns in a full drift at 100 studs/s; DriftTurnFall: how much less when faster (1 = like grip, 0 = the same);
	-- DriftTurnMax when slow; DriftForce (studs/s^2): the most the script adds. SwapTime: s of steering against it before it swaps.
	-- LooseTime / GripTime: s for the tyres to let go / to grip again after DRIFT.
	-- Exit (DRIFT released while sideways): the nose stays where it points and the path turns to it: ExitTurn (rad/s), with at
	-- most ExitForce (studs/s^2), building up over ExitRamp s. Speed is kept until the slip is under ExitDone degrees (at most
	-- ExitMax s) and ExitPull s longer (ExitAccel, studs/s^2). ChaseService knows this turn (jumpFrom), so it's no ram.
	-- StrayAlign (1/s): after a slide without DRIFT the nose turns to the way it travels (no speed kept). CrashTime: s in which it comes back after a crash.
	-- Wheel*: A-Chassis steering of the wheels you see: step per tick out and back, lock left at speed (%); WheelDriftSteer in a drift.
	Handling = { MinRadius = 24, TurnSnap = 24, MaxTurnAccel = 22, MaxTurnRate = 3.2, SideGrip = 3.5, FullSpeed = 12,
		SlideMinSpeed = 12, DriftMinSpeed = 25, DriftBuild = 0.5, DriftSnap = 6, MaxDriftTurnRate = 3, DriftTurnAccel = 12,
		DriftTurn = 1.1, DriftTurnFall = 0.45, DriftTurnMax = 1.6, DriftForce = 150, SwapTime = 0.15,
		LooseTime = 0.1, GripTime = 0.3,
		-- Throttle let go (owner, 31 Dec: the car rolled on far too long): the car brakes lightly by itself with CoastBrake
		-- (part of the full brake), building up over CoastRamp s (Drive script patch in BuildCars).
		CoastBrake = 0.32, CoastRamp = 0.3,
		-- The same in reverse, and the car stays where it stopped, also on a slope (owner, 1 Jan). No pedal and slower than
		-- HoldSpeed (studs/s): held with HoldBrake (part of the full brake) and HoldAccel (studs/s^2 of the car's mass; 35 is
		-- its whole weight) until a pedal is pressed or a hit makes it faster than HoldRelease.
		-- ReverseBrake: the same roll-out backwards. Measured (driving-22): 0.32 brakes only ~11 studs/s^2 at reverse speeds
		-- (forwards, drag does the rest), so reversing took 3.4 s to stand.
		HoldSpeed = 3, HoldRelease = 8, HoldBrake = 0.6, HoldAccel = 45, ReverseBrake = 0.7,
		ExitTurn = 3.5, ExitForce = 500, ExitRamp = 0.1, ExitDone = 5, ExitMax = 1.2, ExitPull = 0.5, ExitAccel = 20, StrayAlign = 1.5, CrashTime = 0.6,
		WheelSpeed = 0.32, WheelReturn = 0.3, WheelMinSteer = 12, WheelDriftSteer = 70 },

	-- [TUNE] Keeps the car you drive on its wheels (DriftController; owner, 30 Dec: "ragdolling is a huge problem").
	-- AirGravity (studs/s^2): extra pull down while no wheel is near the ground; A-Chassis's cars weigh only 35 instead of
	-- 196, so they floated. Upright (1/s^2) and Damping (1/s) turn roll and pitch back towards the road (in the air: towards
	-- level), at most MaxAccel (rad/s^2). On the road only beyond FreeTilt degrees, so the springs work as before. Not below
	-- MinSpeed (studs/s) on the ground: a car lying still is turned over with R. After a hit (HitTime s): roll and pitch at
	-- most HitTumble rad/s, upward speed at most HitRise studs/s.
	Stability = { AirGravity = 85, Upright = 40, Damping = 9, MaxAccel = 45, FreeTilt = 10, MinSpeed = 6,
		HitTime = 0.5, HitTumble = 1, HitRise = 8 },

	-- One full day takes CycleMinutes real minutes. Night is ClockTime >= NightStart or < NightEnd.
	-- RainShare: one shower every night and every day, lasting this part of it, at a random time (owner, 2 Jan: 30 % and 30 %)
	DayNight = { CycleMinutes = 20, NightStart = 18.5, NightEnd = 6.0, RainShare = 0.3 },

	-- Changing lights of the two towers. At night each tower gets a new random set after ChangeEvery = { min, max } seconds;
	-- players see it fade over FadeTime seconds. DaySet is shown by day. Sets: tower -> set name -> colour per zone, copied
	-- from Assets/Props/Shin_SkyTower and Shin_LatticeTower NOTES.md (branch props).
	TowerLights = {
		ChangeEvery = { 120, 180 },
		FadeTime = 3,
		DaySet = "By day",
		Sets = {
			SkyTower = {
				["Turquoise"] = { A = Color3.fromRGB(0, 158, 153), B = Color3.fromRGB(140, 255, 242) },
				["Pink"] = { A = Color3.fromRGB(158, 64, 158), B = Color3.fromRGB(255, 184, 242) },
				["Orange"] = { A = Color3.fromRGB(217, 61, 8), B = Color3.fromRGB(255, 158, 64) },
				["Blue and white"] = { A = Color3.fromRGB(13, 56, 217), B = Color3.fromRGB(255, 255, 255) },
				["Violet and cyan"] = { A = Color3.fromRGB(107, 26, 204), B = Color3.fromRGB(26, 242, 255) },
				["Red"] = { A = Color3.fromRGB(191, 10, 20), B = Color3.fromRGB(255, 204, 158) },
				["By day"] = { A = Color3.fromRGB(140, 148, 158), B = Color3.fromRGB(204, 214, 224) },
			},
			LatticeTower = {
				["Violet and pink"] = { A = Color3.fromRGB(107, 26, 204), B = Color3.fromRGB(255, 40, 130), C = Color3.fromRGB(60, 230, 255) },
				["Classic red"] = { A = Color3.fromRGB(217, 45, 8), B = Color3.fromRGB(255, 90, 30), C = Color3.fromRGB(255, 235, 210) },
				["Turquoise"] = { A = Color3.fromRGB(0, 130, 150), B = Color3.fromRGB(0, 220, 190), C = Color3.fromRGB(220, 255, 250) },
				["Blue and white"] = { A = Color3.fromRGB(13, 56, 217), B = Color3.fromRGB(70, 140, 255), C = Color3.fromRGB(255, 255, 255) },
				["Gold"] = { A = Color3.fromRGB(200, 90, 10), B = Color3.fromRGB(255, 170, 50), C = Color3.fromRGB(255, 240, 200) },
				["Green"] = { A = Color3.fromRGB(0, 120, 50), B = Color3.fromRGB(90, 230, 80), C = Color3.fromRGB(230, 255, 200) },
				["Cherry blossom"] = { A = Color3.fromRGB(200, 60, 130), B = Color3.fromRGB(255, 160, 205), C = Color3.fromRGB(255, 255, 255) },
				["By day"] = { A = Color3.fromRGB(185, 60, 40), B = Color3.fromRGB(200, 75, 50), C = Color3.fromRGB(225, 225, 225) },
			},
		},
	},

	-- EnterRange: studs from the car for the "Drive" prompt (the seat sits inside the body, so touching it can't seat you).
	-- OwnerRange: a car with no driver is simulated by the server and held by its parking brake (a walker can't push
	-- it), unless a driven car is within this many studs: then that driver simulates it too and the brake lets go, so
	-- their crash is worked out on one machine and the parked car gets shoved by mass and speed.
	-- ParkBrakeAccel: the brake's hold (studs/s^2 of the car's mass). ParkHoldAccel: while a driver is near (OwnerRange):
	-- enough for a slope, little enough to be pushed by a crash. HullLift: studs from the ground to the bottom of
	-- the flat, invisible box cars hit each other with (so a bumper never rides up another car). BumperLift:
	-- the same for the box that meets walls and rails (kerbs are up to 1.4 high, rails 3).
	Vehicle = { EnterRange = 16, OwnerRange = 60, ParkBrakeAccel = 400, ParkHoldAccel = 35, HullLift = 0.6, BumperLift = 1.5 },

	-- The "Flip car [R]" button: shown when the car is tilted more than TiltDeg, slower than MaxSpeed studs/s, for
	-- ShowAfter s. A flip rolls it upright over Duration s and lifts it Lift studs. Cooldown s per player.
	Flip = { TiltDeg = 60, MaxSpeed = 4, ShowAfter = 1, Duration = 0.5, Lift = 3, Cooldown = 5 },

	-- SpawnCooldown/PickCooldown: seconds between requests. RequestRange: max studs from your own garage to spawn a car.
	-- PromptRange: studs for the "Garage" menu prompt on the terminal.
	Garage = { SpawnCooldown = 3, PickCooldown = 1, RequestRange = 40, PromptRange = 10 },
}
