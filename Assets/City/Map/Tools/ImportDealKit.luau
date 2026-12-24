--!nocheck
-- D1: fills ServerStorage.DealKit, the finished dealership models that BuildDealRoom copies. Run in EDIT mode in CarGame_MapV2 as the account
-- that owns the uploads (they are private). A rerun only adds the models that are missing (delete one from the kit to remake it). Values come from
-- each model's Export/studio.json on branch props. Same way as ImportShinKit.luau: 1 m = 1 stud in the FBX, front at -Z, pivot at the foot, and
-- every surface with the same pictures is a clone of one prototype (too many new ones at once stay untextured in the live game).
assert(game.PlaceId == 101347881120570, "ImportDealKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local IMAGES = { -- CeilingRing_Blossom: the pictures that came with the FBX; the ones uploaded by themselves stayed blank and opaque
	ArtWall_Picture = 97243737467031,
	ArtWall_Picture_Normal = 139274779676133,
	ArtWall_Picture_Rough = 78843093250145,
	Barn = 129507678444901, -- Barn, Harbour and Lodge: also the pictures that came with the FBX
	Barn_Normal = 70397615354819,
	Barn_Rough = 121069958261929,
	CeilingRing_Blossom = 111802033844371,
	CeilingRing_Blossom_Normal = 128788098946432,
	CeilingRing_Blossom_Rough = 110306567200936,
	CeilingRing_Cove = 94196488031137,
	CeilingRing_Cove_Normal = 139997314804501,
	CeilingRing_Cove_Rough = 87892689832684,
	Garage_Glass = 94379900085434, -- the garage's pictures, also the ones that came with the FBX
	Garage_Glass_Normal = 70992738861322,
	Garage_Glass_Rough = 91182626590368,
	Garage_Sheet = 70484901269439,
	Garage_Sheet_Metal = 111052637563549,
	Garage_Sheet_Normal = 139203100999214,
	Garage_Sheet_Rough = 109059911628360,
	Harbour = 129504010506646,
	Harbour_Normal = 78988181887543,
	Harbour_Rough = 106969781921815,
	Kirigaoka = 99305695074875, -- the Kirigaoka sheet, same pictures as in ImportKiriKit.luau
	Kirigaoka_Normal = 137610455886599,
	Kirigaoka_Rough = 123220771312633,
	Escalator_Glass = 112430340762677,
	Escalator_Glass_Normal = 140371850194105,
	Escalator_Glass_Rough = 136260208343396,
	LightPanel = 73113451840699,
	LightPanel_Emissive = 128917794365179,
	LightPanel_Metal = 74993966553663,
	LightPanel_Normal = 81123791345245,
	LightPanel_Rough = 108049456189911,
	Lodge = 108418711059130,
	Lodge_Normal = 123536127014539,
	Lodge_Rough = 79888124184516,
	Lounge_Fabric = 86164363300519,
	Lounge_Fabric_Normal = 114773912080977,
	Lounge_Fabric_Rough = 132132039484104,
	Sheet = 101573162663994,
	Sheet_Metal = 95166272590698,
	Sheet_Normal = 73196233237631,
	Sheet_Rough = 130350859432194,
	Shinbaya = 94210476574121, -- the Shinbaya sheet, same pictures as in ImportShinKit.luau
	Shinbaya_Normal = 109644047633490,
	Shinbaya_Rough = 82036930257884,
	Statue = 119304215225405,
	Statue_Normal = 85138211754886,
	Statue_Rough = 71708658602769,
}
local WHITE, WARM = Color3.new(1, 1, 1), Color3.fromRGB(255, 199, 117)
local PANEL_GLOW, PANEL_TINT = 1, Color3.fromRGB(255, 214, 158)
local TEAL, RUG = Color3.fromRGB(33, 79, 79), Color3.fromRGB(194, 176, 156) -- the cognac sofas get their tint from BuildDealRoom
-- colour = plain part without pictures. fit = CollisionFidelity of a solid part (without it the part doesn't collide), map = pictures, neon = colour of a glowing part, light = { range, brightness, colour (else the neon's) }, ghost = rays pass through it
local function glow(range: number, brightness: number)
	return { neon = WARM, light = { range, brightness } }
