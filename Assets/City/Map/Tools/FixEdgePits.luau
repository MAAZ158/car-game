--!nocheck
-- Edit mode, CarGame_MapV2 only. Where the bamboo lanes come out on Kirigaoka's west street (kg_000, x 1386), Kirigaoka's paving was cut away and a grassy pit stayed between
-- the paving and the road: a car fell in and could not get out (owner, 2027-01-01). Goes along that road edge, finds every pit (lower than the road, and higher again within
-- REACH studs) and lays a sloping verge over it. Open drops and places behind a rail are only counted. Safe to run again: it takes its own pieces away first.
assert(game.PlaceId == 101347881120570, "FixEdgePits: wrong place, only CarGame_MapV2 (101347881120570)")
local CS = game:GetService("CollectionService")
local TAG, V3 = "EdgeFill", Vector3.new
for _, p in CS:GetTagged(TAG) do
	p:Destroy()
end
task.wait(0.2)
local EDGE, REACH, LONG, DEEP = 1373, 24, 4, 0.6 -- a little inside the road's edge; studs to the other side; length of a piece; lower than the road by this is a pit
local function plan(x, z) -- Kirigaoka's hill is one plane
	return 0.014408829 * (x - 2533) - 0.081595505 * (z + 1623) + 124.0515
end
local rays = RaycastParams.new()
rays.FilterType, rays.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { workspace.City, workspace.Terrain }
rays.RespectCanCollide = true
local function top(x, z)
	return workspace:Raycast(V3(x, plan(EDGE, z) + 7, z), V3(0, -30, 0), rays)
end
local rows, drops, railed = {}, {}, 0
for z = -2436, -1566, LONG do
	local road = top(EDGE, z)
	local row = nil
	if road and road.Instance ~= workspace.Terrain and math.abs(road.Position.Y - plan(EDGE, z)) < 2 then
		local first, lowest, far = nil, 0, nil
		for d = 1, REACH do
			local hit = top(EDGE - d, z)
			local under = road.Position.Y - (if hit then hit.Position.Y else -1e3)
			if under > DEEP then
				first = first or d - 1
				lowest = math.max(lowest, under)
			elseif first then
				far = { d, hit.Position.Y }
				break
			elseif d > 6 then -- level beside the road: nothing to fall into
				break
			end
		end
		if first then
			local rail = workspace:Raycast(V3(EDGE + 1, road.Position.Y + 1.6, z), V3(-first - 5, 0, 0), rays)
			if rail and (rail.Instance.Name:find("Rail") or rail.Instance.Name:find("Fence")) then -- not the paving itself or a lamp post
				railed += 1
			elseif far then
				row = { z = z, x1 = EDGE - first, y1 = road.Position.Y, x2 = EDGE - far[1] - 0.6, y2 = math.min(far[2], road.Position.Y + 2.5), deep = lowest }
			else
				table.insert(drops, z)
			end
		end
	end
	table.insert(rows, row or false)
end
local folder = workspace.City:FindFirstChild("EdgeFills") or Instance.new("Folder")
folder.Name, folder.Parent = "EdgeFills", workspace.City
local n, worst, spots = 0, 0, {}
for _, r in rows do
	if r then
		local a, b = V3(r.x1 + 0.4, r.y1 - 0.06, r.z), V3(r.x2, r.y2 - 0.06, r.z)
		local right = (a - b).Unit
		local along = V3(0, -0.081595505, 1).Unit -- the hill's own slope, so that the pieces meet
		local up = along:Cross(right).Unit
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanTouch, p.CastShadow = "EdgeFill", true, false, false
		p.Size = V3((a - b).Magnitude, 2, LONG * 1.0034 + 0.05)
		p.CFrame = CFrame.fromMatrix((a + b) / 2 - up, right, up, right:Cross(up))
		p.Material, p.Color = Enum.Material.Pavement, Color3.fromRGB(150, 150, 148)
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = folder
		CS:AddTag(p, TAG)
		n += 1
		worst = math.max(worst, r.deep)
		table.insert(spots, tostring(r.z))
	end
end
local msg = ("FixEdgePits: %d pieces over pits up to %.1f deep, at z %s; %d places behind a rail; open drops without a rail: %s"):format(n, worst, if n > 0 then table.concat(spots, " ") else "-", railed, if #drops > 0 then table.concat(drops, " ") else "none")
print(msg)
return msg
