--!nocheck
-- N3 fix: two glass towers 3 studs away from the lanes, and a low concrete kerb where a lane lies more than 1.5 above the ground beside it, so no car
-- drops off. Run in EDIT mode in CarGame_MapV2 after BuildShinbayaLanes, before BuildShinbayaPlaces. Safe to run again.
assert(game.PlaceId == 101347881120570, "FixShinbayaLaneSides: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = H:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("ShinbayaLanes").Value)
local TAG, DROP, UP = "MapV2ShinbayaKerbs", 1.5, 1.4 -- from this height on; kerb above the lane
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
-- 1. Towers: from, to (x, z). The new places are also in Data/shinbaya_buildings.json
local moved = 0
for _, t in { { 801.22, 940.72, 803.52, 938.79 }, { 2711.39, 2257.92, 2709.09, 2259.85 } } do
	for _, m in CS:GetTagged("ShinBuilding") do
		local p = m:GetPivot()
		if m.Name == "Shin_GlassTower" and (p.X - t[1]) ^ 2 + (p.Z - t[2]) ^ 2 < 0.25 then
			m:PivotTo(p + Vector3.new(t[3] - t[1], 0, t[4] - t[2]))
			moved += 1
		end
	end
end
-- 2. Kerbs
local root = Instance.new("Folder")
root.Name = "ShinbayaKerbs"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local lanes, city = RaycastParams.new(), OverlapParams.new()
lanes.FilterType, lanes.FilterDescendantsInstances = Enum.RaycastFilterType.Include, CS:GetTagged("MapV2ShinbayaLanes")
city.FilterType, city.FilterDescendantsInstances = Enum.RaycastFilterType.Include, CS:GetTagged("MapV2Shinbaya")
local all = RaycastParams.new()
all.FilterType, all.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { root }
all.IgnoreWater = true
local W, LEN = D.width, 8
local function down(params, p: Vector3, from: number): number?
	local hit = workspace:Raycast(Vector3.new(p.X, from, p.Z), Vector3.new(0, -60, 0), params)
	return hit and hit.Position.Y
end
local kerbs, highest = 0, 0
for _, lane in D.lanes do
	local Q = {} -- every LEN along the lane
	for i = 2, #lane.p do
		local a, b = Vector3.new(lane.p[i - 1][1], 0, lane.p[i - 1][2]), Vector3.new(lane.p[i][1], 0, lane.p[i][2])
		local n = math.max(1, math.round((b - a).Magnitude / LEN))
		for k = if i == 2 then 0 else 1, n do
			table.insert(Q, a:Lerp(b, k / n))
		end
	end
	for _, s in { -1, 1 } do
		local edge = {} -- point on the lane's edge, its height, height of the ground beside it
		for i, c in Q do
			local dir = (Q[math.min(i + 1, #Q)] - Q[math.max(i - 1, 1)]).Unit
			local side = Vector3.new(-dir.Z, 0, dir.X) * s
			local y = down(lanes, c + side * (W / 2 - 0.6), 70)
			local g = y and down(all, c + side * (W / 2 + 1.6), y + 1)
			edge[i] = { p = c + side * (W / 2 + 0.3), y = y, g = g }
		end
		for i = 3, #Q - 1 do -- the first and last piece stay open: street mouths
			local a, b = edge[i - 1], edge[i]
			if a.y and b.y and a.g and b.g and math.max(a.y - a.g, b.y - b.g) > DROP and math.min(a.y - a.g, b.y - b.g) > 0.5 then
				local foot = math.min(a.g, b.g) - 0.5
				local p, q = a.p + Vector3.new(0, a.y + UP, 0), b.p + Vector3.new(0, b.y + UP, 0)
				local tall = math.max(p.Y, q.Y) - foot
				local cf = CFrame.lookAt((p + q) / 2, q) * CFrame.new(0, -tall / 2, 0)
				local size = Vector3.new(0.8, tall, (q - p).Magnitude + 0.3)
				-- never across another lane, never into a building
				local free = #workspace:GetPartBoundsInBox(cf, size - Vector3.new(0.3, 1, 0.6), city) == 0
				for _, t in { 0.1, 0.5, 0.9 } do
					local at = a.p:Lerp(b.p, t)
					local over = down(lanes, at + (at - Q[i]:Lerp(Q[i - 1], 1 - t)).Unit * 0.5, 70)
					if over and over > foot + tall - UP - 3 then
						free = false
					end
				end
				if free then
					local k = Instance.new("Part")
					k.Name, k.Anchored, k.CanTouch, k.CastShadow = "Kerb", true, false, false
					-- half a stud deeper, so no end floats on a slope
					k.Size, k.CFrame = size + Vector3.new(0, 0.5, 0), cf * CFrame.new(0, -0.25, 0)
					k.Color, k.Material = Color3.fromRGB(104, 104, 110), Enum.Material.Concrete
					k.Parent = root
					kerbs += 1
					highest = math.max(highest, tall)
				end
			end
		end
	end
end
return ("FixShinbayaLaneSides: %d towers moved, %d kerbs, tallest %.1f"):format(moved, kerbs, highest)
