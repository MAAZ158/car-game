--!nocheck
-- Farmland: corn, farm buildings and their pictures. Run in EDIT mode in CarGame_MapV2 as the account that owns the uploads. Safe to run again.
-- Files: branch props, Assets/Props/Farm_Corn/Export and Assets/Props/Farm_Buildings/Export. Buildings go to ServerStorage.FarmKit, the corn to ReplicatedStorage.FarmCorn
-- (the corn stands only on every player's own screen: CornField.client.luau takes it from there).
assert(game.PlaceId == 101347881120570, "ImportFarmKit: wrong place, only CarGame_MapV2 (101347881120570)")
local MODELS = {
	Corn_Near_V1 = 0, -- Corn_Near_V1.fbx
	Corn_Near_V2 = 0,
	Corn_Near_V3 = 0,
	Corn_Mid_V1 = 0,
	Corn_Mid_V2 = 0,
	Corn_Far = 0,
	Corn_Flat_V1 = 0,
	Corn_Flat_V2 = 0,
	Farm_House = 0,
	Farm_Barn = 0,
	Farm_Silo = 0,
	Farm_WindPump = 0,
	Farm_Bale = 0,
	Farm_Shed = 0,
}
local PICTURES = {
	Corn_Leaf = 0, -- Corn_Leaf.png
	Corn_Leaf_Normal = 0,
	Corn_Leaf_Rough = 0,
	Corn_Card = 0,
	Corn_Row = 0,
	Corn_Top = 0,
	Farm_Wood = 0,
	Farm_Wood_Normal = 0,
	Farm_Wood_Rough = 0,
	Farm_Paint = 0,
	Farm_Paint_Normal = 0,
	Farm_Paint_Rough = 0,
	Farm_Red = 0,
	Farm_Red_Normal = 0,
	Farm_Red_Rough = 0,
	Farm_Tin = 0,
	Farm_Tin_Normal = 0,
	Farm_Tin_Rough = 0,
	Farm_Straw = 0,
	Farm_Straw_Normal = 0,
	Farm_Straw_Rough = 0,
}
local MATT = 121557467423193 -- Forest_Far/Export/Matt.png, uploaded already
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
			look(pic, if leaf then PICTURES.Corn_Leaf_Normal else nil, if leaf then PICTURES.Corn_Leaf_Rough else MATT, pic ~= "Corn_Top", tone).Parent = q
			q.Parent = corn
		end
	end
	m:Destroy()
end
table.sort(report)
local msg = "ImportFarmKit: " .. (if #report > 0 then table.concat(report, "; ") else "all there already") .. (" | %d corn pieces, %d buildings"):format(#corn:GetChildren(), #kit:GetChildren())
print(msg)
return msg
