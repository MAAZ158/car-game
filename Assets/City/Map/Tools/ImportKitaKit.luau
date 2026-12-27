--!nocheck
-- Fills ServerStorage.KitaKit, the models of Kita. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Name>/Export, 1 m = 1 stud, front at -Z, pivot at the foot. *_Palette pictures are not needed.
-- Step 1 needs only these three; the eleven buildings come into this file with step 2.
assert(game.PlaceId == 101347881120570, "ImportKitaKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local WHITE = Color3.new(1, 1, 1)
local IMAGES = {
	-- Kita_TunnelGate/Export
	Kita_TunnelGate_Colours = 119467043558378,
	Kita_TunnelGate_Colours_Normal = 109284443983464,
	Kita_TunnelGate_Colours_Rough = 95276187374468,
	Kita_TunnelGate_Colours_Metal = 110662772517793,
	-- Kita_LanternPost/Export
	Kita_LanternPost_Colours = 121158346736033,
	Kita_LanternPost_Colours_Normal = 82527395862646,
	Kita_LanternPost_Colours_Rough = 87494700737287,
	Kita_LanternPost_Colours_Metal = 111303098357699,
	-- Kita_RedBridge/Export
	Kita_RedBridge_Colours = 115524305977430,
	Kita_RedBridge_Colours_Normal = 121761426113043,
	Kita_RedBridge_Colours_Rough = 74539367159965,
	Kita_RedBridge_Colours_Metal = 132553047852953,
}
local BOX, PRECISE = Enum.CollisionFidelity.Box, Enum.CollisionFidelity.PreciseConvexDecomposition
local MODELS = { -- file name on branch props = name in the kit; ghost = parts without collision
	Kita_TunnelGate = { id = 122885827839767, fit = BOX, sheet = "Kita_TunnelGate_Colours", ghost = { Top = true } },
	Kita_LanternPost = { id = 90989061720358, fit = BOX, sheet = "Kita_LanternPost_Colours" },
	Kita_RedBridge = { id = 136806086187751, fit = PRECISE, sheet = "Kita_RedBridge_Colours" },
}
local NEON = { Lamps = Color3.fromRGB(255, 190, 110) }

local kit = store:FindFirstChild("KitaKit") or Instance.new("Folder")
kit.Name, kit.Parent = "KitaKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name)
	local id = IMAGES[name]
	assert(id and id > 0, "ImportKitaKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p, map) -- surfaces with the same pictures are clones of one prototype (rate limit, see ImportShinKit)
	local s = prototypes[map]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = map
		s.ColorMap, s.NormalMap, s.RoughnessMap, s.MetalnessMap = url(map), url(map .. "_Normal"), url(map .. "_Rough"), url(map .. "_Metal")
		prototypes[map] = s
	end
	s.Parent = p
end
local report, waiting = {}, {}
for name, d in MODELS do
	if kit:FindFirstChild(name) then
		continue
	elseif d.id == 0 then
		table.insert(waiting, name)
		continue
	end
	local m, count = Instance.new("Model"), 0
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. d.id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local neon = NEON[raw.Name]
		local map = if neon then nil else d.sheet
		count += 1
		local solid = not neon and not (d.ghost and d.ghost[raw.Name])
		local fit = if solid then d.fit else BOX
		-- Automatic: far away Roblox shows fewer triangles by itself
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = fit, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, solid, solid, not neon
		if neon then
			p.Material, p.Color = Enum.Material.Neon, neon
		else
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, WHITE, false
			appearance(p, map)
		end
		p.Parent = m
	end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f, %d parts"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2, count))
end
table.sort(report)
table.sort(waiting)
return "ImportKitaKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ")
