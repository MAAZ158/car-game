-- Makes the wet road materials WetAsphalt and WetPavement (WeatherController switches to them while it rains). Run once per
-- place in Studio EDIT mode; running it again replaces them, the first version's three steps too. Scripts in a running game
-- can't set these pictures, so they have to be in the place.
-- Roblox multiplies the picture by the part's own colour (roads: about 62 of 255), so the pictures are light: dark ones made
-- the road pitch black (owner, 2 Jan).
-- Pictures: Assets/Look/Rain (Road_Wet, Pave_Wet, Wet_Normal, Road_Gloss), uploaded to the account that owns the place.
--   return require(game.ServerStorage.Tools.MakeWetRoads:Clone())({ Road = "rbxassetid://..", Pave = .., Normal = .., Gloss = .. })
local MaterialService = game:GetService("MaterialService")
local TILE = 40 -- [TUNE] studs until the picture repeats

return function(ids: { [string]: string }): string
	for _, key in { "Road", "Pave", "Normal", "Gloss" } do
		assert(ids[key] and ids[key]:match("^rbxassetid://%d+$"), "id missing: " .. key)
	end
	for _, v in MaterialService:GetChildren() do
		if v:IsA("MaterialVariant") and v.Name:match("^Wet%d?%a+$") then
			v:Destroy()
		end
	end
	for material, color in { Asphalt = ids.Road, Pavement = ids.Pave } do
		local v = Instance.new("MaterialVariant")
		v.Name = "Wet" .. material
		v.BaseMaterial = (Enum.Material :: any)[material]
		v.ColorMap, v.NormalMap, v.RoughnessMap = color, ids.Normal, ids.Gloss
		v.StudsPerTile = TILE
		v.MaterialPattern = Enum.MaterialPattern.Organic -- turns and mixes the picture, so the puddles don't repeat
		v.Parent = MaterialService
	end
	return "made: WetAsphalt, WetPavement"
end
