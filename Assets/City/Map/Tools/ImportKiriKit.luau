--!nocheck
-- M4a: makes ServerStorage.KiriKit, the finished models that BuildKiriBuildings copies. Run in EDIT mode in CarGame_MapV2 as the account that
-- owns the uploads (they are private). A rerun replaces the kit. Values come from each model's Export/studio.json on branch props.
-- The FBX files (1 m = 1 stud) arrive with their front at -Z and their pivot at the foot, so they are only scaled, never turned.
-- Afterwards look for "Failed to upload TexturePack" in the log: too many new SurfaceAppearances at once hit a rate limit, and those stay
-- untextured in the live game. Copy a finished SurfaceAppearance (same maps) over them; clones keep their pack.
assert(game.PlaceId == 101347881120570, "ImportKiriKit: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, Assets, store = game:GetService("CollectionService"), game:GetService("AssetService"), game:GetService("ServerStorage")
local IMAGES = {
	Sheet = 99305695074875, Sheet_B = 77749507831339, Sheet_C = 133748911628087, Sheet_Normal = 137610455886599, Sheet_Rough = 123220771312633,
	Lamp = 102764150036188, Lamp_Normal = 137303382447434, Lamp_Rough = 83555023020291,
	Mark = 130128479744363, Mark_Normal = 114146817464986, Mark_Rough = 124992947443868,
	Vending = 101541108494132, Vending_Normal = 90684218035916, Vending_Rough = 88158681698917,
	Sign = 100595421700870, Sign_Normal = 114146817464986, Sign_Rough = 116717415938334, -- the same flat normal map as Mark
}
local WARM = Color3.fromRGB(255, 204, 128)
local function body(collision: string?)
	return { fit = collision or "Box", solid = true, map = "Sheet", versions = true }
end
local function windows(color: Color3?)
	return { neon = color or WARM }
end
local function tinted(r: number, g: number, b: number) -- the script tints an Awning again, per building
	return { map = "Sheet", tint = Color3.fromRGB(r, g, b) }
end
local MODELS = {
	Kiri_Shop = { id = 72215088301408, Body = body(), Windows = windows(), Awning = tinted(33, 41, 69) },
	Kiri_RowHouse = { id = 130308863226410, Body = body(), Windows = windows() },
	Kiri_CornerStore = { id = 79371393570208, Body = body(), Windows = windows(Color3.fromRGB(255, 224, 168)), Awning = tinted(13, 87, 41) },
	Kiri_OldHouse = { id = 136552070084921, Body = body("PreciseConvexDecomposition"), Windows = windows() },
	Kiri_ModernHouse = { id = 127422269226537, Body = body(), Windows = windows(), Siding = tinted(79, 74, 71) },
	Kiri_Apartment = { id = 101132838206157, Body = body(), Windows = windows() },
	Kiri_Storehouse = { id = 94626948440023, Body = body(), Windows = windows(), box = Vector3.new(18, 22, 24) },
	Kiri_VendingMachine = { id = 139196682717192, Body = { solid = true, map = "Vending" }, -- yellow; lit day and night
		Light = { neon = Color3.fromRGB(255, 230, 184), range = 14, brightness = 1 }, Mark = { map = "Sign", clear = true } },
	Kiri_Lamp_DoubleArm = { id = 76077248950474, Body = { fit = "PreciseConvexDecomposition", solid = true, map = "Lamp" },
		Light = { neon = Color3.fromRGB(255, 204, 133), range = 32, brightness = 1.6, street = true } },
	Kiri_Lantern_Chochin = { id = 107669850878631, Body = { fit = "Hull", solid = true, map = "Lamp" },
		Light = { neon = Color3.fromRGB(255, 204, 133), range = 16, brightness = 1, street = true }, Mark = { map = "Mark", clear = true } },
}
local function url(name: string): string
	return "rbxassetid://" .. assert(IMAGES[name], name)
end
local function appearance(p: MeshPart, name: string, map: string, set: string, color: Color3?)
	local s = Instance.new("SurfaceAppearance")
	s.Name = name
	s.ColorMap, s.NormalMap, s.RoughnessMap = url(map), url(set .. "_Normal"), url(set .. "_Rough")
	if color then
		s.Color = color
	end
	s.Parent = p
	return s
end

local old = store:FindFirstChild("KiriKit")
local kit = Instance.new("Folder")
kit.Name = "KiriKit"
local report = {}
for name, def in MODELS do
	local src = game:GetObjects("rbxassetid://" .. def.id)[1]
	local m = Instance.new("Model")
	m.Name = name
	for _, raw in src:GetChildren() do
		local d = assert(def[raw.Name], name .. " has an unexpected part " .. raw.Name)
		-- CollisionFidelity can't be changed on an existing MeshPart (it is ignored without an error), so the part is made anew
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity[d.fit or "Box"] })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CastShadow = true, false, d.solid == true, not d.clear
		p.Material, p.Color = if d.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, d.neon or Color3.new(1, 1, 1)
		if d.versions then
			for v, map in { A = "Sheet", B = "Sheet_B", C = "Sheet_C" } do
				appearance(p, "Sheet" .. v, map, "Sheet")
			end
		elseif d.map then
			local s = appearance(p, "SurfaceAppearance", d.map, d.map, d.tint)
			if d.clear then
				s.AlphaMode, p.DoubleSided = Enum.AlphaMode.Transparency, true
			end
		end
		if d.range then
			local l = Instance.new("PointLight")
			l.Range, l.Brightness, l.Color, l.Parent = d.range, d.brightness, d.neon, p
		end
		if d.street then -- LightingController switches the tagged part itself, not the model
			p:SetAttribute("NeonColor", d.neon)
			CS:AddTag(p, "StreetLight")
		end
		p.Parent = m
	end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	if def.box then -- its door roof would stretch the mesh's own box out over the pavement
		m.Body.CanCollide = false
		local c = Instance.new("Part")
		c.Name, c.Size, c.CFrame = "Collider", def.box, CFrame.new(0, def.box.Y / 2, 0)
		c.Anchored, c.CanTouch, c.CastShadow, c.Transparency = true, false, false, 1
		c.Parent = m
	end
	if def.Windows then
		CS:AddTag(m, "KiriBuilding")
	end
	m.Parent = kit
	local s = m:GetExtentsSize()
	table.insert(report, ("%s %.1f x %.1f x %.1f"):format(name, s.X, s.Z, s.Y))
end
if old then
	old:Destroy()
end
kit.Parent = store
return "ImportKiriKit (W x D x H): " .. table.concat(report, ", ")
