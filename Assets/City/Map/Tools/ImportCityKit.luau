--!nocheck
-- N2: fills ServerStorage.CityKit, the finished models for the lanes, courtyards and the railway of Shinbaya. Run in EDIT mode in CarGame_MapV2 as the account
-- that owns the uploads (they are private). Ids that are 0 have to be filled in after uploading; a model whose id is 0 is left out and listed.
-- A rerun only adds what is missing. Values come from each model's Export/studio.json on branch props. The FBX files (1 m = 1 stud) arrive with
-- their front at -Z and their pivot at the foot. Surfaces with the same picture are clones of one prototype (rate limit, see ImportShinKit).
assert(game.PlaceId == 101347881120570, "ImportCityKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local IMAGES = {
	Cart_Sheet = 103583171429913,
	Cart_Sheet_Metal = 84609061938984,
	Cart_Sheet_Normal = 137045408087300,
	Cart_Sheet_Rough = 88296024047198,
	Kiri_Lamp_Sheet = 137240460827997,
	Kiri_Lamp_Sheet_Normal = 84710082607633,
	Kiri_Lamp_Sheet_Rough = 102924236606069,
	Kiri_Parking_Sheet = 72063888325263,
	Kiri_Parking_Sheet_Metal = 117295490749299,
	Kiri_Parking_Sheet_Normal = 98102173635220,
	Kiri_Parking_Sheet_Rough = 114629760447423,
	Phone_Booth = 101462762853533,
	Phone_Booth_Glass = 108445812741066,
	Phone_Booth_Glass_Normal = 80089582955550,
	Phone_Booth_Glass_Rough = 91868514288456,
	Phone_Booth_Normal = 122174007806549,
	Phone_Booth_Rough = 78762333363203,
	Race_TyreWall_Colours = 109714232807482,
	Race_TyreWall_Colours_Metal = 89418865711951,
	Race_TyreWall_Colours_Normal = 106518688398024,
	Race_TyreWall_Colours_Rough = 91813269398396,
	Rail_Track_Colours = 76252272392765,
	Rail_Track_Colours_Metal = 112667753143049,
	Rail_Track_Colours_Normal = 84639230619120,
	Rail_Track_Colours_Rough = 77137429130846,
	Rail_Train_Art = 80215599808296,
	Rail_Train_Art_Emissive = 125581828996911,
	Rail_Train_Art_Normal = 81803273253725,
	Rail_Train_Art_Rough = 84785898821430,
	Rail_Train_Colours = 72534255436415,
	Rail_Train_Colours_Metal = 85017807092393,
	Rail_Train_Colours_Normal = 134756987272626,
	Rail_Train_Colours_Rough = 133184582115628,
	Rail_Train_Screen = 122471541774722,
	Rail_Train_Screen_Emissive = 77470534336450,
	Rail_Train_Screen_Normal = 81803273253725,
	Rail_Train_Screen_Rough = 113436179349577,
	Road_Cone_Colours = 108191485044773,
	Road_Cone_Colours_Metal = 89418865711951,
	Road_Cone_Colours_Normal = 80089582955550,
	Road_Cone_Colours_Rough = 101484095063865,
	Road_CurveMirror_Colours = 98419068076983,
	Road_CurveMirror_Colours_Metal = 73686997734881,
	Road_CurveMirror_Colours_Normal = 80089582955550,
	Road_CurveMirror_Colours_Rough = 112020682236278,
	Shin_BasketballCourt_Colours = 71054732622838,
	Shin_BasketballCourt_Colours_Metal = 76926670511502,
	Shin_BasketballCourt_Colours_Normal = 135235062962803,
	Shin_BasketballCourt_Colours_Rough = 92283670940527,
	Shin_BasketballCourt_Floor = 94085108887390,
	Shin_BasketballCourt_Floor_Normal = 81803273253725,
	Shin_BasketballCourt_Floor_Rough = 137582401982705,
	Shin_BasketballCourt_Mesh = 74181158495007,
	Shin_BasketballCourt_Mesh_Normal = 74577087143309,
	Shin_BasketballCourt_Mesh_Rough = 128571720737862,
	Shin_Billboard_Colours = 115088536797392,
	Shin_Billboard_Colours_Metal = 133409495973034,
	Shin_Billboard_Colours_Normal = 80089582955550,
	Shin_Billboard_Colours_Rough = 122176431795301,
	Shin_Billboard_Screen = 94549750148538,
	Shin_Billboard_Screen_Normal = 81803273253725,
	Shin_Billboard_Screen_Rough = 113436179349577,
	Shin_Capsule_Capsules = 83010301745744,
	Shin_Capsule_Capsules_Normal = 70992738861322,
	Shin_Capsule_Capsules_Rough = 80503237309543,
	Shin_Capsule_Colours = 119915883655446,
	Shin_Capsule_Colours_Metal = 96652754222511,
	Shin_Capsule_Colours_Normal = 80089582955550,
	Shin_Capsule_Colours_Rough = 111507283473462,
	Shin_ConvenienceStore_Shelves = 129674075530919,
	Shin_ConvenienceStore_Shelves_Normal = 114002128499816,
	Shin_ConvenienceStore_Shelves_Rough = 103295972510054,
	Shin_RoofSet_Colours = 132720172379515,
	Shin_RoofSet_Colours_Metal = 100921289512908,
	Shin_RoofSet_Colours_Normal = 80089582955550,
	Shin_RoofSet_Colours_Rough = 118198150512819,
	Shin_WallSet_Colours = 81280591474735,
	Shin_WallSet_Colours_Metal = 73526754765544,
	Shin_WallSet_Colours_Normal = 80089582955550,
	Shin_WallSet_Colours_Rough = 103861466198905,
	Shin_WallSet_Posters = 74999225473222,
	Shin_WallSet_Posters_Normal = 86311816544705,
	Shin_WallSet_Posters_Rough = 98287782748898,
	Shinbaya_Sheet = 94210476574121,
	Shinbaya_Sheet_Normal = 109644047633490,
	Shinbaya_Sheet_Rough = 82036930257884,
	Street_Sheet = 83935666000011,
	Street_Sheet_Normal = 111422911713195,
	Street_Sheet_Rough = 110393893164574,
	Traffic_KeiVan_Colours = 139805991398561,
	Traffic_KeiVan_Colours_Metal = 74284328428549,
	Traffic_KeiVan_Colours_Normal = 80089582955550,
	Traffic_KeiVan_Colours_Rough = 73794705482679,
	Traffic_Taxi_Colours = 87480039402269,
	Traffic_Taxi_Colours_Metal = 126780837366656,
	Traffic_Taxi_Colours_Normal = 80089582955550,
	Traffic_Taxi_Colours_Rough = 127706268730609,
}
local MODELS = { -- file name on branch props = name in the kit
	Shin_ParkingGarage = { id = 87811182937731, Decks = { fit = "PreciseConvexDecomposition", solid = true, map = "Shinbaya_Sheet" }, Walls = { fit = "PreciseConvexDecomposition", solid = true, map = "Shinbaya_Sheet" }, Lines = { color = { 184, 186, 189 } }, Yellow = { color = { 217, 140, 10 } }, Neon_A = { neon = true, color = { 31, 128, 255 } }, Sign = { neon = true, color = { 5, 51, 191 } }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Shin_ConvenienceStore = { id = 80726735271855, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Shinbaya_Sheet" }, Shelves = { map = "Shin_ConvenienceStore_Shelves" }, Windows = { neon = true, color = { 255, 214, 160 } }, Neon_A = { neon = true, color = { 255, 255, 255 } }, Neon_B = { neon = true, color = { 255, 255, 255 } }, Sign = { color = { 26, 26, 28 } } },
	Shin_BasketballCourt = { id = 133370570519184, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Shin_BasketballCourt_Colours", metal = true }, Floor = { map = "Shin_BasketballCourt_Floor" }, Mesh = { map = "Shin_BasketballCourt_Mesh", clear = true }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Shin_Capsule = { id = 116307575937564, Body = { solid = true, map = "Shin_Capsule_Colours", metal = true }, Capsules = { map = "Shin_Capsule_Capsules" }, Lamps = { neon = true, color = { 199, 120, 69 } } },
	Phone_Booth = { id = 74281783002665, Body = { solid = true, map = "Phone_Booth" }, Glass = { map = "Phone_Booth_Glass", clear = true }, Light = { neon = true, color = { 255, 230, 184 }, light = { "PointLight", 16, 1.5, 0 } } },
	Street_Bench_Wood = { id = 75579331753269, Body = { fit = "Hull", solid = true, map = "Street_Sheet" } },
	Race_TyreWall = { id = 101386316458936, Body = { solid = true, map = "Race_TyreWall_Colours", metal = true } },
	Road_Cone_V1 = { id = 73073276203928, Body = { map = "Road_Cone_Colours", metal = true } },
	Road_Cone_V2 = { id = 130363418668309, Body = { map = "Road_Cone_Colours", metal = true } },
	Road_CurveMirror = { id = 91174576190694, Body = { solid = true, map = "Road_CurveMirror_Colours", metal = true } },
	Kiri_ParkingLamp = { id = 87243686731968, Pole = { fit = "Hull", solid = true, map = "Kiri_Parking_Sheet", metal = true }, Light = { neon = true, color = { 255, 230, 178 }, light = { "SpotLight", 45, 1.5, 120 } } },
	Kiri_WheelStop = { id = 107178687173678, Body = { map = "Kiri_Parking_Sheet", metal = true } },
	Kiri_Lamp_Festival = { id = 123841183232630, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Kiri_Lamp_Sheet" }, Light = { neon = true, color = { 255, 204, 133 }, light = { "PointLight", 32, 1.5, 0 } } },
	Cart_Sushi = { id = 112750260546134, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 0.15, 0 } }, Seat_1 = { solid = true, map = "Cart_Sheet", metal = true }, Seat_2 = { solid = true, map = "Cart_Sheet", metal = true }, Seat_3 = { solid = true, map = "Cart_Sheet", metal = true }, Lantern = { neon = true, color = { 255, 107, 41 } } },
	Cart_Soba = { id = 88428267918262, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 0.15, 0 } }, Seat_1 = { solid = true, map = "Cart_Sheet", metal = true }, Seat_2 = { solid = true, map = "Cart_Sheet", metal = true }, Lantern = { neon = true, color = { 237, 38, 20 } } },
	Cart_Oden = { id = 135228895614442, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 0.15, 0 } }, Lantern = { neon = true, color = { 242, 51, 26 } } },
	Cart_Sweets = { id = 105223893120508, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 0.15, 0 } }, Lantern = { neon = true, color = { 255, 115, 158 } } },
	Cart_IceCream = { id = 78587058695618, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 0.15, 0 } }, Lantern = { neon = true, color = { 255, 128, 173 } } },
	Cart_HotDog = { id = 81731863100291, Base = { solid = true, map = "Cart_Sheet", metal = true }, Top = { map = "Cart_Sheet", metal = true }, Light = { neon = true, color = { 255, 219, 153 }, light = { "PointLight", 26, 0.15, 0 } }, Lantern = { neon = true, color = { 255, 173, 38 } } },
	Traffic_Taxi_V1 = { id = 119471254445825, Body = { solid = true, map = "Traffic_Taxi_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_Taxi_V2 = { id = 126605206442335, Body = { solid = true, map = "Traffic_Taxi_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_Taxi_V3 = { id = 122089659753064, Body = { solid = true, map = "Traffic_Taxi_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V1 = { id = 134655001924272, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V2 = { id = 92757271378636, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V3 = { id = 83902174902338, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Traffic_KeiVan_V4 = { id = 123067631349353, Body = { solid = true, map = "Traffic_KeiVan_Colours", metal = true }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } } },
	Shin_WallSet_V1 = { id = 101166750787636, Body = { solid = true, map = "Shin_WallSet_Colours", metal = true }, Posters = { map = "Shin_WallSet_Posters", clear = true } },
	Shin_WallSet_V2 = { id = 135380015115872, Body = { solid = true, map = "Shin_WallSet_Colours", metal = true }, Posters = { map = "Shin_WallSet_Posters", clear = true } },
	Shin_WallSet_V3 = { id = 117158049052661, Body = { solid = true, map = "Shin_WallSet_Colours", metal = true }, Posters = { map = "Shin_WallSet_Posters", clear = true } },
	Shin_RoofSet_V1 = { id = 114767213371245, Body = { solid = true, map = "Shin_RoofSet_Colours", metal = true }, Lamp = { neon = true, color = { 230, 26, 20 } } },
	Shin_RoofSet_V2 = { id = 138123932416289, Body = { solid = true, map = "Shin_RoofSet_Colours", metal = true }, Lamp = { neon = true, color = { 230, 26, 20 } } },
	Shin_RoofSet_V3 = { id = 79721161671884, Body = { solid = true, map = "Shin_RoofSet_Colours", metal = true }, Lamp = { neon = true, color = { 230, 26, 20 } } },
	Shin_Billboard_V1 = { id = 109839761045501, Body = { solid = true, map = "Shin_Billboard_Colours", metal = true }, Screen = { map = "Shin_Billboard_Screen" }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Shin_Billboard_V2 = { id = 91493629827923, Body = { solid = true, map = "Shin_Billboard_Colours", metal = true }, Screen = { map = "Shin_Billboard_Screen" }, Lamps = { neon = true, color = { 200, 120, 70 } } },
	Rail_Track_V1 = { id = 96530526912238, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Rail_Track_Colours", metal = true }, Neon = { neon = true, color = { 61, 140, 255 } } },
	Rail_Track_V2 = { id = 116116969659274, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Rail_Track_Colours", metal = true }, Neon = { neon = true, color = { 61, 140, 255 } } },
	Rail_Track_V3 = { id = 108948615335928, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Rail_Track_Colours", metal = true }, Neon = { neon = true, color = { 61, 140, 255 } } },
	Rail_Train_V1 = { id = 130545184012432, Body = { solid = true, map = "Rail_Train_Colours", metal = true }, Art = { map = "Rail_Train_Art", glow = "Rail_Train_Art_Emissive" }, Screen = { map = "Rail_Train_Screen", glow = "Rail_Train_Screen_Emissive" }, Windows = { neon = true, color = { 173, 128, 74 } }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } }, Neon_A = { neon = true, color = { 255, 60, 150 } }, Neon_B = { neon = true, color = { 26, 217, 242 } }, Neon_C = { neon = true, color = { 165, 70, 255 } } },
	Rail_Train_V2 = { id = 123495630461540, Body = { solid = true, map = "Rail_Train_Colours", metal = true }, Art = { map = "Rail_Train_Art", glow = "Rail_Train_Art_Emissive" }, Screen = { map = "Rail_Train_Screen", glow = "Rail_Train_Screen_Emissive" }, Windows = { neon = true, color = { 173, 128, 74 } }, Lamps = { neon = true, color = { 200, 120, 70 } }, TailLamps = { neon = true, color = { 204, 20, 15 } }, Neon_A = { neon = true, color = { 255, 60, 150 } }, Neon_B = { neon = true, color = { 26, 217, 242 } }, Neon_C = { neon = true, color = { 165, 70, 255 } } },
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
