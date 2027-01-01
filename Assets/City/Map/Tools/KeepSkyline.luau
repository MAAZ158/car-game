--!nocheck
-- Edit mode, CarGame_MapV2 only. Keeps the tall towers loaded on every device, so that the skyline stays whole with a small streaming radius.
-- Also the towers of the Kaiko bridge, and thin copies of the large roads (City.FarRoads, just under the real ones), so that the view from the mountains has roads.
-- Changes only ModelStreamingMode; no real road is touched. Safe to run again; UNDO = true puts back what it was and removes the copies.
assert(game.PlaceId == 101347881120570, "KeepSkyline: wrong place")
local UNDO, COUNT_ONLY = false, false
local CS = game:GetService("CollectionService")
local TALL, WIDE = 110, 700 -- studs; wider models are whole quarters, not towers
local AREAS = { "Shinbaya", "Midtown", "MidtownDistrict", "Docks" }
for _, m in workspace.City:GetDescendants() do
	if m:IsA("Model") and m:GetAttribute("SkylineWas") then
		m.ModelStreamingMode = Enum.ModelStreamingMode[m:GetAttribute("SkylineWas")]
		m:SetAttribute("SkylineWas", nil)
	end
end
if workspace.City:FindFirstChild("FarRoads") and not COUNT_ONLY then
	workspace.City.FarRoads:Destroy()
end
if UNDO then
	return "KeepSkyline: taken back"
end
local out = {}
local function look(parent, c)
	for _, m in parent:GetChildren() do
		if m:IsA("Model") then
			local _, size = m:GetBoundingBox()
			if size.Y > TALL and size.X < WIDE and size.Z < WIDE then
				c.towers += 1
				for _, p in m:GetDescendants() do
					c.parts += p:IsA("BasePart") and 1 or 0
				end
				if not COUNT_ONLY then
					m:SetAttribute("SkylineWas", m.ModelStreamingMode.Name)
					m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
				end
				continue
			end
		end
		if m:IsA("Model") or m:IsA("Folder") then
			look(m, c)
		end
	end
end
for _, name in AREAS do
	local c = { towers = 0, parts = 0 }
	look(workspace.City[name], c)
	table.insert(out, `{name}: {c.towers} towers, {c.parts} parts`)
end
if not COUNT_ONLY then
	local bridge = workspace.City.KaikoBridge.Kaiko_Bridge
	bridge:SetAttribute("SkylineWas", bridge.ModelStreamingMode.Name)
	bridge.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local far = Instance.new("Model")
	far.Name = "FarRoads"
	far.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local BIG = { arterial = true, highway = true, circuit = true }
	for _, p in workspace.City.Roads:GetChildren() do
		local id = tostring(p:GetAttribute("RoadId"))
		if p:IsA("BasePart") and p.Transparency < 1 and (BIG[p.Name] or id:find("^lake_l") or id:find("^farm_rd") or id:find("^hz_")) then
			local c = p:Clone()
			for _, t in CS:GetTags(c) do
				CS:RemoveTag(c, t)
			end
			for k in c:GetAttributes() do
				c:SetAttribute(k, nil)
			end
			c.CFrame = p.CFrame - Vector3.new(0, 0.05, 0)
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			c.Parent = far
		end
	end
	far.Parent = workspace.City
	table.insert(out, `FarRoads: {#far:GetChildren()} copies`)
end
return "KeepSkyline: " .. table.concat(out, "; ")
