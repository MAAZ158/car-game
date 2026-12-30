--!nocheck
-- Fills ServerStorage.ForestKit, the trees of the sakura forests. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads (private).
-- Ids that are 0 have to be filled in after uploading; a model without an id is left out and listed. A rerun only adds what is missing.
-- FBX files: branch props, Assets/Props/<Tree>/Export, 1 m = 1 stud, pivot at the foot.
assert(game.PlaceId == 101347881120570, "ImportForestKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local PETAL = 131217848704892 -- Sakura_Petal/Export/Sakura_Petal.png
local SCATTER = 88090421572172 -- Sakura_Petal/Export/Petal_Scatter.png
local MORE = { FewPicture = 84731945724259, RarePicture = 86270776149139, PatchPicture = 85744202042169 } -- Sakura_Petal/Export/Petal_Few.png, Petal_Rare.png, Petal_Patch.png
local IMAGES = {
	-- already uploaded (ImportKiriKit, ImportMidKit); same files
	Sakura_Bark = 89074836438961,
	Sakura_Bark_Normal = 79506462265751,
	Sakura_Bark_Rough = 135375627948259,
	Sakura_Leaves = 111329430751835,
	Sakura_Leaves_Normal = 135741614675561,
	Sakura_Leaves_Rough = 71220362378274,
	Pine_Bark = 86524546133917,
	Pine_Bark_Normal = 96556357271562,
	Pine_Bark_Rough = 114185250730852,
	Pine_Leaves = 123731684216676,
	Pine_Leaves_Normal = 87921753660656,
	Pine_Leaves_Rough = 97154185288736,
	Zelkova_Bark = 103815415813254,
	Zelkova_Bark_Normal = 87190396951760,
	Zelkova_Bark_Rough = 75522901140483,
	Zelkova_Leaves = 116053820469357,
	Zelkova_Leaves_Normal = 126935623879345,
	Zelkova_Leaves_Rough = 111547491458412,
	-- Sakura_Tree_B/Export: Sakura_B_Leaves_Pale, Sakura_B_Leaves_Soft (colours only)
	Sakura_Leaves_Pale = 127039054425505,
	Sakura_Leaves_Soft = 129020198368720,
	-- Cedar_Tree/Export: Cedar_Bark..., Cedar_Leaves...
	Cedar_Bark = 75866308270960,
	Cedar_Bark_Normal = 120068532336121,
	Cedar_Bark_Rough = 92406559837831,
	Cedar_Leaves = 71919946657505,
	Cedar_Leaves_Normal = 105345323241213,
	Cedar_Leaves_Rough = 130062335631328,
	-- Bush_Round/Export: Bush_Sheet_LightFlowers (as Bush_Leaves), Bush_Sheet_Normal, Bush_Sheet_Rough
	Bush_Leaves = 140466410417411,
	Bush_Leaves_Normal = 123648334741005,
	Bush_Leaves_Rough = 105635225645299,
	-- Shore_Rocks/Export: Shore_Rock, Shore_Rock_Normal, Shore_Rock_Rough (one picture for all three)
	Rock_Body = 79824787796661,
	Rock_Body_Normal = 91286342057307,
	Rock_Body_Rough = 109580010586710,
}
local MODELS = { -- file name; the blossoms of the cherry trees come in three tints: _T1 nearly white, _T2 pale pink, _T3 deeper pink
	Sakura_Tree_B_V1 = { id = 111629352244781, look = "Sakura", tints = true }, -- up already (KiriKit)
	Sakura_Tree_B_V2 = { id = 105386591255358, look = "Sakura", tints = true },
	Sakura_Tree_B_V3 = { id = 103950057903139, look = "Sakura", tints = true },
	Sakura_Tree_B_V1_LOD = { id = 93503170200042, look = "Sakura", tints = true },
	Sakura_Tree_B_V2_LOD = { id = 79394151602035, look = "Sakura", tints = true },
	Sakura_Tree_B_V3_LOD = { id = 137440564927438, look = "Sakura", tints = true },
	Cedar_Tree_V2_LOD = { id = 71526659742253, look = "Cedar" },
	Zelkova_Tree_V1_LOD = { id = 99051094418357, look = "Zelkova" },
	Pine_Tree_V1_LOD = { id = 94345312824533, look = "Pine" },
	Bush_Hedge_V1 = { id = 89157025265852, look = "Bush" },
	Bush_Round = { id = 82644534269805, look = "Bush" },
	Bush_Azalea_V2 = { id = 87946965897306, look = "Bush" },
	-- the lake (S2): trees by fractal branching with the bark and blossom pictures above; shore pieces
	Sakura_Fractal_V1 = { id = 96359091332103, look = "Sakura", tints = true },
	Sakura_Fractal_V1_LOD = { id = 118624644339901, look = "Sakura", tints = true },
	Sakura_Fractal_V2 = { id = 91608604685766, look = "Sakura", tints = true },
	Sakura_Fractal_V2_LOD = { id = 104927105422990, look = "Sakura", tints = true },
	Sakura_Fractal_V3 = { id = 107750674445565, look = "Sakura", tints = true },
	Sakura_Fractal_V3_LOD = { id = 77392701743687, look = "Sakura", tints = true },
	Shore_Rocks_V1 = { id = 76172149524405, look = "Rock" },
	Shore_Rocks_V2 = { id = 127486704829867, look = "Rock" },
	Shore_Rocks_V3 = { id = 129119036114841, look = "Rock" },
	Shore_Reeds_V1 = { id = 73899137673069, look = "Plain" },
	Shore_Reeds_V2 = { id = 71776061972217, look = "Plain" },
	Water_Lilies = { id = 101974186092501, look = "Plain" },
}
local TINT = { -- picture and a colour that multiplies it
	{ "Sakura_Leaves_Pale", Color3.fromRGB(255, 255, 255) },
	{ "Sakura_Leaves_Soft", Color3.fromRGB(255, 255, 255) },
	{ "Sakura_Leaves_Soft", Color3.fromRGB(255, 226, 236) },
}
-- parts without pictures: only a colour (their palette files are not needed)
local PLAIN = {
	Blades = Color3.fromRGB(96, 128, 58),
	Dry = Color3.fromRGB(160, 132, 82),
	Leaves = Color3.fromRGB(74, 118, 62),
	Flowers = Color3.fromRGB(244, 190, 212),
}
local CROWN = { Blossom = true, Leaves = true, Needles = true, Bush = true }
local kit = store:FindFirstChild("ForestKit") or Instance.new("Folder")
kit.Name, kit.Parent = "ForestKit", store
if PETAL > 0 then
	kit:SetAttribute("PetalPicture", "rbxassetid://" .. PETAL)
end
if SCATTER > 0 then
	kit:SetAttribute("ScatterPicture", "rbxassetid://" .. SCATTER)
end
for name, id in MORE do
	if id > 0 then
		kit:SetAttribute(name, "rbxassetid://" .. id)
	end
end
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name)
	local id = IMAGES[name]
	assert(id and id > 0, "ImportForestKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p, map, tint, n) -- the same pictures and tint: clones of one prototype
	local key = if tint then map .. "_T" .. n else map
	local s = prototypes[key]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = key
		local set = map:gsub("_Pale$", ""):gsub("_Soft$", "") -- the paler ones share the other maps
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(map), url(set .. "_Normal"), url(set .. "_Rough")
		if map:find("Leaves") then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		if tint then
			s.Color = tint
		end
		prototypes[key] = s
	end
	s.Parent = p
end
local report, waiting = {}, {}
for name, d in MODELS do
	if kit:FindFirstChild(name) or kit:FindFirstChild(name .. "_T1") then
		continue
	elseif d.id == 0 then
		table.insert(waiting, name)
		continue
	end
	local m = Instance.new("Model")
	for _, raw in game:GetObjects("rbxassetid://" .. d.id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local plain = d.look == "Plain" and PLAIN[raw.Name]
		local crown, trunk = not plain and CROWN[raw.Name], raw.Name == "Trunk" or raw.Name == "Body"
		assert(plain or crown or trunk or raw.Name == "Branches", name .. " has an unexpected part " .. raw.Name)
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), {
			CollisionFidelity = if trunk then Enum.CollisionFidelity.Hull else Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Automatic,
		})
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery = true, false, trunk, trunk
		p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, plain or Color3.new(1, 1, 1), crown == true or plain ~= false
		if not plain and not (crown and d.tints) then
			appearance(p, d.look .. (if crown then "_Leaves" elseif raw.Name == "Body" then "_Body" else "_Bark"))
		end
		p.Parent = m
	end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	for n = 1, if d.tints then 3 else 1 do
		local c = m:Clone()
		c.Name = if d.tints then name .. "_T" .. n else name
		if d.tints then
			appearance(c.Blossom, TINT[n][1], TINT[n][2], n)
		end
		c.Parent = kit
	end
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2))
end
table.sort(report)
return "ImportForestKit, added (W x D x H):\n" .. table.concat(report, "\n") .. "\nwithout id: " .. table.concat(waiting, ", ") .. "\npetal pictures: " .. (kit:GetAttribute("PetalPicture") or "none") .. ", " .. (kit:GetAttribute("ScatterPicture") or "none")
