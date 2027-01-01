--!nocheck
-- Yuhi Beach: rocks, black pines, torii, waves and their pictures. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Safe to run again, and needed again after
-- every SlimMountains (that one makes TreeKit new). Files: branch props, Assets/Props/Coast_Kit/Export.
-- Rocks, torii, driftwood, grass -> ServerStorage.CoastKit. Waves, gull -> ReplicatedStorage.BeachKit (only on the players' screens). Pines -> ReplicatedStorage.TreeKit, where
-- MountainTrees finds them: it makes the near trees for the beach, too.
assert(game.PlaceId == 101347881120570, "ImportCoastKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODELS = { -- .fbx
	Coast_Cliff_V1 = 0, Coast_Cliff_V2 = 0, Coast_Stack_V1 = 0, Coast_Stack_V2 = 0, Coast_Boulder_V1 = 0, Coast_Boulder_V2 = 0, Coast_Slab_V1 = 0,
	Coast_Pine_V1 = 0, Coast_Pine_V1_LOD = 0, Coast_Pine_V2 = 0, Coast_Pine_V2_LOD = 0, Coast_Pine_V3 = 0, Coast_Pine_V3_LOD = 0,
	Coast_Pine_V1_Far_A = 0, Coast_Pine_V1_Far_B = 0, Coast_Pine_V2_Far_A = 0, Coast_Pine_V2_Far_B = 0, Coast_Pine_V3_Far_A = 0, Coast_Pine_V3_Far_B = 0,
	Coast_Torii = 0, Driftwood_V1 = 0, Driftwood_V2 = 0, Beach_Grass = 0, Gull = 0,
	Wave_Ridge_A = 0, Wave_Ridge_B = 0, Wave_Sheet_A = 0, Wave_Sheet_B = 0,
}
local PICTURES = { -- .png
	Coast_Rock = 0, Coast_Rock_Normal = 0, Coast_Rock_Rough = 0, Coast_Rock_Wet = 0, Coast_Rock_Wet_Rough = 0,
	Coast_Bark = 0, Coast_Bark_Normal = 0, Coast_Needles = 0, Coast_Leaf_Rough = 0, Coast_Pine_Far = 0, Beach_Grass = 0,
	Coast_Red = 0, Coast_Red_Rough = 0, Coast_Dark = 0,
	Foam_Swash = 0, Foam_Crest = 0, Foam_Old = 0, Coast_Caustic = 0, Sand_Track = 0, Sand_Foot = 0,
}
for _, list in { MODELS, PICTURES } do
	for name, id in list do
		assert(id > 0, "ImportCoastKit: fill in the id of " .. name)
	end
end
local store, RS, Assets = game:GetService("ServerStorage"), game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local M, rgb, white = Enum.Material, Color3.fromRGB, Color3.new(1, 1, 1)
local tree = assert(RS:FindFirstChild("TreeKit"), "ImportCoastKit: no TreeKit (SlimMountains)")
local function folder(name, parent)
	local f = parent:FindFirstChild(name) or Instance.new("Folder")
	f.Name, f.Parent = name, parent
	return f
end
local kit, waves = folder("CoastKit", store), folder("BeachKit", RS)
local LOOKS = { -- by the part's name: colour, normal, roughness, see-through?, tint
	Body = { "Coast_Rock", "Coast_Rock_Normal", "Coast_Rock_Rough" },
	Foot = { "Coast_Rock_Wet", "Coast_Rock_Normal", "Coast_Rock_Wet_Rough" },
	Trunk = { "Coast_Bark", "Coast_Bark_Normal", "Coast_Leaf_Rough" },
	Needles = { "Coast_Needles", nil, "Coast_Leaf_Rough", true, rgb(255, 255, 255) },
	Card = { "Coast_Pine_Far", nil, "Coast_Leaf_Rough", true },
	Grass = { "Beach_Grass", nil, "Coast_Leaf_Rough", true },
	Red = { "Coast_Red", nil, "Coast_Red_Rough" },
	Dark = { "Coast_Dark", nil, "Coast_Leaf_Rough" },
}
local function link(name)
	return "rbxassetid://" .. PICTURES[name]
end
local report = {}
for name, id in MODELS do
	local pine, wave = name:find("Coast_Pine") == 1, name:find("Wave_") == 1 or name == "Gull"
	local home = if pine then tree elseif wave then waves else kit
	if home:FindFirstChild(name) then
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	local count = 0
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local rock = raw.Name == "Body" and name:find("Coast_") == 1
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), {
			CollisionFidelity = if rock or raw.Name == "Foot" then Enum.CollisionFidelity.PreciseConvexDecomposition elseif name == "Coast_Torii" then Enum.CollisionFidelity.PreciseConvexDecomposition else Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Automatic,
		})
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.Color, p.Material = true, false, white, M.SmoothPlastic
		local solid = rock or raw.Name == "Foot" or name == "Coast_Torii"
		p.CanCollide, p.CanQuery, p.CastShadow = solid, solid, not wave and raw.Name ~= "Card" and raw.Name ~= "Grass"
		local look = if wave then nil elseif name:find("Driftwood") == 1 then LOOKS.Trunk else LOOKS[raw.Name]
		if look then
			local s = Instance.new("SurfaceAppearance")
			s.ColorMap, s.RoughnessMap = link(look[1]), link(look[3])
			if look[2] then
				s.NormalMap = link(look[2])
			end
			s.AlphaMode, s.Color = if look[4] then Enum.AlphaMode.Transparency else Enum.AlphaMode.Overlay, if name:find("Driftwood") == 1 then rgb(255, 240, 222) else look[5] or white
			s.Parent = p
			p.DoubleSided = look[4] == true
		elseif name == "Gull" then
			p.Color = if raw.Name == "Body" then rgb(240, 240, 236) else rgb(206, 210, 212)
			p.DoubleSided = true
		end
		p.Parent = m
		count += 1
	end
	assert(count > 0, "ImportCoastKit: nothing in " .. name)
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	if name:find("_Far_") then
		m:SetAttribute("Kind", name:sub(1, 13))
		m:SetAttribute("Facing", true)
	end
	local _, size = m:GetBoundingBox()
	m.Parent = home
	table.insert(report, ("%s %d parts %.0f x %.0f x %.0f"):format(name, count, size.X, size.Y, size.Z))
end
for name in PICTURES do
	waves:SetAttribute(name, link(name))
end
table.sort(report)
local msg = "ImportCoastKit: " .. #report .. " new: " .. table.concat(report, "; ")
print(msg)
return msg
