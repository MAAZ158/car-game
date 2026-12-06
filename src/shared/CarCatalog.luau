-- Placeholder cars with fictional brands only (design doc section 3). ModelName = model in ReplicatedStorage.CarModels (Phase 1).
local cars = {
	{ Id = "BoltMini", Name = "Bolt Mini", Rarity = "Stock", BaseValue = 800, IsBeginner = true },
	{ Id = "PacerHatch", Name = "Pacer Hatch", Rarity = "Stock", BaseValue = 1200, IsBeginner = true },
	{ Id = "RookWagon", Name = "Rook Wagon", Rarity = "Stock", BaseValue = 1500, IsBeginner = true },
	{ Id = "VantaCoupe", Name = "Vanta Coupe", Rarity = "Street", BaseValue = 6000, IsBeginner = false },
	{ Id = "KestrelGT", Name = "Kestrel GT", Rarity = "Sport", BaseValue = 22000, IsBeginner = false },
	{ Id = "NyxSpectre", Name = "Nyx Spectre", Rarity = "Super", BaseValue = 60000, IsBeginner = false },
	{ Id = "AurexZenith", Name = "Aurex Zenith", Rarity = "Hyper", BaseValue = 180000, IsBeginner = false },
}

local CarCatalog = {}
for _, car in cars do
	car.ModelName = car.Id
	CarCatalog[car.Id] = car
end
return CarCatalog
