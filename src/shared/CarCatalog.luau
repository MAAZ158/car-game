-- Placeholder cars with fictional brands only (design doc section 3). ModelName = model in ReplicatedStorage.CarModels.
-- Per-car stats (the designer sets these; shared/CarStats turns them into A-Chassis tune values):
--   TopSpeed      km/h
--   Acceleration  seconds from 0 to 100 km/h (lower = quicker)
--   Handling      1-10: tyre grip and steering lock
--   Braking       1-10: brake strength
--   Weight        kg
--   DriftAbility  1-10: how easily the rear slides while DRIFT is held
-- TopSpeed and Acceleration: the owner's numbers for all 20 cars (2026-12-31). Other stats and values are placeholders.
local cars = {
	-- Kaze RS replaced the Bolt Mini (owner, 2026-12-14): same Stock slot, value and stats. Old Bolt Mini records are
	-- remapped on load (DataService.RemapRetired). Mesh body (Assets/Cars/Civic_Type_R on asset-pipeline).
	{ Id = "KazeRS", Name = "Kaze RS", Rarity = "Stock", BaseValue = 800, IsBeginner = true,
		TopSpeed = 145, Acceleration = 5.4, Handling = 5, Braking = 5, Weight = 1150, DriftAbility = 5 },
	-- Shinobi replaced the Pacer Hatch and Kuro the Rook Wagon (owner, 2026-12-26): same Stock slots and values.
	{ Id = "Shinobi", Name = "Shinobi", Rarity = "Stock", BaseValue = 1200, IsBeginner = true,
		TopSpeed = 140, Acceleration = 5.8, Handling = 5, Braking = 5, Weight = 1300, DriftAbility = 6 },
	{ Id = "Kuro", Name = "Kuro", Rarity = "Stock", BaseValue = 1500, IsBeginner = true,
		TopSpeed = 135, Acceleration = 6.5, Handling = 4, Braking = 4, Weight = 1450, DriftAbility = 6 },
	-- Kuro Ryu replaced the Vanta Coupe (owner, 2026-12-22); the other three are new. Values and stats are placeholders.
	{ Id = "KuroRyu", Name = "Kuro Ryū", Rarity = "Street", BaseValue = 6000, IsBeginner = false,
		TopSpeed = 160, Acceleration = 5.0, Handling = 7, Braking = 6, Weight = 1300, DriftAbility = 8 },
	{ Id = "KaminariGT", Name = "Kaminari GT", Rarity = "Street", BaseValue = 6500, IsBeginner = false,
		TopSpeed = 165, Acceleration = 4.3, Handling = 5, Braking = 6, Weight = 1550, DriftAbility = 7 },
	{ Id = "OniR", Name = "Oni R", Rarity = "Street", BaseValue = 7500, IsBeginner = false,
		TopSpeed = 170, Acceleration = 3.4, Handling = 8, Braking = 7, Weight = 1150, DriftAbility = 5 },
	{ Id = "Shogin", Name = "Shogin", Rarity = "Street", BaseValue = 7000, IsBeginner = false,
		TopSpeed = 160, Acceleration = 5.2, Handling = 6, Braking = 6, Weight = 1450, DriftAbility = 7 },
	-- Raikou replaced the Kestrel GT; the other four are new. Values and stats are placeholders.
	{ Id = "Raikou", Name = "Raikou", Rarity = "Sport", BaseValue = 22000, IsBeginner = false,
		TopSpeed = 180, Acceleration = 4.8, Handling = 7, Braking = 6, Weight = 1050, DriftAbility = 8 },
	{ Id = "OniV8", Name = "Oni V8", Rarity = "Sport", BaseValue = 24000, IsBeginner = false,
		TopSpeed = 185, Acceleration = 3.8, Handling = 6, Braking = 7, Weight = 1650, DriftAbility = 7 },
	{ Id = "Ryujin", Name = "Ryūjin", Rarity = "Sport", BaseValue = 26000, IsBeginner = false,
		TopSpeed = 185, Acceleration = 3.9, Handling = 7, Braking = 7, Weight = 1750, DriftAbility = 6 },
	{ Id = "Raiden8", Name = "Raiden 8", Rarity = "Sport", BaseValue = 28000, IsBeginner = false,
		TopSpeed = 180, Acceleration = 4.6, Handling = 7, Braking = 7, Weight = 1550, DriftAbility = 5 },
	{ Id = "Hayate", Name = "Hayate", Rarity = "Sport", BaseValue = 30000, IsBeginner = false,
		TopSpeed = 190, Acceleration = 3.0, Handling = 8, Braking = 8, Weight = 1650, DriftAbility = 5 },
	-- Kitsune replaced the Nyx Spectre; the other Super cars are new. Values and stats are placeholders.
	{ Id = "Kitsune", Name = "Kitsune", Rarity = "Super", BaseValue = 60000, IsBeginner = false,
		TopSpeed = 225, Acceleration = 2.9, Handling = 9, Braking = 8, Weight = 1420, DriftAbility = 7 },
	{ Id = "Arashikage", Name = "Arashikage", Rarity = "Super", BaseValue = 65000, IsBeginner = false,
		TopSpeed = 200, Acceleration = 3.2, Handling = 9, Braking = 9, Weight = 1450, DriftAbility = 5 },
	{ Id = "Kurotora", Name = "Kurotora", Rarity = "Super", BaseValue = 70000, IsBeginner = false,
		TopSpeed = 210, Acceleration = 3.1, Handling = 8, Braking = 8, Weight = 1600, DriftAbility = 6 },
	{ Id = "Kurokami", Name = "Kurokami", Rarity = "Super", BaseValue = 80000, IsBeginner = false,
		TopSpeed = 215, Acceleration = 2.9, Handling = 8, Braking = 8, Weight = 1575, DriftAbility = 6 },
	{ Id = "Fujin", Name = "Fujin", Rarity = "Super", BaseValue = 75000, IsBeginner = false,
		TopSpeed = 220, Acceleration = 2.85, Handling = 9, Braking = 9, Weight = 1385, DriftAbility = 6 },
	-- Shiden replaced the Aurex Zenith.
	{ Id = "Shiden", Name = "Shiden", Rarity = "Hyper", BaseValue = 180000, IsBeginner = false,
		TopSpeed = 240, Acceleration = 3.0, Handling = 9, Braking = 9, Weight = 1500, DriftAbility = 7 },
	-- Both new (2026-12-30), they replace nothing. Values and stats are placeholders.
	{ Id = "Puroton", Name = "Puroton", Rarity = "Hyper", BaseValue = 200000, IsBeginner = false,
		TopSpeed = 245, Acceleration = 2.6, Handling = 9, Braking = 9, Weight = 1675, DriftAbility = 6 },
	{ Id = "RengokuV12", Name = "Rengoku V12", Rarity = "Hyper", BaseValue = 220000, IsBeginner = false,
		TopSpeed = 250, Acceleration = 2.5, Handling = 8, Braking = 9, Weight = 1770, DriftAbility = 7 },
}

local CarCatalog = {}
for _, car in cars do
	car.ModelName = car.Id
	CarCatalog[car.Id] = car
end
return CarCatalog
