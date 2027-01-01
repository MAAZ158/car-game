--!nocheck
-- Edit mode, CarGame_MapV2 only. Tags what FarHide.client.luau may leave out in the distance. Safe to run again; changes nothing but the tag and one attribute.
-- Not tagged: anything tall (it makes the skyline), roads, ground, plain parts that stand alone.
assert(game.PlaceId == 101347881120570, "TagFarHide: wrong place")
local CS = game:GetService("CollectionService")
local TAG = "FarHide"
local TREE, HOUSE, TALL = 900, 2500, 110 -- with 1500 whole houses popped up across the fields; studs from the camera; models higher than TALL always stay
for _, p in CS:GetTagged(TAG) do
	if not CS:HasTag(p, "SmallThing") and not p:FindFirstAncestor("MountainW") and not p:FindFirstAncestor("MountainM") and not p:FindFirstAncestor("MountainE") and not p:FindFirstAncestor("Bamboo") and not p:FindFirstAncestor("HanamoriForest") and not p:FindFirstAncestor("LakeForest") and not p:FindFirstAncestor("LakeShore") and not p:FindFirstAncestor("HanamoriStreets") and not p:FindFirstAncestor("Hanamori2") then -- the forest scripts set their own limits
		CS:RemoveTag(p, TAG)
		p:SetAttribute("FarAt", nil)
	end
end
local count, tall = {}, {}
local function tag(m, limit, group)
	local _, size = m:GetBoundingBox()
	if size.Y > TALL then
		tall[m.Name] = (tall[m.Name] or 0) + 1
		return
	end
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			CS:AddTag(p, TAG)
			p:SetAttribute("FarAt", limit)
			count[group] = (count[group] or 0) + 1
		end
	end
end
for _, m in workspace.City:GetDescendants() do
	if m:IsA("Model") and (m.Name == "Zelkova_Tree_V3" or m.Name == "Gin_Tree" or ((m.Name == "Maple_Tree" or m.Name == "Pine_Tree") and (m:FindFirstAncestor("Nishi") or m:FindFirstAncestor("Kita")) ~= nil)) then
		tag(m, TREE, "trees")
	end
end
for _, m in workspace.City.Ginmon:GetDescendants() do
	if m:IsA("Model") and m.Name:sub(1, 4) == "Gin_" and m.Name ~= "Gin_Tree" then
		tag(m, HOUSE, "Ginmon")
	end
end
for _, p in workspace.City.Ginmon:GetChildren() do -- the big wall signs are loose parts: without their house they would hang in the air
	if p:IsA("BasePart") and (p.Name == "Panels" or p.Name == "PanelFrame") then
		CS:AddTag(p, TAG)
		p:SetAttribute("FarAt", HOUSE)
		count.signs = (count.signs or 0) + 1
	end
end
local kita = workspace.City:FindFirstChild("Kita")
kita = kita and kita:FindFirstChild("Buildings")
for _, m in if kita then kita:GetChildren() else {} do -- the small houses; inn, tower, bath house, music hall and arcade always stay
	local n = m.Name
	if m:IsA("Model") and (n:find("^Kita_House") or n:find("^Kita_HillHouse") or n:find("^Kita_Bar_") or n:find("^Kiri_")) and n ~= "Kiri_TempleHall" then
		tag(m, HOUSE, "Kita")
	end
end
local lines = workspace.City:FindFirstChild("Kita") and workspace.City.Kita:FindFirstChild("Streets")
for _, p in if lines then lines:GetChildren() else {} do
	if p.Name == "RoadLine" then
		CS:AddTag(p, TAG)
		p:SetAttribute("FarAt", 800)
		count.lines = (count.lines or 0) + 1
	end
end
local list = {}
for k, n in count do
	table.insert(list, k .. " " .. n)
end
local high = {}
for k, n in tall do
	table.insert(high, k .. " " .. n)
end
print("TagFarHide: parts tagged: " .. table.concat(list, ", ") .. "; too tall, always shown: " .. (if #high > 0 then table.concat(high, ", ") else "none"))