end
local DECOR, HULL = { map = "Sheet" }, { map = "Sheet", fit = "Hull" }
local GARAGE = { map = "Garage_Sheet", ghost = true }
local PANEL = { map = "LightPanel", fit = "Box" }
local SOFA = { map = "Lounge_Fabric", fit = "Hull", tint = TEAL }
local BOARD = { colour = Color3.fromRGB(19, 17, 16) } -- the blank sign
local function lamps(id: number, map: string, light: Color3?) -- a dealership outside with lamps: ground floor, upper floor or roof. The builder lights them
	return {
		id = id,
		Body = { map = map, fit = "PreciseConvexDecomposition" },
		Trim = { map = map },
		Sign = if map == "Kirigaoka" then BOARD else { colour = Color3.fromRGB(13, 13, 14) },
		Lamps = { neon = light or Color3.fromRGB(255, 204, 128) },
		Cover = { map = map },
	}
end
local MARBLE, ORANGE = Color3.fromRGB(255, 237, 209), Color3.fromRGB(255, 148, 51)
local function city(id: number) -- Neon_A stays white here, the builder colours the lines (warm white 255, 190, 110)
	return {
		id = id,
		Body = { map = "Sheet", fit = "PreciseConvexDecomposition", tint = MARBLE },
		Trim = { map = "Sheet", tint = MARBLE },
		Sign = BOARD,
		Neon_A = { neon = WHITE },
	}
end
local function neon(id: number) -- the same three pieces for Shinbaya. BuildDealRoom colours the lines
	return {
		id = id,
		Body = { map = "Shinbaya", fit = "PreciseConvexDecomposition" },
		Trim = { map = "Shinbaya" },
		Sign = BOARD,
		Neon_A = { neon = WHITE },
		Neon_B = { neon = WHITE },
	}
end
local function escalator(id: number)
	return { id = id, Side_L = HULL, Side_R = HULL, Under = DECOR, Glass = { map = "Escalator_Glass", clear = true }, Gold = { neon = Color3.fromRGB(255, 189, 76) } }
end
local MODELS = {
	Deal_Ext_Neon_V1 = neon(119415512208314),
	Deal_Ext_Neon_V2 = neon(87687350063639),
	Deal_Ext_Neon_V3 = neon(101583460105368),
	Deal_Ext_Japanese_V1 = lamps(127450904234642, "Kirigaoka"),
	Deal_Ext_Japanese_V2 = lamps(137406276824891, "Kirigaoka"),
	Deal_Ext_Japanese_V3 = lamps(75319737107236, "Kirigaoka"),
	Deal_Ext_Lodge_V1 = lamps(72513174197086, "Lodge"),
	Deal_Ext_Lodge_V2 = lamps(85076185794478, "Lodge"),
	Deal_Ext_Lodge_V3 = lamps(82712369448706, "Lodge"),
	Deal_Ext_Barn_V1 = lamps(140407627563493, "Barn"),
	Deal_Ext_Barn_V2 = lamps(80886692074350, "Barn"),
	Deal_Ext_Barn_V3 = lamps(101208619583420, "Barn"),
	Deal_Ext_Harbour_V1 = lamps(105603171245108, "Harbour", ORANGE),
	Deal_Ext_Harbour_V2 = lamps(82331423835351, "Harbour", ORANGE),
	Deal_Ext_Harbour_V3 = lamps(108699594813323, "Harbour", ORANGE),
	Deal_Ext_City_V1 = city(101100339278825),
	Deal_Ext_City_V2 = city(99295915654597),
	Deal_Ext_City_V3 = city(73389421101977),
	Deal_Reception = { id = 93461820386219, Body = { map = "Sheet", fit = "PreciseConvexDecomposition" }, Light = glow(14, 0.7) },
	Deal_ArtWall = { id = 109953131508722, Body = { map = "Sheet", fit = "Box" }, Picture = { map = "ArtWall_Picture" }, Light = glow(14, 0.6) },
	Deal_Platform_V1 = { id = 94752949909733, Slab = HULL, Bronze = DECOR, Light = glow(16, 0.6) },
	Deal_Escalator_V1 = escalator(134229312139393),
	Deal_Escalator_V2 = escalator(96983861431312), -- rise 14, for the upper floors
	Deal_LightPanel_V1 = { id = 135752021375668, Panel = PANEL },
	Deal_LightPanel_V2 = { id = 76212261285159, Panel = PANEL },
	Deal_Garage = {
		id = 119767886817728,
		Body = { map = "Garage_Sheet", fit = "PreciseConvexDecomposition" },
		Bench = { map = "Garage_Sheet", fit = "Box" },
		Glass = { map = "Garage_Glass", fit = "Box", clear = true, colour = Color3.fromRGB(219, 209, 194) },
		Interior = GARAGE,
		Metal = GARAGE,
		Details = GARAGE,
		Lamps = { neon = Color3.fromRGB(200, 120, 70), light = { 26, 0.5, Color3.fromRGB(255, 196, 128) }, ghost = true },
	},
	Deal_Lounge = { id = 121706475531561, Sofa_A = SOFA, Sofa_B = SOFA, Table = HULL, Rug = { map = "Lounge_Fabric", tint = RUG }, Details = DECOR },
	Deal_CeilingRing = { id = 95431918815926, Rim = DECOR, Cove = { map = "CeilingRing_Cove" }, Light = glow(18, 0.8), Blossom = { map = "CeilingRing_Blossom", clear = true } },
	Deal_Statue = { id = 140021850322682, Base = { map = "Statue", fit = "Box" }, Statue = { map = "Statue" } },
}

