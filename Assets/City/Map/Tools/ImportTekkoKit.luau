--!nocheck
-- Fills ServerStorage.TekkoKit, the factory models of Tekko Yard. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Name>/Export, 1 m = 1 stud, front at -Z, pivot at the foot. Tekko_*_Palette pictures are not needed.
assert(game.PlaceId == 101347881120570, "ImportTekkoKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local WHITE, WARM = Color3.new(1, 1, 1), Color3.fromRGB(255, 214, 158)
local GLOW = { Tekko_Sheet = { 0.7, WHITE }, Room_Sheet = { 0.7, WARM } } -- by day and night the same
local IMAGES = {
	-- the same file in 11 models: upload once, from Tekko_Hall/Export
	Tekko_Sheet = 128697796815588,
	Tekko_Sheet_Normal = 90641306697915,
	Tekko_Sheet_Rough = 134316481269292,
	Tekko_Sheet_Metal = 112144170673501,
	Tekko_Sheet_Emissive = 75242660733758,
	-- from Tekko_Workshop/Export: other colours of the same sheet
	Tekko_Sheet_Red = 118532888657709,
	Tekko_Sheet_Green = 115291987699680,
	-- Tekko_PipeRack/Export
	Tekko_PipeRack_Colours = 86310647877593,
	Tekko_PipeRack_Colours_Normal = 78975176808880,
	Tekko_PipeRack_Colours_Rough = 125212230703288,
	Tekko_PipeRack_Colours_Metal = 119406160681223,
	-- Tekko_Train/Export
	Tekko_Train_Colours = 97953086655683,
	Tekko_Train_Colours_Normal = 103944872833131,
	Tekko_Train_Colours_Rough = 96934207832926,
	Tekko_Train_Colours_Metal = 111603279556965,
	-- Tekko_CarStack/Export
	Tekko_CarStack_Colours = 117967944418765,
	Tekko_CarStack_Colours_Normal = 100309323206382,
	Tekko_CarStack_Colours_Rough = 97501569387422,
	Tekko_CarStack_Colours_Metal = 85566964694071,
	-- Tekko_Truck/Export
	Tekko_Truck_Colours = 132624007002965,
	Tekko_Truck_Colours_Normal = 83197803889878,
	Tekko_Truck_Colours_Rough = 121656624281572,
	Tekko_Truck_Colours_Metal = 128179879629055,
	-- Tekko_Pylon/Export
	Tekko_Pylon_Colours = 80922139492501,
	Tekko_Pylon_Colours_Normal = 83705492108947,
	Tekko_Pylon_Colours_Rough = 128246403171264,
	Tekko_Pylon_Colours_Metal = 108197520983007,
	-- Tekko_ScrapCrane/Export
	Tekko_ScrapCrane_Colours = 129988839730002,
	Tekko_ScrapCrane_Colours_Normal = 80463048594656,
	Tekko_ScrapCrane_Colours_Rough = 127441606986877,
	Tekko_ScrapCrane_Colours_Metal = 85579844794007,
	-- already uploaded for Ginmon (ImportGinKit); same files
	Room_Sheet = 74388306608705,
	Room_Sheet_Normal = 139904433271296,
	Room_Sheet_Rough = 114061933087738,
	Room_Sheet_Metal = 85822822180054,
	Room_Sheet_Emissive = 83389629285006,
}
local BOX, HULL, PRECISE = Enum.CollisionFidelity.Box, Enum.CollisionFidelity.Hull, Enum.CollisionFidelity.PreciseConvexDecomposition
-- first = needed for the first part. sheet = picture of the Body, without = Tekko_Sheet
local MODELS = { -- file name on branch props = name in the kit
	Tekko_Hall = { id = 114810262870785, fit = PRECISE, first = true },
	Tekko_Furnace = { id = 140203461430645, fit = HULL, first = true },
	Tekko_Chimney = { id = 111707144466263, fit = BOX, first = true },
	Tekko_Silos = { id = 94788298518696, fit = BOX, first = true },
	Tekko_PipeRack_V1 = { id = 93701564207601, fit = PRECISE, sheet = "Tekko_PipeRack_Colours", first = true },
	Tekko_PipeRack_V2 = { id = 105703958106787, fit = PRECISE, sheet = "Tekko_PipeRack_Colours", first = true },
	Tekko_Train_V1 = { id = 71076695984405, fit = BOX, sheet = "Tekko_Train_Colours", first = true },
	Tekko_Train_V2 = { id = 80368293488511, fit = BOX, sheet = "Tekko_Train_Colours", first = true },
	Tekko_Turbine = { id = 90295510979677, fit = BOX, colours = true, first = true },
	Tekko_Tank = { id = 125156071473555, fit = HULL },
	Tekko_Columns = { id = 119079714762331, fit = PRECISE },
	Tekko_Sphere = { id = 132245683892882, fit = HULL },
	Tekko_CoolingTower = { id = 132029817942159, fit = HULL },
	Tekko_Workshop = { id = 73611225848479, fit = PRECISE, colours = true },
	Tekko_ScrapCrane = { id = 119023385536752, fit = PRECISE, sheet = "Tekko_ScrapCrane_Colours" },
	Tekko_Crusher = { id = 118684342815731, fit = BOX },
	Tekko_CarStack_V1 = { id = 72454979352733, fit = BOX, sheet = "Tekko_CarStack_Colours" },
	Tekko_CarStack_V2 = { id = 109918316972193, fit = BOX, sheet = "Tekko_CarStack_Colours" },
	Tekko_CarStack_V3 = { id = 126491294438944, fit = BOX, sheet = "Tekko_CarStack_Colours" },
	Tekko_CarStack_V4 = { id = 71010222178453, fit = BOX, sheet = "Tekko_CarStack_Colours" },
	Tekko_Truck_V1 = { id = 112870611866308, fit = BOX, sheet = "Tekko_Truck_Colours" },
	Tekko_Truck_V2 = { id = 81860766185973, fit = BOX, sheet = "Tekko_Truck_Colours" },
	Tekko_Truck_V3 = { id = 76170894896337, fit = BOX, sheet = "Tekko_Truck_Colours" },
	Tekko_Diner = { id = 125814020959011, fit = PRECISE },
	Tekko_Pylon = { id = 72413268778758, fit = PRECISE, sheet = "Tekko_Pylon_Colours" },
}
local NEON = { Hot = Color3.fromRGB(255, 84, 16), Lamps = Color3.fromRGB(255, 200, 125), Beacon = Color3.fromRGB(255, 60, 45) }

local kit = store:FindFirstChild("TekkoKit") or Instance.new("Folder")
kit.Name, kit.Parent = "TekkoKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name)
	local id = IMAGES[name]
	assert(id and id > 0, "ImportTekkoKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p, map) -- surfaces with the same pictures are clones of one prototype (rate limit, see ImportShinKit)
	local s = prototypes[map]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = map
		local set = if map == "Tekko_Sheet_Red" or map == "Tekko_Sheet_Green" then "Tekko_Sheet" else map -- only the colours differ
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(map), url(set .. "_Normal"), url(set .. "_Rough")
		if IMAGES[set .. "_Metal"] then
			s.MetalnessMap = url(set .. "_Metal")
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
		table.insert(waiting, name .. (if d.first then " (needed for part 1)" else ""))
		continue
	end
	local m, count = Instance.new("Model"), 0
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. d.id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local neon = NEON[raw.Name]
		local map = if raw.Name == "Body" then d.sheet or "Tekko_Sheet" elseif raw.Name == "Rooms" then "Room_Sheet" else nil
		assert(neon or map, name .. " has an unexpected part " .. raw.Name)
		count += 1
		local solid = raw.Name == "Body"
		local fit = if solid then d.fit else BOX
		-- Automatic: far away Roblox shows fewer triangles by itself
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = fit, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, solid, solid, solid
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
	if d.colours then -- _Red and _Green: the same model in other colours
		for _, colour in { "Red", "Green" } do
			local c = m:Clone()
			c.Name = name .. "_" .. colour
			local body = c:FindFirstChild("Body")
			body:FindFirstChildOfClass("SurfaceAppearance"):Destroy()
			appearance(body, "Tekko_Sheet_" .. colour)
			c.Parent = kit
		end
	end
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f, %d parts"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2, count))
end
table.sort(report)
table.sort(waiting)
return "ImportTekkoKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ")
