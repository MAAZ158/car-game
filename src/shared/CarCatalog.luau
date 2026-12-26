-- Placeholder cars with fictional brands only (design doc section 3). ModelName = model in ReplicatedStorage.CarModels.
-- Per-car stats (the designer sets these; shared/CarStats turns them into A-Chassis tune values):
--   TopSpeed      km/h
--   Acceleration  seconds from 0 to 100 km/h (lower = quicker)
--   Handling      1-10: tyre grip and steering lock
--   Braking       1-10: brake strength
--   Weight        kg
--   DriftAbility  1-10: how easily the rear slides while DRIFT is held
local cars = {
	-- Kaze RS replaced the Bolt Mini (owner, 2026-12-14): same Stock slot, value and stats. Old Bolt Mini records are
	-- remapped on load (DataService.RemapRetired). Mesh body (Assets/Cars/Civic_Type_R on asset-pipeline).
	{ Id = "KazeRS", Name = "Kaze RS", Rarity = "Stock", BaseValue = 800, IsBeginner = true,
		TopSpeed = 110, Acceleration = 7.5, Handling = 5, Braking = 5, Weight = 1150, DriftAbility = 5 },
	{ Id = "PacerHatch", Name = "Pacer Hatch", Rarity = "Stock", BaseValue = 1200, IsBeginner = true,
		TopSpeed = 110, Acceleration = 7.0, Handling = 4, Braking = 5, Weight = 1200, DriftAbility = 4 },
	{ Id = "RookWagon", Name = "Rook Wagon", Rarity = "Stock", BaseValue = 1500, IsBeginner = true,
		TopSpeed = 110, Acceleration = 8.0, Handling = 4, Braking = 4, Weight = 1300, DriftAbility = 3 },
	{ Id = "VantaCoupe", Name = "Vanta Coupe", Rarity = "Street", BaseValue = 6000, IsBeginner = false,
		TopSpeed = 135, Acceleration = 5.5, Handling = 6, Braking = 6, Weight = 1350, DriftAbility = 6 },
	{ Id = "KestrelGT", Name = "Kestrel GT", Rarity = "Sport", BaseValue = 22000, IsBeginner = false,
		TopSpeed = 160, Acceleration = 4.5, Handling = 7, Braking = 7, Weight = 1400, DriftAbility = 6 },
	{ Id = "NyxSpectre", Name = "Nyx Spectre", Rarity = "Super", BaseValue = 60000, IsBeginner = false,
		TopSpeed = 185, Acceleration = 3.8, Handling = 8, Braking = 8, Weight = 1450, DriftAbility = 7 },
	{ Id = "Kurokami", Name = "Kurokami", Rarity = "Super", BaseValue = 80000, IsBeginner = false,
		TopSpeed = 195, Acceleration = 3.5, Handling = 8, Braking = 8, Weight = 1575, DriftAbility = 6 },
	{ Id = "AurexZenith", Name = "Aurex Zenith", Rarity = "Hyper", BaseValue = 180000, IsBeginner = false,
		TopSpeed = 210, Acceleration = 3.2, Handling = 9, Braking = 9, Weight = 1500, DriftAbility = 7 },
}

local CarCatalog = {}
for _, car in cars do
	car.ModelName = car.Id
	CarCatalog[car.Id] = car
end
return CarCatalog
