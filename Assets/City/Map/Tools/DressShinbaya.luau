--!nocheck
-- Shinbaya gets its new fronts. Run in EDIT mode in CarGame_MapV2, after ImportTokyoKit. No building is moved, added or taken away: every model keeps its place, name, tags, foundation and
-- streaming; only what it shows is exchanged. The old parts go to ServerStorage.ShinbayaOld, UNDO = true puts every one of them back.
-- The special buildings stay as they are: sky tower, lattice tower, station, department store, screen blocks. Safe to run again (dresses only what isn't dressed yet).
-- After a rerun of BuildShinbaya run it again; ShinbayaOld is then worthless and is renamed.
local TRIAL = false -- true: only within 320 studs of Shinbaya Lane 39, to look at it first
local UNDO = false
local TRIAL_AT, TRIAL_R = Vector3.new(1420, 16, 780), 320
assert(game.PlaceId == 101347881120570, "DressShinbaya: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, store = game:GetService("CollectionService"), game:GetService("ServerStorage")
local KINDS = { -- look, number of versions, details visible to (studs), depth of the front from the middle
	Shin_SlimShops = { "Slim", 6, 450, 19 }, Shin_NeonShops = { "Shops", 5, 500, 23 }, Shin_NeonCorner = { "Corner", 4, 550, 22 }, Shin_Hotel = { "Hotel", 3, 600, 23 },
	Shin_Office = { "Office", 3, 700, 28 }, Shin_NeonTower_V1 = { "Tower", 3, 900, 32 }, Shin_NeonTower_V2 = { "Tower", 3, 900, 32 }, Shin_GlassTower = { "High", 2, 1100, 40 },
}
-- Places (x, z of the building) where not every look fits: an awning or sign would hang lower than 9 over a lane, or reach into the train's way. Only these looks there; "T": without the far signs
local ONLY = {
	["2559,1740"] = { "Corner", 3 }, ["2875,2358"] = { "Office", 3 }, ["2476,410"] = { "TowerT", 1, 2 }, ["2641,917"] = { "ShopsT", 2, 4, 5 }, ["2517,1903"] = { "Hotel", 1 },
	["860,197"] = { "Tower", 1, 3 }, ["2438,1755"] = { "OfficeT", 2, 3 }, ["2693,1241"] = { "ShopsT", 2, 4, 5 }, ["2671,1560"] = { "ShopsT", 2, 4, 5 }, ["1259,2481"] = { "Slim", 1, 2, 4, 5, 6 },
	["1571,370"] = { "Tower", 1, 2 }, ["2772,1422"] = { "TowerT", 1, 2 }, ["2599,1398"] = { "TowerT", 1, 2 }, ["1222,2477"] = { "Hotel", 2, 3 }, ["2995,2390"] = { "Hotel", 3 },
	["2619,-14"] = { "HighT", 1 }, ["2580,1337"] = { "OfficeT", 2, 3 }, ["2483,569"] = { "TowerT", 1, 2 }, ["2645,1516"] = { "TowerT", 1, 2 }, ["2745,1378"] = { "ShopsT", 2, 4, 5 },
}
local city = CS:GetTagged("MapV2Shinbaya")[1]
assert(city, "DressShinbaya: no Shinbaya")
local old = store:FindFirstChild("ShinbayaOld")
if UNDO then
	assert(old, "DressShinbaya: nothing to put back")
	local back, lost = 0, 0
	for _, box in old:GetChildren() do
		local m = box:FindFirstChild("Of") and box.Of.Value
		if not (m and m:IsDescendantOf(workspace)) then
			lost += 1
			continue
		end
		for _, x in m:GetChildren() do
			if x:GetAttribute("Tokyo") then
				x:Destroy()
			end
		end
		for _, x in box:GetChildren() do
			if x.Name ~= "Of" then
				x.Parent = m
			end
		end
		m:SetAttribute("Dressed", nil)
		m:SetAttribute("Shop", nil)
		CS:RemoveTag(m, "TokyoShop")
		box:Destroy()
		back += 1
	end
	if lost == 0 then
		old:Destroy()
	end
	return ("DressShinbaya: %d put back, %d without their building"):format(back, lost)
end
local kit = assert(store:FindFirstChild("TokyoKit"), "DressShinbaya: no TokyoKit (ImportTokyoKit)")
if old then -- of a Shinbaya that was built anew since?
	local first = old:GetChildren()[1]
	if first and not (first.Of.Value and first.Of.Value:IsDescendantOf(workspace)) then
		old.Name, old = "ShinbayaOld_Before", nil
	end
end
if not old then
	old = Instance.new("Folder")
	old.Name, old.Parent = "ShinbayaOld", store
end
local list = {}
for _, m in CS:GetTagged("ShinBuilding") do
	if KINDS[m.Name] and m:IsDescendantOf(city) and not m:GetAttribute("Dressed") and (not TRIAL or (m:GetPivot().Position - TRIAL_AT).Magnitude < TRIAL_R) then
		table.insert(list, m)
	end
end
-- neighbours never get the same look: each takes the version that is farthest away, the order comes from the place, so it's the same every time
table.sort(list, function(a, b)
	local p, q = a:GetPivot().Position, b:GetPivot().Position
	return if math.abs(p.X - q.X) > 0.01 then p.X < q.X else p.Z < q.Z
end)
local used, count, before, after = {}, {}, 0, 0
for i, m in list do
	local kind = KINDS[m.Name]
	local cf = m:GetPivot()
	local at = cf.Position
	local only = ONLY[("%d,%d"):format(math.round(at.X), math.round(at.Z))]
	local best, far = 1, -1
	local first = (math.floor(at.X) * 31 + math.floor(at.Z) * 17) % kind[2]
	for k = 0, kind[2] - 1 do
		local v = (first + k) % kind[2] + 1
		if only and not table.find(only, v) then
			continue
		end
		local near = math.huge
		for _, p in used[kind[1] .. v] or {} do
			near = math.min(near, (p - at).Magnitude)
		end
		near = math.min(near, 400)
		if near > far + 1 then
			best, far = v, near
		end
	end
	local look = (if only then only[1] else kind[1]) .. "_V" .. best
	used[kind[1] .. best] = used[kind[1] .. best] or {}
	table.insert(used[kind[1] .. best], at)
	local src = assert(kit:FindFirstChild(look), look)
	local box = Instance.new("Folder")
	box.Name = m.Name
	local of = Instance.new("ObjectValue")
	of.Name, of.Value, of.Parent = "Of", m, box
	for _, x in m:GetChildren() do
		if x.Name ~= "Foundation" then
			for _, p in x:GetDescendants() do
				before += p:IsA("BasePart") and 1 or 0
			end
			before += x:IsA("BasePart") and 1 or 0
			x.Parent = box
		end
	end
	box.Parent = old
	for _, part in src:GetChildren() do
		local p = part:Clone()
		p.CFrame = cf * part.CFrame
		p:SetAttribute("Tokyo", true)
		local s = kit.Looks[if p.Name ~= "Lit" then "Wall" elseif (math.floor(at.X) + math.floor(at.Z)) % 2 == 0 then "LitA" else "LitB"]:Clone()
		s.Name, s.Parent = "Look", p
		p.Parent = m
		if p.Name == "Lit" then
			CS:AddTag(p, "TokyoLit")
		elseif p.Name == "Details" then
			p:SetAttribute("FarAt", kind[3])
			CS:AddTag(p, "FarHide")
		end
		after += 1
	end
	m.WorldPivot = cf
	m:SetAttribute("Dressed", look)
	m:SetAttribute("Shop", (cf * CFrame.new(0, 9, -kind[4] + 1.5)).Position) -- the light of the shopfront: just behind the glass, so it falls on the pavement and isn't a white spot in the shop's own window
	CS:AddTag(m, "TokyoShop")
	count[look] = (count[look] or 0) + 1
	if i % 40 == 0 then
		task.wait()
	end
end
local RS = game:GetService("ReplicatedStorage")
RS:SetAttribute("TokyoNight", kit:GetAttribute("Night"))
local names = {}
for k, n in count do
	table.insert(names, k .. " " .. n)
end
table.sort(names)
local msg = ("DressShinbaya: %d buildings dressed%s, %d parts before, %d now; %s"):format(#list, if TRIAL then " (trial)" else "", before, after, table.concat(names, ", "))
print(msg)
return msg
