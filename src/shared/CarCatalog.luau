-- Placeholder cars with fictional brands only (design doc section 3). ModelName = model in ReplicatedStorage.CarModels.
-- TopSpeed in studs/s (map size is based on these), Weight in kg (A-Chassis Tune.Weight).
local cars = {
	{ Id = "BoltMini", Name = "Bolt Mini", Rarity = "Stock", BaseValue = 800, IsBeginner = true, TopSpeed = 110, Weight = 1150 },
	{ Id = "PacerHatch", Name = "Pacer Hatch", Rarity = "Stock", BaseValue = 1200, IsBeginner = true, TopSpeed = 110, Weight = 1200 },
	{ Id = "RookWagon", Name = "Rook Wagon", Rarity = "Stock", BaseValue = 1500, IsBeginner = true, TopSpeed = 110, Weight = 1300 },
	{ Id = "VantaCoupe", Name = "Vanta Coupe", Rarity = "Street", BaseValue = 6000, IsBeginner = false, TopSpeed = 135, Weight = 1350 },
	{ Id = "KestrelGT", Name = "Kestrel GT", Rarity = "Sport", BaseValue = 22000, IsBeginner = false, TopSpeed = 160, Weight = 1400 },
	{ Id = "NyxSpectre", Name = "Nyx Spectre", Rarity = "Super", BaseValue = 60000, IsBeginner = false, TopSpeed = 185, Weight = 1450 },
	{ Id = "AurexZenith", Name = "Aurex Zenith", Rarity = "Hyper", BaseValue = 180000, IsBeginner = false, TopSpeed = 210, Weight = 1500 },
}

local CarCatalog = {}
for _, car in cars do
	car.ModelName = car.Id
	CarCatalog[car.Id] = car
end
return CarCatalog
