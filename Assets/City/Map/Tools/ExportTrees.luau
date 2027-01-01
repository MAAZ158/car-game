--!nocheck
-- Edit mode, CarGame_MapV2, changes nothing. Where every tree of the map really stands, as text for Data/trees_placed.json: the map Claude makes light far forests from it.
-- Writes StringValues ServerStorage.TreesPlaced.Text1, Text2 ... (each below 190,000 characters); joined in order they are one JSON text. Returns how many, and their lengths.
-- cards: { kind, x, y, z of the tree's own pivot, size, and the turn as axis times angle in thousandths }, trees: the same for bamboo and cherry trees { mesh, part name, ... }.
assert(game.PlaceId == 101347881120570, "ExportTrees: wrong place")
local store, CS, Http = game:GetService("ServerStorage"), game:GetService("CollectionService"), game:GetService("HttpService")
local kit = game:GetService("ReplicatedStorage"):WaitForChild("TreeKit")
local kinds, names = {}, {}
for _, card in kit:GetChildren() do
	if card:GetAttribute("Kind") then
		local p = card:FindFirstChildWhichIsA("BasePart")
		table.insert(names, { card:GetAttribute("Kind"), p.Size.X, p.Size.Y, p.Size.Z })
		kinds[p.MeshId] = { #names, p.Size.Y, card:GetPivot():ToObjectSpace(p.CFrame) }
	end
end
local function r(v, k)
	return math.floor(v * k + 0.5) / k
end
local function place(cf, size)
	local axis, angle = cf:ToAxisAngle()
	return r(cf.X, 10), r(cf.Y, 10), r(cf.Z, 10), r(size, 1000), math.round(axis.X * angle * 1000), math.round(axis.Y * angle * 1000), math.round(axis.Z * angle * 1000)
end
local D = { kinds = names, cards = {}, meshes = {}, trees = {} }
for _, letter in { "W", "M", "E" } do
	for _, p in workspace.City["Mountain" .. letter].FarTrees:GetChildren() do
		local k = kinds[p.MeshId]
		if k then
			local size = p.Size.Y / k[2]
			table.insert(D.cards, { k[1], place(p.CFrame * (CFrame.new(k[3].Position * size) * k[3].Rotation):Inverse(), size) })
		end
	end
end
local mesh = {}
for _, m in CS:GetTagged("TreeSwap") do
	local far = m:IsDescendantOf(workspace) and (m:FindFirstChild("Far") or m:FindFirstChild("Near"))
	if far then
		local id = ""
		for _, p in far:GetChildren() do
			id ..= if p:IsA("MeshPart") then p.Name .. "=" .. p.MeshId .. ";" else ""
		end
		if not mesh[id] then
			table.insert(D.meshes, id)
			mesh[id] = #D.meshes
		end
		table.insert(D.trees, { mesh[id], if m:FindFirstChild("Near") then 1 else 0, m:GetAttribute("SwapAt"), m:GetAttribute("FarAt"), place(far:GetPivot(), far:GetScale()) })
	end
end
local text = Http:JSONEncode(D)
if store:FindFirstChild("TreesPlaced") then
	store.TreesPlaced:Destroy()
end
local f = Instance.new("Folder")
f.Name = "TreesPlaced"
local lengths = {}
for i = 1, #text, 190000 do
	local s = Instance.new("StringValue")
	s.Name, s.Value, s.Parent = "Text" .. #lengths + 1, text:sub(i, i + 189999), f
	table.insert(lengths, #s.Value)
end
f.Parent = store
return ("ExportTrees: %d cards, %d trees, %d kinds of trees; %d texts: %s"):format(#D.cards, #D.trees, #D.meshes, #lengths, table.concat(lengths, " "))
