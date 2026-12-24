--!nocheck
-- N2: fills ServerStorage.CityKit, the finished models for the lanes, courtyards and the railway of Shinbaya. Run in EDIT mode in CarGame_MapV2 as the account
-- that owns the uploads (they are private). Ids that are 0 have to be filled in after uploading; a model whose id is 0 is left out and listed.
-- A rerun only adds what is missing. Values come from each model's Export/studio.json on branch props. The FBX files (1 m = 1 stud) arrive with
-- their front at -Z and their pivot at the foot. Surfaces with the same picture are clones of one prototype (rate limit, see ImportShinKit).
assert(game.PlaceId == 101347881120570, "ImportCityKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local IMAGES = {
	Cart_Sheet = 0,
	Cart_Sheet_Metal = 0,
	Cart_Sheet_Normal = 0,
	Cart_Sheet_Rough = 0,
	Kiri_Lamp_Sheet = 0,
	Kiri_Lamp_Sheet_Normal = 0,
	Kiri_Lamp_Sheet_Rough = 0,
	Kiri_Parking_Sheet = 0,
	Kiri_Parking_Sheet_Metal = 0,
	Kiri_Parking_Sheet_Normal = 0,
	Kiri_Parking_Sheet_Rough = 0,
	Phone_Booth = 0,
	Phone_Booth_Glass = 0,
	Phone_Booth_Glass_Normal = 0,
	Phone_Booth_Glass_Rough = 0,
	Phone_Booth_Normal = 0,
	Phone_Booth_Rough = 0,
	Race_TyreWall_Colours = 0,
	Race_TyreWall_Colours_Metal = 0,
	Race_TyreWall_Colours_Normal = 0,
	Race_TyreWall_Colours_Rough = 0,
	Rail_Track_Colours = 0,
	Rail_Track_Colours_Metal = 0,
	Rail_Track_Colours_Normal = 0,
	Rail_Track_Colours_Rough = 0,
	Rail_Train_Art = 0,
	Rail_Train_Art_Emissive = 0,
	Rail_Train_Art_Normal = 0,
	Rail_Train_Art_Rough = 0,
	Rail_Train_Colours = 0,
	Rail_Train_Colours_Metal = 0,
	Rail_Train_Colours_Normal = 0,
	Rail_Train_Colours_Rough = 0,
	Rail_Train_Screen = 0,
	Rail_Train_Screen_Emissive = 0,
	Rail_Train_Screen_Normal = 0,
	Rail_Train_Screen_Rough = 0,
	Road_Cone_Colours = 0,
	Road_Cone_Colours_Metal = 0,
	Road_Cone_Colours_Normal = 0,
	Road_Cone_Colours_Rough = 0,
	Road_CurveMirror_Colours = 0,
	Road_CurveMirror_Colours_Metal = 0,
	Road_CurveMirror_Colours_Normal = 0,
	Road_CurveMirror_Colours_Rough = 0,
	Shin_BasketballCourt_Colours = 0,
	Shin_BasketballCourt_Colours_Metal = 0,
	Shin_BasketballCourt_Colours_Normal = 0,
	Shin_BasketballCourt_Colours_Rough = 0,
	Shin_BasketballCourt_Floor = 0,
	Shin_BasketballCourt_Floor_Normal = 0,
	Shin_BasketballCourt_Floor_Rough = 0,
	Shin_BasketballCourt_Mesh = 0,
	Shin_BasketballCourt_Mesh_Normal = 0,
	Shin_BasketballCourt_Mesh_Rough = 0,
	Shin_Billboard_Colours = 0,
	Shin_Billboard_Colours_Metal = 0,
	Shin_Billboard_Colours_Normal = 0,
	Shin_Billboard_Colours_Rough = 0,
	Shin_Billboard_Screen = 0,
	Shin_Billboard_Screen_Normal = 0,
	Shin_Billboard_Screen_Rough = 0,
	Shin_Capsule_Capsules = 0,
	Shin_Capsule_Capsules_Normal = 0,
	Shin_Capsule_Capsules_Rough = 0,
	Shin_Capsule_Colours = 0,
	Shin_Capsule_Colours_Metal = 0,
	Shin_Capsule_Colours_Normal = 0,
	Shin_Capsule_Colours_Rough = 0,
	Shin_ConvenienceStore_Shelves = 0,
	Shin_ConvenienceStore_Shelves_Normal = 0,
	Shin_ConvenienceStore_Shelves_Rough = 0,
	Shin_RoofSet_Colours = 0,
	Shin_RoofSet_Colours_Metal = 0,
	Shin_RoofSet_Colours_Normal = 0,
	Shin_RoofSet_Colours_Rough = 0,
	Shin_WallSet_Colours = 0,
	Shin_WallSet_Colours_Metal = 0,
	Shin_WallSet_Colours_Normal = 0,
	Shin_WallSet_Colours_Rough = 0,
	Shin_WallSet_Posters = 0,
	Shin_WallSet_Posters_Normal = 0,
	Shin_WallSet_Posters_Rough = 0,
	Shinbaya_Sheet = 94210476574121,
	Shinbaya_Sheet_Normal = 109644047633490,
	Shinbaya_Sheet_Rough = 82036930257884,
	Street_Sheet = 0,
	Street_Sheet_Normal = 0,
	Street_Sheet_Rough = 0,
	Traffic_KeiVan_Colours = 0,
	Traffic_KeiVan_Colours_Metal = 0,
	Traffic_KeiVan_Colours_Normal = 0,
	Traffic_KeiVan_Colours_Rough = 0,
	Traffic_Taxi_Colours = 0,
	Traffic_Taxi_Colours_Metal = 0,
	Traffic_Taxi_Colours_Normal = 0,
	Traffic_Taxi_Colours_Rough = 0,
}
local MODELS = { -- file name on branch props = name in the kit
	Shin_ParkingGarage = { id = 0, Decks = { fit = "PreciseConvexDecomposition", solid = true, map = "Shinbaya_Sheet" }, Walls = { fit = "PreciseConvexDecomposition", solid = true, map = "Shinbaya_Sheet" }, Lines = { color = { 184, 186, 189 } }, Yellow = { color = { 217, 140, 10 } }, Neon_A = { neon = true, color = { 31, 128, 255 } }, Sign = { neon = true, color = { 5, 51, 191 } }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Shin_ConvenienceStore = { id = 0, Body = { solid = true, map = "Shinbaya_Sheet" }, Shelves = { map = "Shin_ConvenienceStore_Shelves" }, Windows = { neon = true, color = { 255, 214, 160 } }, Neon_A = { neon = true, color = { 255, 255, 255 } }, Neon_B = { neon = true, color = { 255, 255, 255 } }, Sign = { color = { 26, 26, 28 } } },
	Shin_BasketballCourt = { id = 0, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Shin_BasketballCourt_Colours", metal = true }, Floor = { map = "Shin_BasketballCourt_Floor" }, Mesh = { map = "Shin_BasketballCourt_Mesh", clear = true }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Shin_Capsule = { id = 0, Body = { solid = true, map = "Shin_Capsule_Colours", metal = true }, Capsules = { map = "Shin_Capsule_Capsules" }, Lamps = { neon = true, color = { 199, 120, 69 } } },
	Phone_Booth = { id = 0, Body = { solid = true, map = "Phone_Booth" }, Glass = { map = "Phone_Booth_Glass", clear = true }, Light = { neon = true, color = { 255, 230, 184 }, light = { "PointLight", 16, 1.5, 0 } } },
	Street_Bench_Wood = { id = 0, Body = { fit = "Hull", solid = true, map = "Street_Sheet" } },
	Race_TyreWall = { id = 0, Body = { solid = true, map = "Race_TyreWall_Colours", metal = true } },
	Road_Cone_V1 = { id = 0, Body = { map = "Road_Cone_Colours", metal = true } },
	Road_Cone_V2 = { id = 0, Body = { map = "Road_Cone_Colours", metal = true } },
	Road_CurveMirror = { id = 0, Body = { solid = true, map = "Road_CurveMirror_Colours", metal = true } },
	Kiri_ParkingLamp = { id = 0, Pole = { fit = "Hull", solid = true, map = "Kiri_Parking_Sheet", metal = true }, Light = { neon = true, color = { 255, 230, 178 }, light = { "SpotLight", 45, 1.5, 120 } } },
	Kiri_WheelStop = { id = 0, Body = { map = "Kiri_Parking_Sheet", metal = true } },
	Kiri_Lamp_Festival = { id = 0, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Kiri_Lamp_Sheet" }, Light = { neon = true, color = { 255, 204, 133 }, light = { "PointLight", 32, 1.5, 0 } } },
	Cart_Sushi = { id = 0, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 1.5, 0 } }, Seat_1 = { solid = true, map = "Cart_Sheet", metal = true }, Seat_2 = { solid = true, map = "Cart_Sheet", metal = true }, Seat_3 = { solid = true, map = "Cart_Sheet", metal = true }, Lantern = { neon = true, color = { 255, 107, 41 } } },
	Cart_Soba = { id = 0, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 1.5, 0 } }, Seat_1 = { solid = true, map = "Cart_Sheet", metal = true }, Seat_2 = { solid = true, map = "Cart_Sheet", metal = true }, Lantern = { neon = true, color = { 237, 38, 20 } } },
	Cart_Oden = { id = 0, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 1.5, 0 } }, Lantern = { neon = true, color = { 242, 51, 26 } } },
	Cart_Sweets = { id = 0, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 1.5, 0 } }, Lantern = { neon = true, color = { 255, 115, 158 } } },
	Cart_IceCream = { id = 0, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 1.5, 0 } }, Lantern = { neon = true, color = { 255, 128, 173 } } },
	Cart_HotDog = { id = 0, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 1.5, 0 } }, Lantern = { neon = true, color = { 255, 173, 38 } } },
	Traffic_Taxi_V1 = { id = 0, Body = { solid = true, map = "Traffic_Taxi_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_Taxi_V2 = { id = 0, Body = { solid = true, map = "Traffic_Taxi_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_Taxi_V3 = { id = 0, Body = { solid = true, map = "Traffic_Taxi_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V1 = { id = 0, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V2 = { id = 0, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V3 = { id = 0, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V4 = { id = 0, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Shin_WallSet_V1 = { id = 0, Body = { solid = true, map = "Shin_WallSet_Colours", metal = true }, Posters = { map = "Shin_WallSet_Posters", clear = true } },
	Shin_WallSet_V2 = { id = 0, Body = { solid = true, map = "Shin_WallSet_Colours", metal = true }, Posters = { map = "Shin_WallSet_Posters", clear = true } },
	Shin_WallSet_V3 = { id = 0, Body = { solid = true, map = "Shin_WallSet_Colours", metal = true }, Posters = { map = "Shin_WallSet_Posters", clear = true } },
	Shin_RoofSet_V1 = { id = 0, Body = { solid = true, map = "Shin_RoofSet_Colours", metal = true }, Lamp = { neon = true, color = { 230, 26, 20 } } },
	Shin_RoofSet_V2 = { id = 0, Body = { solid = true, map = "Shin_RoofSet_Colours", metal = true }, Lamp = { neon = true, color = { 230, 26, 20 } } },
	Shin_RoofSet_V3 = { id = 0, Body = { solid = true, map = "Shin_RoofSet_Colours", metal = true }, Lamp = { neon = true, color = { 230, 26, 20 } } },
	Shin_Billboard_V1 = { id = 0, Body = { solid = true, map = "Shin_Billboard_Colours", metal = true }, Screen = { map = "Shin_Billboard_Screen" }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Shin_Billboard_V2 = { id = 0, Body = { solid = true, map = "Shin_Billboard_Colours", metal = true }, Screen = { map = "Shin_Billboard_Screen" }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Rail_Track_V1 = { id = 0, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Rail_Track_Colours", metal = true }, Neon = { neon = true, color = { 61, 140, 255 } } },
	Rail_Track_V2 = { id = 0, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Rail_Track_Colours", metal = true }, Neon = { neon = true, color = { 61, 140, 255 } } },
	Rail_Track_V3 = { id = 0, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Rail_Track_Colours", metal = true }, Neon = { neon = true, color = { 61, 140, 255 } } },
	Rail_Train_V1 = { id = 0, Body = { solid = true, map = "Rail_Train_Colours", metal = true }, Art = { map = "Rail_Train_Art", glow = "Rail_Train_Art_Emissive" }, Screen = { map = "Rail_Train_Screen", glow = "Rail_Train_Screen_Emissive" }, Windows = { neon = true, color = { 173, 128, 74 } }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } }, Neon_A = { neon = true, color = { 255, 60, 150 } }, Neon_B = { neon = true, color = { 26, 217, 242 } }, Neon_C = { neon = true, color = { 165, 70, 255 } } },
	Rail_Train_V2 = { id = 0, Body = { solid = true, map = "Rail_Train_Colours", metal = true }, Art = { map = "Rail_Train_Art", glow = "Rail_Train_Art_Emissive" }, Screen = { map = "Rail_Train_Screen", glow = "Rail_Train_Screen_Emissive" }, Windows = { neon = true, color = { 173, 128, 74 } }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } }, Neon_A = { neon = true, color = { 255, 60, 150 } }, Neon_B = { neon = true, color = { 26, 217, 242 } }, Neon_C = { neon = true, color = { 165, 70, 255 } } },
}

local kit = store:FindFirstChild("CityKit") or Instance.new("Folder")
kit.Name, kit.Parent = "CityKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name: string): string
	local id = IMAGES[name]
	assert(id and id > 0, "ImportCityKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p: MeshPart, d)
	local s = prototypes[d.map]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = d.map
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(d.map), url(d.map .. "_Normal"), url(d.map .. "_Rough")
		if d.metal then
			s.MetalnessMap = url(d.map .. "_Metal")
		end
		if d.clear then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		if d.glow then
			s.EmissiveMaskContent, s.EmissiveStrength = Content.fromUri(url(d.glow)), 0.6
		end
		prototypes[d.map] = s
	end
	s.Parent = p
end
local report, waiting = {}, {}
for name, def in MODELS do
	if kit:FindFirstChild(name) then
		continue
	elseif def.id == 0 then
		table.insert(waiting, name)
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	local count, want = 0, -1 -- id is no part
	for _ in def do
		want += 1
	end
	for _, raw in game:GetObjects("rbxassetid://" .. def.id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local d = assert(def[raw.Name], name .. " has an unexpected part " .. raw.Name)
		count += 1
		-- CollisionFidelity can't be changed on an existing MeshPart, so the part is made anew
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity[d.fit or "Box"] })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CastShadow = true, false, d.solid == true, d.solid == true
		p.Material = if d.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
		p.Color = if d.color then Color3.fromRGB(table.unpack(d.color)) else Color3.new(1, 1, 1)
		if d.map then
			appearance(p, d)
			p.DoubleSided = d.clear == true
		end
		p.Parent = m
	end
	if count < want then -- some variants of a set have fewer parts
		table.insert(report, ("NOTE %s: %d parts, the list has %d"):format(name, count, want))
	end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	for part, d in def do -- after scaling, so the ranges stay in studs
		local p = part ~= "id" and d.light and m:FindFirstChild(part)
		if p then
			local l = Instance.new(d.light[1])
			l.Range, l.Brightness, l.Color, l.Shadows = d.light[2], d.light[3], Color3.fromRGB(255, 196, 128), false
			if d.light[1] == "SpotLight" then
				l.Face, l.Angle = Enum.NormalId.Bottom, d.light[4]
			end
			l.Parent = p
		end
	end
	m.Parent = kit
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2))
end
table.sort(report)
table.sort(waiting)
return "ImportCityKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ")
