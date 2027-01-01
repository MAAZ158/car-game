-- Makes the wet road materials (WeatherController switches to them while it rains). Run once per place in Studio EDIT mode;
-- running it again replaces them. Scripts in a running game can't set these pictures, so they have to be in the place.
-- Pictures: Assets/Look/Rain, uploaded to the account that owns the place. Needs all six ids.
--   local t = game.ServerStorage.Tools.MakeWetRoads:Clone(); return require(t)({ Asphalt = "rbxassetid://..", Stone = .., Normal = .., Rough1 = .., Rough2 = .., Rough3 = .. })
local MaterialService = game:GetService("MaterialService")
local TILE = 40 -- [TUNE] studs until the picture repeats

return function(ids: { [string]: string }): string
	for _, key in { "Asphalt", "Stone", "Normal", "Rough1", "Rough2", "Rough3" } do
		assert(ids[key] and ids[key]:match("^rbxassetid://%d+$"), "id missing: " .. key)
	end
	local made = {}
	for material, color in { Asphalt = ids.Asphalt, Pavement = ids.Stone } do
		for step = 1, 3 do
			local name = "Wet" .. step .. material
			local old = MaterialService:FindFirstChild(name)
			if old then
				old:Destroy()
			end
			local v = Instance.new("MaterialVariant")
			v.Name = name
			v.BaseMaterial = (Enum.Material :: any)[material]
			v.ColorMap, v.NormalMap, v.RoughnessMap = color, ids.Normal, ids["Rough" .. step]
			v.StudsPerTile = TILE
			v.MaterialPattern = Enum.MaterialPattern.Organic -- turns and mixes the picture, so the puddles don't repeat
			v.Parent = MaterialService
			table.insert(made, name)
		end
	end
	table.sort(made)
	return "made: " .. table.concat(made, ", ")
end
