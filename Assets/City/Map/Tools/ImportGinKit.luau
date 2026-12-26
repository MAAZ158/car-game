--!nocheck
-- G1: fills ServerStorage.GinKit, the premium buildings of Ginmon. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Name>/Export, 1 m = 1 stud, front at -Z, pivot at the foot. The pictures are the same for all: upload once.
assert(game.PlaceId == 101347881120570, "ImportGinKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local GLOW = { Gin_Sheet = 0.7, Room_Sheet = 0.7, LightPanel = 1 } -- by day and night the same
local TINT = Color3.fromRGB(255, 214, 158)
local IMAGES = {
	Gin_Sheet = 93209202394186, -- all ten from Gin_Salon/Export
	Gin_Sheet_Normal = 113676142822444,
	Gin_Sheet_Rough = 101846125652936,
	Gin_Sheet_Metal = 87391389533470,
	Gin_Sheet_Emissive = 95727535443158,
	Room_Sheet = 74388306608705,
	Room_Sheet_Normal = 139904433271296,
	Room_Sheet_Rough = 114061933087738,
	Room_Sheet_Metal = 85822822180054,
	Room_Sheet_Emissive = 83389629285006,
	-- the street models, each from its own Export folder
	Gin_Arcade_Colours = 140491635775804,
	Gin_Arcade_Colours_Normal = 95732499606570,
	Gin_Arcade_Colours_Rough = 120519004321697,
	Gin_Arcade_Colours_Metal = 121201980315696,
	Gin_Arcade_Glass = 95251587248793,
	Gin_Arcade_Glass_Normal = 101759268886076,
	Gin_Arcade_Glass_Rough = 106730784101504,
	Gin_Tree_Colours = 73242980291244,
	Gin_Tree_Colours_Normal = 127584341916968,
	Gin_Tree_Colours_Rough = 118358768285448,
	Gin_Tree_Colours_Metal = 133573271420947,
	Gin_Tree_Leaves = 117330639629279,
	Gin_Tree_Leaves_Normal = 122747593545108,
	Gin_Tree_Leaves_Rough = 120409545766167,
	Gin_Lamp_Colours = 118099467974657,
	Gin_Lamp_Colours_Normal = 137662931381930,
	Gin_Lamp_Colours_Rough = 121593965887338,
	Gin_Lamp_Colours_Metal = 98985884758954,
	Gin_Fountain_Colours = 99334484869702,
	Gin_Fountain_Colours_Normal = 125663755385236,
	Gin_Fountain_Colours_Rough = 134311666445159,
	Gin_Fountain_Colours_Metal = 105940275869538,
	LightPanel = 73113451840699, -- as in ImportDealKit
	LightPanel_Normal = 81123791345245,
	LightPanel_Rough = 108049456189911,
	LightPanel_Metal = 74993966553663,
	LightPanel_Emissive = 128917794365179,
}
local MODELS = { -- file name on branch props = name in the kit
	Gin_Boutique_V1 = 76177077822154,
	Gin_Boutique_V2 = 100690646582444,
	Gin_Cafe = 133077506414665,
	Gin_Cafe_B = 128755500914427,
	Gin_Clock = 106351057989724,
	Gin_Department = 134260048186494,
	Gin_Flagship_V1 = 89754916804750,
	Gin_Flagship_V2 = 135783713778602,
	Gin_Hotel = 99391992223782,
	Gin_PanelTower = 100250815380219,
	Gin_PanelTower_B = 111355901526626,
	Gin_Salon_V1 = 123242988177993,
	Gin_Salon_V2 = 117459820676030,
	Gin_Theatre = 106051551767376,
	Gin_Townhouse_V1 = 86482040085248,
	Gin_Townhouse_V2 = 134759947293707,
	Gin_Townhouse_B_V1 = 101704002294954,
	Gin_Townhouse_B_V2 = 102351833922191,
	Gin_Arcade_V1 = 97004289385728,
	Gin_Arcade_V2 = 95119119685348,
	Gin_Fountain = 134676079138003,
	Gin_Lamp = 71191247801232,
	Gin_Tree = 110443798408282,
}
local PRECISE = { Gin_Theatre = true } -- players walk up its steps
-- Street models: part = { picture, collision, colour }; no picture = neon
local PRECISE_, HULL = Enum.CollisionFidelity.PreciseConvexDecomposition, Enum.CollisionFidelity.Hull
local BRONZE = { "Gin_Arcade_Colours" }
local SPECIAL = {
	Gin_Arcade = { Column_L = { "Gin_Arcade_Colours", PRECISE_ }, Column_R = { "Gin_Arcade_Colours", PRECISE_ }, Body = BRONZE, Glass = { "Gin_Arcade_Glass" }, Lamps = {}, Ring = {} },
	Gin_Tree = { Body = { "Gin_Tree_Colours", PRECISE_ }, Leaves = { "Gin_Tree_Leaves", nil, Color3.fromRGB(255, 204, 51) }, Lamps = {}, Glow = { nil, nil, Color3.fromRGB(115, 69, 41) } },
	Gin_Lamp = { Body = { "Gin_Lamp_Colours", PRECISE_ }, Lamps = {} },
	Gin_Fountain = { Body = { "Gin_Fountain_Colours", HULL }, Lamps = {}, BowlLamp = {} },
}
local CLEAR = { Gin_Arcade_Glass = true, Gin_Tree_Leaves = true }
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
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(map), url(map .. "_Normal"), url(map .. "_Rough")
		if IMAGES[map .. "_Metal"] then
			s.MetalnessMap = url(map .. "_Metal")
		end
		if GLOW[map] then
			s.EmissiveMaskContent, s.EmissiveStrength, s.EmissiveTint = Content.fromUri(url(map .. "_Emissive")), GLOW[map], TINT
		end
		if CLEAR[map] then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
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
	local special
	for k, v in SPECIAL do
		if name:sub(1, #k) == k then
			special = v
		end
	end
	local m, count = Instance.new("Model"), 0
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local d = special and special[raw.Name]
		assert(d or not special and (MAPS[raw.Name] or raw.Name == "Trim_Light"), name .. " has an unexpected part " .. raw.Name)
		count += 1
		local body = if d then d[2] ~= nil else raw.Name == "Body" -- has collision
		local map = if d then d[1] else MAPS[raw.Name]
		local fit = if d and d[2] then d[2] elseif body and PRECISE[name] then Enum.CollisionFidelity.PreciseConvexDecomposition else Enum.CollisionFidelity.Box
		-- Automatic: far away Roblox shows fewer triangles by itself
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = fit, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, body, body, body
		if map then
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, d and d[3] or Color3.new(1, 1, 1), CLEAR[map] == true
			appearance(p, map)
		else
			p.Material, p.Color = Enum.Material.Neon, d and d[3] or Color3.fromRGB(200, 120, 70)
		end
		p.Parent = m
	end
	local ring = m:FindFirstChild("Ring")
	if ring then -- Gin_Arcade_V1 comes in 5.29 m too far back; the ring lamp hangs in the middle of the piece
		local off = ring.Position * Vector3.new(1, 0, 1)
		for _, p in m:GetChildren() do
			p.Position -= off
		end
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
