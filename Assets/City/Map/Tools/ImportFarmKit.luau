--!nocheck
-- Farmland: corn, farm buildings and their pictures. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Safe to run again.
-- Files: branch props, Assets/Props/Farm_Corn/Export and Assets/Props/Farm_Buildings/Export. Buildings go to ServerStorage.FarmKit, the corn to ReplicatedStorage.FarmCorn
-- (the corn stands only on every player's own screen: CornField.client.luau takes it from there).
assert(game.PlaceId == 101347881120570, "ImportFarmKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODELS = {
	Corn_Near_V1 = 82291554484193, -- Corn_Near_V1.fbx
	Corn_Near_V2 = 96279106433699,
	Corn_Near_V3 = 85022321932618,
	Corn_Mid_V1 = 112891534571683,
	Corn_Mid_V2 = 119700870783734,
	Corn_Far = 138360139895470,
	Corn_Flat_V1 = 137512128473864,
	Corn_Flat_V2 = 84569064112513,
	Farm_House = 83806009021613,
	Farm_Barn = 81428218840930,
	Farm_Silo = 70937988766648,
	Farm_WindPump = 106697595899614,
	Farm_Bale = 71711706777828,
	Farm_Shed = 119008913336209,
}
local PICTURES = {
	Corn_Leaf = 99314556579089, -- Corn_Leaf.png
	Corn_Leaf_Normal = 94460122686779,
	Corn_Leaf_Rough = 71203352007341,
	Corn_Card = 102022796992543,
	Corn_Row = 70823591066339,
	Corn_Top = 97374413010027,
	Farm_Wood = 104098453317285,
	Farm_Wood_Normal = 107998041190822,
	Farm_Wood_Rough = 106304509754026,
	Farm_Paint = 72090797092065,
	Farm_Paint_Normal = 96097345621550,
	Farm_Paint_Rough = 75647421012659,
	Farm_Red = 84417847313575,
	Farm_Red_Normal = 137937328910037,
	Farm_Red_Rough = 122703279299885,
	Farm_Tin = 72090262899348,
	Farm_Tin_Normal = 121094360370081,
	Farm_Tin_Rough = 78823552886606,
	Farm_Straw = 88031102716858,
	Farm_Straw_Normal = 90223668899510,
	Farm_Straw_Rough = 135269635656747,
}
-- Not Forest_Far's Matt.png for the cards: fully rough leaves turn white towards the low sun
for _, list in { MODELS, PICTURES } do
	for name, id in list do
		assert(id > 0, "ImportFarmKit: fill in the id of " .. name)
	end
end
local store, Assets, RS = game:GetService("ServerStorage"), game:GetService("AssetService"), game:GetService("ReplicatedStorage")
local M, rgb = Enum.Material, Color3.fromRGB
local function folder(name, parent)
	local f = parent:FindFirstChild(name) or Instance.new("Folder")
	f.Name, f.Parent = name, parent
	return f
end
local kit, corn = folder("FarmKit", store), folder("FarmCorn", RS)
local function look(name, normal, rough, alpha, colour)
	local s = Instance.new("SurfaceAppearance")
	s.Name, s.ColorMap, s.RoughnessMap = name, "rbxassetid://" .. PICTURES[name], "rbxassetid://" .. rough
	if normal then
		s.NormalMap = "rbxassetid://" .. normal
	end
	s.AlphaMode, s.Color = if alpha then Enum.AlphaMode.Transparency else Enum.AlphaMode.Overlay, colour or Color3.new(1, 1, 1)
	return s
end
-- three tones, so that the field is never one flat colour
local TONES = { rgb(255, 250, 236), rgb(240, 226, 190), rgb(222, 224, 196) }
local PLAIN = { Stone = { M.Cobblestone, rgb(122, 114, 104) }, Glass = { M.Glass, rgb(30, 34, 38) }, Glow = { M.Neon, rgb(222, 158, 86) } }
local report = {}
for name, id in MODELS do
	local isCorn = name:sub(1, 5) == "Corn_"
	local home = if isCorn then corn else kit
	if home:FindFirstChild(name) or home:FindFirstChild(name .. "_1") then
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	for _, raw in game:GetObjects("rbxassetid://" .. id)[1]:GetDescendants() do
		if raw:IsA("MeshPart") then
			local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic })
			p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
			p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery = true, false, false, false -- what cars hit are plain boxes: BuildFarmland
			p.Material, p.Color = M.SmoothPlastic, Color3.new(1, 1, 1)
			local plain = PLAIN[p.Name]
			if plain then
				p.Material, p.Color = plain[1], plain[2]
			elseif not isCorn then
				local pic = p.Name:match("^(Farm_%a+)_")
				look(pic, PICTURES[pic .. "_Normal"], PICTURES[pic .. "_Rough"]).Parent = p
				p.DoubleSided = pic == "Farm_Tin" or name == "Farm_Shed"
			end
			p.Parent = m
		end
	end
	assert(#m:GetChildren() > 0, name .. ": no mesh in the file")
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	local cf, size = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, size.X, size.Z, size.Y, cf.Y - size.Y / 2))
	if not isCorn then
		m.Parent = kit
		continue
	end
	for _, p in m:GetChildren() do
		local pic = if p.Name == "Rows" then "Corn_Row" elseif p.Name == "Top" then "Corn_Top" elseif name:find("Mid") then "Corn_Card" else "Corn_Leaf"
		local leaf = pic == "Corn_Leaf"
		for k, tone in TONES do
			local q = p:Clone()
			q.Name = (if p.Name == "Top" then "Corn_Top" else name) .. "_" .. k
			q:SetAttribute("Center", p.Position) -- from the foot of the plant
			q.DoubleSided, q.CastShadow = pic ~= "Corn_Top", leaf and not name:find("Flat")
			look(pic, if pic ~= "Corn_Top" then PICTURES.Corn_Leaf_Normal else nil, PICTURES.Corn_Leaf_Rough, pic ~= "Corn_Top", tone).Parent = q
			q.Parent = corn
		end
	end
	m:Destroy()
end
table.sort(report)
local msg = "ImportFarmKit: " .. (if #report > 0 then table.concat(report, "; ") else "all there already") .. (" | %d corn pieces, %d buildings"):format(#corn:GetChildren(), #kit:GetChildren())
print(msg)
return msg
