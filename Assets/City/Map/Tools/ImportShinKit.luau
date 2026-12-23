--!nocheck
-- M4d: fills ServerStorage.ShinKit, the finished models that BuildShinbaya copies. Run in EDIT mode in CarGame_MapV2 as the account that owns the
-- uploads (they are private). A rerun only adds the models that are missing (delete one from the kit to remake it). Values come from each
-- model's Export/studio.json on branch props. The FBX files (1 m = 1 stud) arrive with their front at -Z and their pivot at the foot.
-- Every surface with the same pictures is a clone of one prototype: too many new SurfaceAppearances at once hit a rate limit and stay untextured
-- in the live game ("Failed to upload TexturePack" in the log). Clones keep their pack.
assert(game.PlaceId == 101347881120570, "ImportShinKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local IMAGES = {
	Glass = 107244870019708,
	Glass_Normal = 129703472615570,
	Glass_Rough = 71664749851337,
	Lattice = 76222939634160,
	Lattice_Normal = 102755558175214,
	Lattice_Rough = 71220319751172,
	Screen_A = 86211824683639,
	Screen_A_Normal = 132558172743183,
	Screen_A_Rough = 88958858706222,
	Screen_B = 114975102782677,
	Screen_C = 83910777819593,
	Screen_C_Normal = 82701427046034,
	Screen_C_Rough = 83135778560222,
	Sheet = 94210476574121,
	Sheet_B = 101943235588969,
	Sheet_C = 117391848053688,
	Sheet_Normal = 109644047633490,
	Sheet_Rough = 82036930257884,
	Store = 127799220425203,
	Store_Normal = 122086188771963,
	Store_Rough = 89348838158321,
	White = 97806609982054,
}
local SCREEN_GLOW = 0.5 -- EmissiveStrength of the screens; they glow day and night, no script switches them
local WARM, SHOP = Color3.fromRGB(255, 214, 160), Color3.fromRGB(150, 98, 56)
local WHITE, DARK = Color3.new(1, 1, 1), Color3.fromRGB(33, 34, 37)
local function building(id: number, more: { [string]: any }?)
	local def = { id = id, Body = { fit = "Box", solid = true, versions = true }, Windows = { neon = WARM }, Shops = { neon = SHOP }, Neon_A = { neon = WHITE }, Neon_B = { neon = WHITE } }
	for k, v in more or {} do
		def[k] = v
	end
	return def
end
local function screen(map: string, set: string?)
	return { map = map, set = set or map, glow = true }
end
local FOOT = { fit = "Hull", solid = true, map = "Lattice" }
local MODELS = {
	Shin_SlimShops = building(82880295038012),
	Shin_NeonShops = building(81648869585256),
	Shin_NeonCorner = building(96147816683474),
	Shin_NeonTower_V1 = building(86157795546802, { Screen = screen("Screen_A") }),
	Shin_NeonTower_V2 = building(119150684431053, { Screen = screen("Screen_B", "Screen_A") }),
	Shin_ScreenBlock = building(92821516940214, { Body = { fit = "Hull", solid = true, versions = true }, Screen = screen("Screen_C") }),
	Shin_GlassTower = building(119671345872056),
	Shin_Hotel = building(92954930038498),
	Shin_Office = building(70696099832623),
	Shin_DepartmentStore = building(108106510020124, { Screen = screen("Store"), Plants = { color = Color3.fromRGB(41, 76, 33) } }),
	Shin_SkyTower = building(89484879777488),
	Shin_Station = building(100438022443585, { Body = { fit = "PreciseConvexDecomposition", solid = true, versions = true }, Trim = { versions = true },
		Glass = { fit = "PreciseConvexDecomposition", solid = true, map = "Glass", clear = true } }),
	Shin_LatticeTower = { id = 88297348859149, Foot_1 = FOOT, Foot_2 = FOOT, Foot_3 = FOOT, Foot_4 = FOOT, Body = { map = "Lattice" }, Windows = { neon = WARM },
		Beacon = { neon = Color3.fromRGB(255, 40, 40) }, Neon_A = { neon = WHITE }, Neon_B = { neon = WHITE }, Neon_C = { neon = WHITE } },
}
local BANNERS = { 133086331024328, 71146021766824, 91568775646237, 71534046687024, 76141774901267, 123334674433125, 126726677172567, 132420603027082, 90948044971139, 78732670800140, 79701240769846, 119845104458646, 120684623470599 }
for i, id in BANNERS do -- Frame and Bracket have a one-colour palette, so a plain colour looks the same; Glow and Letters are coloured by BuildShinbaya
	MODELS["Shin_Banner_V" .. i] = { id = id, Frame = { color = DARK }, Bracket = { color = DARK }, Glow = { neon = Color3.fromRGB(230, 20, 15) }, Letters = { neon = WHITE } }
end

local function url(name: string): string
	return "rbxassetid://" .. assert(IMAGES[name], name)
end
local kit = store:FindFirstChild("ShinKit") or Instance.new("Folder")
kit.Name, kit.Parent = "ShinKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do -- a rerun clones the finished surfaces
	if s:IsA("SurfaceAppearance") then
		prototypes[s.ColorMap] = prototypes[s.ColorMap] or s
	end
end
local function appearance(p: MeshPart, name: string, d, map: string, set: string)
	local s = prototypes[url(map)]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(map), url(set .. "_Normal"), url(set .. "_Rough")
		if d.glow then
			s.EmissiveMaskContent, s.EmissiveStrength = Content.fromUri(url("White")), SCREEN_GLOW
		end
		if d.clear then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		prototypes[url(map)] = s
	end
	s.Name, s.Parent = name, p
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
		p.Anchored, p.CanTouch, p.CanCollide, p.CastShadow = true, false, d.solid == true, not d.clear
		p.Material, p.Color = if d.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, d.neon or d.color or WHITE
		if d.versions then
			for v, map in { A = "Sheet", B = "Sheet_B", C = "Sheet_C" } do
				appearance(p, "Sheet" .. v, d, map, "Sheet")
			end
		elseif d.map then
			appearance(p, "SurfaceAppearance", d, d.map, d.set or d.map)
			p.DoubleSided = d.clear == true
		end
		p.Parent = m
	end
	assert(count == want, name .. ": " .. count .. " parts of " .. want)
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	m.Parent = kit
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2))
end
table.sort(report)
return "ImportShinKit, added (W x D x H):\n" .. table.concat(report, "\n")
