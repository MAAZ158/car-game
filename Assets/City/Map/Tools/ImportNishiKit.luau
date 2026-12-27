--!nocheck
-- Fills ServerStorage.NishiKit, the models of Nishi. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Name>/Export, 1 m = 1 stud, front at -Z, pivot at the foot. *_Palette pictures are not needed.
assert(game.PlaceId == 101347881120570, "ImportNishiKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local WHITE, WARM = Color3.new(1, 1, 1), Color3.fromRGB(255, 214, 158)
local GLOW = { Nishi_Sheet = { 0.7, WHITE }, Nishi_Bowling_Sheet = { 0.7, WHITE }, Nishi_FoodTruck_Graffiti = { 0.7, WHITE }, Room_Sheet = { 0.7, WARM } } -- by day and night the same
local IMAGES = {
	-- the same file in 6 models: upload once, from Nishi_CarWash/Export; it fits Nishi_Factory and Nishi_UsedCars too
	Nishi_Sheet = 126559744550122,
	Nishi_Sheet_Normal = 112335358949688,
	Nishi_Sheet_Rough = 91546027376510,
	Nishi_Sheet_Metal = 75220956540628,
	Nishi_Sheet_Emissive = 106795819962683,
	-- other colours of the same sheet: Nishi_House, Nishi_Garage_B, Nishi_Factory, Nishi_ParkingTower, Nishi_FoodTruck
	Nishi_Sheet_House_Grey = 140405200655484,
	Nishi_Sheet_House_Brown = 121161198512772,
	Nishi_Sheet_Teal = 103115682457292,
	Nishi_Sheet_Ochre = 86115502271359,
	Nishi_Sheet_GreyGreen = 111910286286122,
	Nishi_Sheet_Cream = 111447118981833,
	Nishi_Sheet_Tower_Blue = 116490970335734,
	Nishi_Sheet_Truck_Red = 134443718685820,
	Nishi_Sheet_Truck_Yellow = 92143497107413,
	Nishi_Sheet_Truck_Blue = 135214075563971,
	-- Nishi_Bowling/Export: its Nishi_Sheet is an older, DIFFERENT file. Upload these four from there under the name on the left (_Metal is the shared one)
	Nishi_Bowling_Sheet = 117288661172950,
	Nishi_Bowling_Sheet_Normal = 88296483709372,
	Nishi_Bowling_Sheet_Rough = 72940817771968,
	Nishi_Bowling_Sheet_Emissive = 85924625889858,
	-- Nishi_Garage/Export
	Nishi_Garage_Colours = 127681328715734,
	Nishi_Garage_Colours_Normal = 78685259364359,
	Nishi_Garage_Colours_Rough = 112994219692563,
	Nishi_Garage_Colours_Metal = 90863767581207,
	-- Nishi_Danchi/Export
	Nishi_Danchi_Colours = 104164136288360,
	Nishi_Danchi_Colours_Normal = 130245517839638,
	Nishi_Danchi_Colours_Rough = 71878799468517,
	Nishi_Danchi_Colours_Metal = 99153572322937,
	-- Nishi_PartsMall/Export
	Nishi_PartsMall_Colours = 121502507729210,
	Nishi_PartsMall_Colours_Normal = 117449539222618,
	Nishi_PartsMall_Colours_Rough = 134791793099828,
	Nishi_PartsMall_Colours_Metal = 104802012326241,
	-- Nishi_StartLights/Export
	Nishi_StartLights_Colours = 99116064070678,
	Nishi_StartLights_Colours_Normal = 76678722519631,
	Nishi_StartLights_Colours_Rough = 126113915813004,
	Nishi_StartLights_Colours_Metal = 97387013324085,
	-- Nishi_Playground/Export
	Nishi_Playground_Colours = 104767850229798,
	Nishi_Playground_Colours_Normal = 73126895908474,
	Nishi_Playground_Colours_Rough = 112840484968754,
	Nishi_Playground_Colours_Metal = 119277968366714,
	-- Nishi_PartsMall/Export; the same file in Nishi_Bowling and Nishi_UsedCars: upload once
	Nishi_Glass = 123732132525029,
	Nishi_Glass_Normal = 106807081503568,
	Nishi_Glass_Rough = 127550334348104,
	-- Nishi_FoodTruck/Export
	Nishi_FoodTruck_Graffiti = 140103064992521,
	Nishi_FoodTruck_Graffiti_Normal = 106070641686899,
	Nishi_FoodTruck_Graffiti_Rough = 83118495728664,
	Nishi_FoodTruck_Graffiti_Emissive = 124786875027429,
	-- already uploaded for Ginmon (ImportGinKit); same files
	Room_Sheet = 74388306608705,
	Room_Sheet_Normal = 139904433271296,
	Room_Sheet_Rough = 114061933087738,
	Room_Sheet_Metal = 85822822180054,
	Room_Sheet_Emissive = 83389629285006,
}
local BOX, HULL, PRECISE = Enum.CollisionFidelity.Box, Enum.CollisionFidelity.Hull, Enum.CollisionFidelity.PreciseConvexDecomposition
-- sheet = picture of the Body, without = Nishi_Sheet; rooms = picture of the Rooms, without = Room_Sheet; colours = Nishi_Sheet_<colour>
local MODELS = { -- file name on branch props = name in the kit
	Nishi_CarWash = { id = 100270921222907, fit = PRECISE },
	Nishi_TyreShop = { id = 100450504610718, fit = PRECISE },
	Nishi_UsedCars = { id = 114857168080580, fit = PRECISE },
	Nishi_Bowling = { id = 118938884210665, fit = PRECISE, sheet = "Nishi_Bowling_Sheet" },
	Nishi_PartsMall = { id = 95068533148696, fit = PRECISE, sheet = "Nishi_PartsMall_Colours", rooms = "Nishi_PartsMall_Colours" },
	Nishi_Garage_V1 = { id = 82364162564545, fit = PRECISE, sheet = "Nishi_Garage_Colours", rooms = "Nishi_Garage_Colours" },
	Nishi_Garage_V2 = { id = 112640565104365, fit = PRECISE, sheet = "Nishi_Garage_Colours", rooms = "Nishi_Garage_Colours" },
	Nishi_Garage_V3 = { id = 128230955587260, fit = PRECISE, sheet = "Nishi_Garage_Colours", rooms = "Nishi_Garage_Colours" },
	Nishi_Garage_B = { id = 79864818221519, fit = PRECISE, colours = { "Teal", "Ochre" } },
	Nishi_Factory = { id = 96816759437133, fit = HULL, colours = { "GreyGreen", "Cream" } },
	Nishi_House_V1 = { id = 77213648116057, fit = BOX, colours = { "House_Grey", "House_Brown" } },
	Nishi_House_V2 = { id = 130464598961499, fit = BOX, colours = { "House_Grey", "House_Brown" } },
	Nishi_Danchi = { id = 93412062931058, fit = HULL, sheet = "Nishi_Danchi_Colours" },
	Nishi_ParkingTower = { id = 70385965368886, fit = BOX, colours = { "Tower_Blue" } },
	Nishi_FoodTruck = { id = 116263521891807, fit = BOX, colours = { "Truck_Red", "Truck_Yellow", "Truck_Blue" } },
	Nishi_StartLights = { id = 106451246298592, fit = BOX, sheet = "Nishi_StartLights_Colours" },
	Nishi_Playground = { id = 122539103975742, fit = PRECISE, sheet = "Nishi_Playground_Colours" },
}
local RGB = Color3.fromRGB
local NEON = { Lamps = RGB(255, 200, 125), Neon_Pink = RGB(255, 51, 140), Neon_Cyan = RGB(26, 217, 242), Neon_Yellow = RGB(255, 189, 41), Amber = RGB(255, 168, 41), Green = RGB(41, 230, 76), Red = RGB(255, 41, 31) }

local kit = store:FindFirstChild("NishiKit") or Instance.new("Folder")
kit.Name, kit.Parent = "NishiKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name)
	local id = IMAGES[name]
	assert(id and id > 0, "ImportNishiKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p, map) -- surfaces with the same pictures are clones of one prototype (rate limit, see ImportShinKit)
	local s = prototypes[map]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = map
		local set = if map:sub(1, 12) == "Nishi_Sheet_" then "Nishi_Sheet" else map -- only the colours differ
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(map), url(set .. "_Normal"), url(set .. "_Rough")
		if IMAGES[set .. "_Metal"] then
			s.MetalnessMap = url(set .. "_Metal")
		elseif map == "Nishi_Bowling_Sheet" then
			s.MetalnessMap = url("Nishi_Sheet_Metal")
		end
		if map == "Nishi_Glass" or map == "Nishi_FoodTruck_Graffiti" then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		if GLOW[set] then
			s.EmissiveMaskContent, s.EmissiveStrength, s.EmissiveTint = Content.fromUri(url(set .. "_Emissive")), GLOW[set][1], GLOW[set][2]
		end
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
		local map = if raw.Name == "Body"
			then d.sheet or "Nishi_Sheet"
			elseif raw.Name == "Rooms" then d.rooms or "Room_Sheet"
			elseif raw.Name == "Glass" then "Nishi_Glass"
			elseif raw.Name == "Graffiti" then "Nishi_FoodTruck_Graffiti"
			elseif raw.Name == "Swings" then "Nishi_Playground_Colours"
			else nil
		assert(neon or map, name .. " has an unexpected part " .. raw.Name)
		count += 1
		local solid = raw.Name == "Body" or raw.Name == "Glass"
		local fit = if raw.Name == "Body" then d.fit else BOX
		-- Automatic: far away Roblox shows fewer triangles by itself
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = fit, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, solid, solid, raw.Name == "Body"
		if neon then
			p.Material, p.Color = Enum.Material.Neon, neon
		else
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, WHITE, raw.Name == "Glass"
			appearance(p, map)
		end
		p.Parent = m
	end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	for _, colour in d.colours or {} do -- the same model in other colours: Nishi_House_V1_House_Grey ...
		local c = m:Clone()
		c.Name = name .. "_" .. colour
		local b = c:FindFirstChild("Body")
		b:FindFirstChildOfClass("SurfaceAppearance"):Destroy()
		appearance(b, "Nishi_Sheet_" .. colour)
		c.Parent = kit
	end
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f, %d parts"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2, count))
end
table.sort(report)
table.sort(waiting)
return "ImportNishiKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ")
