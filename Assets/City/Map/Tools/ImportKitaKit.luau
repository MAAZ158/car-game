--!nocheck
-- Fills ServerStorage.KitaKit, the models of Kita. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Name>/Export, 1 m = 1 stud, front at -Z, pivot at the foot. *_Palette pictures are not needed.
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
	-- the shared sheet: upload ONCE, from Kita_Inn/Export (newest copy, it also fits Kita_House, _House_B, _HillHouse and _Bar)
	Kita_Sheet = 75197100532783,
	Kita_Sheet_Normal = 119770660200646,
	Kita_Sheet_Rough = 90997143428869,
	Kita_Sheet_Metal = 138198751744116,
	Kita_Sheet_Emissive = 101734828062931,
	-- other colours of the same sheet: Kita_House/Export
	Kita_Sheet_Honey = 118331333084438,
	Kita_Sheet_Cream = 81078886784603,
	-- Kita_BathHouse/Export
	Kita_Bath_Sheet = 128247634205711,
	Kita_Bath_Sheet_Normal = 112227944322717,
	Kita_Bath_Sheet_Rough = 112681346326970,
	Kita_Bath_Sheet_Metal = 133371564401545,
	Kita_Bath_Sheet_Emissive = 121023859413604,
	-- Kita_MusicHall/Export
	Kita_Hall_Sheet = 98025230838158,
	Kita_Hall_Sheet_Normal = 78722637844488,
	Kita_Hall_Sheet_Rough = 111313704935591,
	Kita_Hall_Sheet_Metal = 106890765708861,
	Kita_Hall_Sheet_Emissive = 109473142624285,
	-- Kita_TeaHouse/Export
	Kita_Tea_Sheet = 92609629006280,
	Kita_Tea_Sheet_Normal = 100646208177889,
	Kita_Tea_Sheet_Rough = 79516890955939,
	Kita_Tea_Sheet_Metal = 111715977522360,
	Kita_Tea_Sheet_Emissive = 75179009362957,
	-- already uploaded for Ginmon (ImportGinKit); same files
	Room_Sheet = 74388306608705,
	Room_Sheet_Normal = 139904433271296,
	Room_Sheet_Rough = 114061933087738,
	Room_Sheet_Metal = 85822822180054,
	Room_Sheet_Emissive = 83389629285006,
}
local BOX, PRECISE = Enum.CollisionFidelity.Box, Enum.CollisionFidelity.PreciseConvexDecomposition
-- glow of the lit windows: strength, tint (the same by day and night). Amber turns pink and red walls orange, so those houses get the paler one
local AMBER, PALE, ROOM = { 0.3, Color3.fromRGB(255, 200, 125) }, { 0.2, Color3.fromRGB(255, 235, 214) }, { 0.2, Color3.fromRGB(255, 214, 158) }
local MODELS = { -- file name on branch props = name in the kit; ghost = parts without collision
	Kita_TunnelGate = { id = 122885827839767, fit = BOX, sheet = "Kita_TunnelGate_Colours", ghost = { Top = true } },
	Kita_LanternPost = { id = 90989061720358, fit = BOX, sheet = "Kita_LanternPost_Colours" },
	Kita_RedBridge = { id = 136806086187751, fit = PRECISE, sheet = "Kita_RedBridge_Colours" },
	Kita_House_V1 = { id = 118869100473598, fit = BOX, sheet = "Kita_Sheet", glow = AMBER, colours = { "Honey", "Cream" } },
	Kita_House_V2 = { id = 120800076350240, fit = BOX, sheet = "Kita_Sheet", glow = AMBER, colours = { "Honey", "Cream" } },
	Kita_House_B = { id = 111331386077769, fit = BOX, sheet = "Kita_Sheet", glow = AMBER, colours = { "Honey", "Cream" } },
	Kita_HillHouse = { id = 130044842805677, fit = BOX, centre = true --[[ the file's origin lies 13 studs beside the middle ]], sheet = "Kita_Sheet", glow = AMBER, colours = { "Honey" } },
	Kita_Bar_V1 = { id = 96027402897156, fit = PRECISE, sheet = "Kita_Sheet", glow = AMBER, rooms = "Room_Sheet", colours = { "Honey" } },
	Kita_Bar_V2 = { id = 89845233551089, fit = PRECISE, sheet = "Kita_Sheet", glow = AMBER, rooms = "Room_Sheet", colours = { "Honey" } },
	Kita_Inn = { id = 82577987153811, fit = PRECISE, sheet = "Kita_Sheet", glow = AMBER, rooms = "Room_Sheet", ghost = { Lanterns = true } },
	Kita_Arcade = { id = 82598959246792, fit = PRECISE, sheet = "Kita_Sheet", glow = AMBER, rooms = "Room_Sheet" },
	Kita_Salon = { id = 101950809951509, fit = PRECISE, sheet = "Kita_Sheet", glow = PALE, rooms = "Room_Sheet" },
	Kita_FireTower = { id = 71262327621691, fit = PRECISE, sheet = "Kita_Sheet", glow = PALE },
	Kita_BathHouse = { id = 131158949893660, fit = PRECISE, sheet = "Kita_Sheet", glow = PALE, rooms = "Kita_Bath_Sheet" },
	Kita_MusicHall = { id = 106269751884042, fit = PRECISE, sheet = "Kita_Hall_Sheet", glow = { 0.05, Color3.fromRGB(255, 243, 225) }, rooms = "Kita_Hall_Sheet", roomGlow = { 0.3, Color3.fromRGB(255, 243, 225) } },
	Kita_TeaHouse = { id = 77085825167395, fit = PRECISE, sheet = "Kita_Sheet", glow = PALE, rooms = "Kita_Tea_Sheet" },
}
local RGB = Color3.fromRGB
local NEON = { Lamps = RGB(255, 190, 110), Neon_Pink = RGB(255, 70, 180), Neon_Cyan = RGB(51, 217, 242), Neon_Red = RGB(255, 41, 31) }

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
local function appearance(p, map, glow) -- surfaces with the same pictures are clones of one prototype (rate limit, see ImportShinKit)
	local key = if glow then ("%s %.2f %s"):format(map, glow[1], glow[2]:ToHex()) else map
	local s = prototypes[key]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = key
		local set = if map == "Kita_Sheet_Honey" or map == "Kita_Sheet_Cream" then "Kita_Sheet" else map -- only the colours differ
		s.ColorMap, s.NormalMap, s.RoughnessMap, s.MetalnessMap = url(map), url(set .. "_Normal"), url(set .. "_Rough"), url(set .. "_Metal")
		if glow then
			s.EmissiveMaskContent, s.EmissiveStrength, s.EmissiveTint = Content.fromUri(url(set .. "_Emissive")), glow[1], glow[2]
		end
		prototypes[key] = s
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
		local room = raw.Name == "Rooms"
		local map = if neon then nil elseif room then d.rooms else d.sheet
		assert(neon or map, name .. " has an unexpected part " .. raw.Name)
		count += 1
		local solid = not neon and not room and not (d.ghost and d.ghost[raw.Name])
		local fit = if solid then d.fit else BOX
		-- Automatic: far away Roblox shows fewer triangles by itself
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = fit, RenderFidelity = Enum.RenderFidelity.Automatic })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, solid, solid, not neon and not room
		if neon then
			p.Material, p.Color = Enum.Material.Neon, neon
		else
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, WHITE, false
			appearance(p, map, if room then d.roomGlow or ROOM else d.glow)
		end
		p.Parent = m
	end
	local mid = m:GetBoundingBox().Position
	m.WorldPivot = if d.centre then CFrame.new(mid.X, 0, mid.Z) else CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	for _, colour in d.colours or {} do -- the same model in other woods: Kita_House_V1_Honey ...
		local c = m:Clone()
		c.Name = name .. "_" .. colour
		local b = c:FindFirstChild("Body")
		b:FindFirstChildOfClass("SurfaceAppearance"):Destroy()
		appearance(b, "Kita_Sheet_" .. colour, d.glow)
		c.Parent = kit
	end
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f, %d parts"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2, count))
end
table.sort(report)
table.sort(waiting)
return "ImportKitaKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ")
