--!nocheck
-- Yuhi Beach: rocks, black pines, torii, waves and their pictures. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Safe to run again, and needed again after
-- every SlimMountains (that one makes TreeKit new). Files: branch props, Assets/Props/Coast_Kit/Export.
-- Rocks, torii, driftwood, grass -> ServerStorage.CoastKit. Waves, gull -> ReplicatedStorage.BeachKit (only on the players' screens). Pines -> ReplicatedStorage.TreeKit, where
-- MountainTrees finds them: it makes the near trees for the beach, too.
assert(game.PlaceId == 101347881120570, "ImportCoastKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODELS = { -- .fbx
	Coast_Cliff_V1 = 87289566191372, Coast_Cliff_V2 = 123205083799034, Coast_Stack_V1 = 130204555384288, Coast_Stack_V2 = 78197404078540, Coast_Boulder_V1 = 129314875030179, Coast_Boulder_V2 = 123091550474760, Coast_Slab_V1 = 80729131417066,
	Coast_Pine_V1 = 110377187922506, Coast_Pine_V1_LOD = 117584149089893, Coast_Pine_V2 = 96072139214234, Coast_Pine_V2_LOD = 93869420977970, Coast_Pine_V3 = 73649912901393, Coast_Pine_V3_LOD = 137024887028374,
	Coast_Pine_V1_Far_A = 81051928342781, Coast_Pine_V1_Far_B = 84834381080648, Coast_Pine_V2_Far_A = 70789937431086, Coast_Pine_V2_Far_B = 98490365442534, Coast_Pine_V3_Far_A = 98422968034888, Coast_Pine_V3_Far_B = 133035580361046,
	Coast_Torii = 120651580550434, Driftwood_V1 = 71998573531872, Driftwood_V2 = 133689426319935, Beach_Grass = 93090971071701, Gull = 71278358973769,
	Wave_Ridge_A = 122194340500200, Wave_Ridge_B = 132908412842571, Wave_Sheet_A = 81603043801271, Wave_Sheet_B = 124592163259994,
}
-- Coast_Leaf_Rough.png was blocked by Roblox's review and every surface with it stayed grey: its id here is Matt_75's (Forest_Far), nearly the same grey
local PICTURES = { -- .png; the ids of the images, not of the decals an upload returns (a decal's id shows nothing in a SurfaceAppearance)
	Coast_Rock = 139846751860460, Coast_Rock_Normal = 97361591971514, Coast_Rock_Rough = 107844110165720, Coast_Rock_Wet = 127964081196685, Coast_Rock_Wet_Rough = 81360009201244,
	Coast_Bark = 88160012594474, Coast_Bark_Normal = 124884826579382, Coast_Needles = 123784175763096, Coast_Leaf_Rough = 125772314882694, Coast_Pine_Far = 89700606464293, Beach_Grass = 91478718295398,
	Coast_Red = 100322671934722, Coast_Red_Rough = 91996001972275, Coast_Dark = 89515159743539,
	Foam_Swash = 72646132174730, Foam_Crest = 119307845878413, Foam_Old = 122171996151792, Coast_Caustic = 103461090355993, Sand_Track = 84540389722615, Sand_Foot = 81084490224646,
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
			RenderFidelity = if raw.Name == "Grass" or raw.Name == "Card" then Enum.RenderFidelity.Precise else Enum.RenderFidelity.Automatic, -- simplified, the flat sheets turn into pale boxes far away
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