local function url(name: string): string
	return "rbxassetid://" .. assert(IMAGES[name], name)
end
local kit = store:FindFirstChild("DealKit") or Instance.new("Folder")
kit.Name, kit.Parent = "DealKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do -- a rerun clones the finished surfaces
	if s:IsA("SurfaceAppearance") then
		prototypes[s.ColorMap] = prototypes[s.ColorMap] or s
	end
end
local function appearance(p: MeshPart, d)
	local s = prototypes[url(d.map)]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(d.map), url(d.map .. "_Normal"), url(d.map .. "_Rough")
		if IMAGES[d.map .. "_Metal"] then
			s.MetalnessMap = url(d.map .. "_Metal")
		end
		if IMAGES[d.map .. "_Emissive"] then
			s.EmissiveMaskContent, s.EmissiveStrength, s.EmissiveTint = Content.fromUri(url(d.map .. "_Emissive")), PANEL_GLOW, PANEL_TINT
		end
		if d.clear then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		prototypes[url(d.map)] = s
	end
	s.Color, s.Parent = d.tint or WHITE, p
end

local report = {}
for name, def in MODELS do
	if kit:FindFirstChild(name) then
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	local count, want = 0, -1 -- id is no part
	for _ in def do
		want += 1
	end
	for _, raw in game:GetObjects("rbxassetid://" .. def.id)[1]:GetChildren() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local d = assert(def[raw.Name], name .. " has an unexpected part " .. raw.Name)
		count += 1
		-- CollisionFidelity can't be changed on an existing MeshPart (it is ignored without an error), so the part is made anew
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity[d.fit or "Box"] })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.DoubleSided = true, false, d.fit ~= nil, d.clear == true
		p.CanQuery = not d.ghost
		p.Material, p.Color = if d.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, d.neon or d.colour or WHITE
		if d.map then
			appearance(p, d)
		end
		p.Parent = m
	end
	assert(count == want, name .. ": " .. count .. " parts of " .. want)
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	for part, d in def do -- after the scaling, which would change the range too
		if part ~= "id" and d.light then
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows, l.Parent = d.light[3] or d.neon, d.light[1], d.light[2], false, m[part]
		end
	end
	m.Parent = kit
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2))
end
table.sort(report)
return "ImportDealKit, added (W x D x H):\n" .. table.concat(report, "\n")
