--!nocheck
-- G1: fills ServerStorage.GinKit, the premium buildings of Ginmon. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Name>/Export, 1 m = 1 stud, front at -Z, pivot at the foot. The pictures are the same for all: upload once.
assert(game.PlaceId == 101347881120570, "ImportGinKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local GLOW = { Gin_Sheet = 0.7, Room_Sheet = 0.7, LightPanel = 1 } -- by day and night the same
local TINT = Color3.fromRGB(255, 214, 158)
local IMAGES = {
	Gin_Sheet = 0, -- all ten from Gin_Salon/Export
	Gin_Sheet_Normal = 0,
	Gin_Sheet_Rough = 0,
	Gin_Sheet_Metal = 0,
	Gin_Sheet_Emissive = 0,
	Room_Sheet = 0,
	Room_Sheet_Normal = 0,
	Room_Sheet_Rough = 0,
	Room_Sheet_Metal = 0,
	Room_Sheet_Emissive = 0,
	LightPanel = 73113451840699, -- as in ImportDealKit
	LightPanel_Normal = 81123791345245,
	LightPanel_Rough = 108049456189911,
	LightPanel_Metal = 74993966553663,
	LightPanel_Emissive = 128917794365179,
}
local MODELS = { -- file name on branch props = name in the kit
	Gin_Boutique_V1 = 0,
	Gin_Boutique_V2 = 0,
	Gin_Clock = 0,
	Gin_Department = 0,
	Gin_Flagship_V1 = 0,
	Gin_Flagship_V2 = 0,
	Gin_Hotel = 0,
	Gin_PanelTower = 0,
	Gin_PanelTower_B = 0,
	Gin_Salon_V1 = 0,
	Gin_Salon_V2 = 0,
	Gin_Theatre = 0,
	Gin_Townhouse_V1 = 0,
	Gin_Townhouse_V2 = 0,
	Gin_Townhouse_B_V1 = 0,
	Gin_Townhouse_B_V2 = 0,
}
local PRECISE = { Gin_Theatre = true } -- players walk up its steps
local MAPS = { Body = "Gin_Sheet", Panels = "LightPanel", Rooms = "Room_Sheet" }

local kit = store:FindFirstChild("GinKit") or Instance.new("Folder")
kit.Name, kit.Parent = "GinKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name: string): string
	local id = IMAGES[name]
	assert(id and id > 0, "ImportGinKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p: MeshPart, map: string) -- surfaces with the same pictures are clones of one prototype (rate limit, see ImportShinKit)
	local s = prototypes[map]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = map
		s.ColorMap, s.NormalMap, s.RoughnessMap, s.MetalnessMap = url(map), url(map .. "_Normal"), url(map .. "_Rough"), url(map .. "_Metal")
		s.EmissiveMaskContent, s.EmissiveStrength, s.EmissiveTint = Content.fromUri(url(map .. "_Emissive")), GLOW[map], TINT
		prototypes[map] = s
	end
	s.Parent = p
end
local report, waiting = {}, {}
for name, id in MODELS do
	if kit:FindFirstChild(name) then
		continue
	elseif id == 0 then
		table.insert(waiting, name)
		continue
	end
	local m, count = Instance.new("Model"), 0
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		assert(MAPS[raw.Name] or raw.Name == "Trim_Light", name .. " has an unexpected part " .. raw.Name)
		count += 1
		local body = raw.Name == "Body"
		local fit = if body and PRECISE[name] then Enum.CollisionFidelity.PreciseConvexDecomposition else Enum.CollisionFidelity.Box
		-- Automatic: far away Roblox shows fewer triangles by itself
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = fit, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, body, body, body
		if MAPS[raw.Name] then
			p.Material, p.Color = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1)
			appearance(p, MAPS[raw.Name])
		else
			p.Material, p.Color = Enum.Material.Neon, Color3.fromRGB(200, 120, 70)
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
return "ImportGinKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ")
