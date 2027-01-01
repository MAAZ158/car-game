--!nocheck
-- Makes the three mountain parts light for streaming: run once in EDIT mode in CarGame_MapV2 after BuildMountain (and again after every rerun of it). Safe to run again.
-- Every tree keeps its card and its trunk (invisible, what cars hit). The two models of each tree move to ServerStorage.MountainW_Trees / M / E: moved, not deleted, and no
-- longer sent to the players. Afterwards always run FaceForest (far trees that turn to the player).
-- MountainTrees.client.luau makes the trees round the camera. UNDO = true puts everything back as it was.
assert(game.PlaceId == 101347881120570, "SlimMountains: wrong place, only CarGame_MapV2 (101347881120570)")
local UNDO = false
local CS, store, RS = game:GetService("CollectionService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local kit = assert(store:FindFirstChild("MountainKit"), "SlimMountains: no MountainKit")
local out = {}
if not UNDO then -- the models for the players' screens
	if RS:FindFirstChild("TreeKit") then
		RS.TreeKit:Destroy()
	end
	local t = Instance.new("Folder")
	t.Name = "TreeKit"
	for kind, card in { Cedar_Tree_V1 = "Far_Cedar_V1", Cedar_Tree_V2 = "Far_Cedar_V2", Mountain_Pine_V1 = "Far_Pine_V1", Mountain_Pine_V2 = "Far_Pine_V2", Zelkova_Tree_V1 = "Far_Zelkova_V1", Maple_Tree_V1 = "Far_Maple_V1" } do
		for _, name in { kind, kind .. "_LOD", card } do
			local m = assert(kit:FindFirstChild(name), "SlimMountains: MountainKit has no " .. name):Clone()
			for _, x in m:GetDescendants() do
				for _, tag in CS:GetTags(x) do
					CS:RemoveTag(x, tag)
				end
			end
			if name == card then
				m:SetAttribute("Kind", kind)
			end
			m.Parent = t
		end
	end
	t.Parent = RS
end
for _, letter in { "W", "M", "E" } do
	local root = workspace.City:FindFirstChild("Mountain" .. letter)
	local keep = store:FindFirstChild("Mountain" .. letter .. "_Trees")
	if not root then
		continue
	end
	if UNDO then
		local n = 0
		for _, m in if keep then keep:GetChildren() else {} do
			local h = m:FindFirstChild("Home")
			m.Parent = h and h.Value or root
			if h then
				h:Destroy()
			end
			n += 1
		end
		if root:FindFirstChild("Trunks") then
			root.Trunks:Destroy()
		end
		table.insert(out, ("%s: %d trees back"):format(letter, n))
		continue
	end
	if keep and not root:FindFirstChild("Trunks") then -- the part was built anew since: these belong to the old one
		keep.Name = keep.Name .. "_old"
		keep = nil
	end
	if not keep then
		keep = Instance.new("Folder")
		keep.Name, keep.Parent = "Mountain" .. letter .. "_Trees", store
	end
	local trunks = root:FindFirstChild("Trunks") or Instance.new("Folder")
	trunks.Name, trunks.Parent = "Trunks", root
	local cards = {}
	for _, p in root:WaitForChild("FarTrees"):GetChildren() do
		cards[tostring(p:GetAttribute("Foot"))] = p
	end
	local list = {}
	for _, m in root:GetDescendants() do
		if m:IsA("Model") and m:HasTag("TreeSwap") then
			table.insert(list, m)
		end
	end
	local moved, noCard, noTrunk, parts = 0, 0, 0, 0
	for i, m in list do
		local near, far = m:FindFirstChild("Near"), m:FindFirstChild("Far")
		local card = cards[tostring(m:GetAttribute("Foot"))]
		if not card then
			noCard += 1 -- stays as it is
			continue
		end
		local trunk = near and near:FindFirstChild("Trunk") or far and far:FindFirstChild("Trunk")
		if trunk then
			local t = trunk:Clone()
			t:ClearAllChildren()
			for _, tag in CS:GetTags(t) do
				CS:RemoveTag(t, tag)
			end
			t.Name, t.Transparency, t.CastShadow, t.CanCollide, t.CanQuery, t.CanTouch, t.Anchored = "TreeTrunk", 1, false, true, true, false, true
			t.Parent = trunks
		else
			noTrunk += 1
		end
		if near then
			card:SetAttribute("First", true)
			for _, n in { "ContactShadow", "Litter" } do
				local p = near:FindFirstChild(n)
				if p and not RS.TreeKit:FindFirstChild(n) then
					p:Clone().Parent = RS.TreeKit
				end
			end
		end
		parts += #m:GetDescendants()
		local h = Instance.new("ObjectValue")
		h.Name, h.Value, h.Parent = "Home", m.Parent, m
		m.Parent = keep
		moved += 1
		if i % 200 == 0 then
			task.wait()
		end
	end
	table.insert(out, ("%s: %d trees light now, %d instances fewer for every player; %d without a card left alone, %d without a trunk; %d trunks"):format(letter, moved, parts - moved, noCard, noTrunk, #trunks:GetChildren()))
end
local msg = "SlimMountains: " .. table.concat(out, " | ")
print(msg)
return msg
