--!nocheck
-- Midtown M2: the rest of the district around the city centre: towers, exchange, gate tower, car park, shortcut lanes, trees, lamps.
-- Run in EDIT mode in CarGame_MapV2 after BuildMidtown. Reads ServerStorage.MapV2Data.MidtownDistrict (Data/midtown_district.json as text).
-- Changes terrain only inside buildings, on the strip in front of them and on the lanes. The untouched ground is kept in
-- ServerStorage.MidtownDistrict_Terrain_before and pasted back first, so a rerun starts from the same heights and replaces everything it made.
assert(game.PlaceId == 101347881120570, "BuildMidtownDistrict: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = HS:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("MidtownDistrict").Value)
local kits = { assert(store:FindFirstChild("MidKit"), "BuildMidtownDistrict: no MidKit"), store:FindFirstChild("MapKit"), store:FindFirstChild("CityKit") }
local TAG, M = "MapV2MidtownDistrict", Enum.Material
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "MidtownDistrict"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local rgb = Color3.fromRGB
local PALE, PALE2, DARK = rgb(160, 155, 146), rgb(142, 139, 133), rgb(70, 70, 76)
local EDGE, STEEL, GLASS, SILVER, BLUE, WARM = rgb(202, 197, 188), rgb(95, 98, 104), rgb(170, 190, 205), rgb(190, 195, 202), rgb(120, 165, 200), rgb(200, 120, 70)
local made, missing, blocked = { buildings = 0, trees = 0, lamps = 0, parts = 0 }, {}, {}
local up = Vector3.yAxis

local terrain, solid, others = RaycastParams.new(), RaycastParams.new(), OverlapParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances, terrain.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { workspace.Terrain, root }
local function ground(x, z) -- terrain, or a road or pavement slab up to 3 above it
	local t = workspace:Raycast(Vector3.new(x, 70, z), Vector3.new(0, -140, 0), terrain)
	local y = if t then t.Position.Y else 18
	local s = workspace:Raycast(Vector3.new(x, y + 3, z), Vector3.new(0, -6, 0), solid)
	if s and s.Normal.Y > 0.9 and s.Instance.CanCollide and s.Instance.Name ~= "GuardRail" then
		y = math.max(y, s.Position.Y)
	end
	return y
end
local GHOST = { CanCollide = false, CanQuery = false }
local function part(name, size, cf, color, mat, more, parent)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material, p.CastShadow = name, true, false, size, cf, color, mat, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		p[k] = v
	end
	if mat == M.Neon then
		p:SetAttribute("NeonColor", color)
		CS:AddTag(p, "StreetLight")
	end
	p.Parent = parent or root
	made.parts += 1
	return p
end
local function cylinder(name, d, h, at --[[foot]], color, mat, more, parent)
	local p = part(name, Vector3.new(h, d, d), CFrame.new(at + Vector3.new(0, h / 2, 0)) * CFrame.Angles(0, 0, math.pi / 2), color, mat, more, parent)
	p.Shape = Enum.PartType.Cylinder
	return p
end
local function light(parent, range, bright, angle)
	local l = Instance.new(if angle then "SpotLight" else "PointLight")
	l.Range, l.Brightness, l.Color, l.Shadows = range, bright, rgb(255, 214, 160), false
	if angle then
		l.Face, l.Angle = Enum.NormalId.Bottom, angle
	end
	l.Parent = parent
end
local function place(name, cf, scale)
	local src
	for _, k in kits do
		src = src or k:FindFirstChild(name)
	end
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	if scale then
		m:ScaleTo(m:GetScale() * scale)
	end
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Material == M.Neon and not p:GetAttribute("NeonColor") then
			p:SetAttribute("NeonColor", p.Color)
			CS:AddTag(p, "StreetLight")
		end
	end
	m.Parent = root
	return m
end
local function taken(name, cf, size)
	local hit = workspace:GetPartBoundsInBox(cf * CFrame.new(0, size.Y / 2 + 1.5, 0), size * 0.96, others)
	if #hit > 0 then
		table.insert(blocked, ("%s at (%d, %d): %s"):format(name, cf.X, cf.Z, hit[1]:GetFullName()))
	end
	return #hit > 0
end

-- The box in cells of 4 studs: x -312..296, y -16..64, z 536..2744
local LO, HI = Vector3int16.new(-78, -4, 134), Vector3int16.new(74, 16, 686)
local before = store:FindFirstChild("MidtownDistrict_Terrain_before")
if before then
	workspace.Terrain:PasteRegion(before, LO, true)
	task.wait(0.5) -- raycasts see changed terrain only some frames later
else
	before = workspace.Terrain:CopyRegion(Region3int16.new(LO, HI))
	before.Name = "MidtownDistrict_Terrain_before"
	before.Parent = store
end
local function air(cf, size)
	workspace.Terrain:FillBlock(cf, size, M.Air)
end
local function onRoad(name, cf, w, d) -- nothing may stand on a road cars drive on
	for u = -0.5, 0.5, 0.125 do
		for v = -0.5, 0.5, 0.125 do
			local hit = workspace:Raycast(cf * Vector3.new(u * w, 8, v * d), Vector3.new(0, -16, 0), solid)
			if hit and hit.Instance:GetAttribute("Drive") then
				table.insert(blocked, ("%s at (%d, %d): on the road, left out"):format(name, cf.X, cf.Z))
				return true
			end
		end
	end
	return false
end
local aprons, kerbs = {}, {}
local removed = store:FindFirstChild("MidtownDistrict_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "MidtownDistrict_Removed", store
local KERB = { StreetKerb = true, KerbBevel = true, GuardRail = true }
local function openKerb(mid, dir, side, w) -- cuts kerbs and rails out of a mouth; the originals go to Midtown_Removed
	for _, p in workspace:GetPartBoundsInBox(CFrame.lookAt(mid, mid + dir), Vector3.new(w - 0.5, 12, 26), others) do
		if KERB[p.Name] then
			local alongX = p.Size.X > p.Size.Z
			local axis, len = if alongX then p.CFrame.RightVector else p.CFrame.LookVector, math.max(p.Size.X, p.Size.Z)
			if math.abs(axis:Dot(side)) < 0.9 then
				continue
			end
			axis *= math.sign(axis:Dot(side))
			local c = (p.Position - mid):Dot(side)
			for _, q in { { c - len / 2, -w / 2 }, { w / 2, c + len / 2 } } do
				if q[2] - q[1] > 0.2 then
					local k = p:Clone()
					k.Size = if alongX then Vector3.new(q[2] - q[1], p.Size.Y, p.Size.Z) else Vector3.new(p.Size.X, p.Size.Y, q[2] - q[1])
					k.CFrame = p.CFrame + axis * ((q[1] + q[2]) / 2 - c)
					k.Parent = p.Parent
				end
			end
			table.insert(kerbs, ("%s (%.1f, %.1f) length %.0f"):format(p.Name, p.Position.X, p.Position.Z, len))
			p.Parent = removed
		end
	end
end
local function toRoad(from, dir, side, w) -- how far it is to the road, over the whole width
	local far = 0
	for _, u in { -0.49, -0.25, 0, 0.25, 0.49 } do
		for d = 0, 10, 0.25 do
			local q = from + dir * d + side * (u * w)
			local s = workspace:Raycast(Vector3.new(q.X, 22, q.Z), up * -8, solid)
			if s and s.Instance:GetAttribute("RoadId") and s.Instance.Parent.Name ~= "JunctionProps" then
				far = math.max(far, d)
				break
			end
		end
	end
	return far
end

-- 1. Towers. The floor is level with the pavement in front (middle value of nine points); higher ground inside goes
local SIZE = { Mid_Slab = { 76, 46, 210 }, Mid_Step = { 60, 60, 250 }, Mid_Round = { 56, 56, 180 }, Mid_Office = { 60, 46, 110 }, Mid_Gate = { 120, 60, 150 },
	Mid_Exchange = { 120, 84, 70 }, Shin_ParkingGarage = { 150, 100, 44 } }
local LOBBY = { Mid_Round = true, Mid_Slab = true, Mid_Step = true, Mid_Office = true }
local function lobby(m, name, cf, s) -- GinRooms.client.luau hides the furnished lobby far away and shows this plain warm block instead
	local rooms = m:FindFirstChild("Rooms")
	if rooms and LOBBY[name] then
		CS:AddTag(rooms, "GinRooms")
		part("RoomsFar", Vector3.new(s[1] - 8, 18, s[2] - 12), cf * CFrame.new(0, 10, 0), rgb(125, 110, 95), M.Neon, { Transparency = 1, CanCollide = false, CanQuery = false }, m)
	end
end
local garageY
local cut, deepest = 0, 0
for _, b in D.buildings do
	local name, x, z, look, s = b[1], b[2], b[3], Vector3.new(b[4], 0, b[5]), SIZE[b[1]]
	local side = Vector3.new(-look.Z, 0, look.X)
	local low, high = math.huge, -math.huge
	for u = -0.5, 0.5, 0.125 do
		for v = -0.5, 0.5, 0.125 do
			local q = Vector3.new(x, 0, z) + side * (u * s[1]) + look * (v * s[2])
			local g = ground(q.X, q.Z)
			low, high = math.min(low, g), math.max(high, g)
		end
	end
	local front = {}
	for i = 0, 8 do
		local q = Vector3.new(x, 0, z) + side * ((i / 8 - 0.5) * 0.94 * s[1]) + look * (s[2] / 2 + 5)
		front[i + 1] = ground(q.X, q.Z)
	end
	table.sort(front)
	local top = front[5]
	low = math.min(low, top)
	local at = Vector3.new(x, top + 0.05, z)
	local cf = CFrame.lookAt(at, at + look)
	if name ~= "Mid_Gate" and onRoad(name, cf, s[1], s[2]) then
		continue
	end
	taken(name, cf, Vector3.new(s[1], 30, s[2]))
	local model = place(name, cf)
	if not model then
		continue
	end
	made.buildings += 1
	deepest = math.max(deepest, top - low)
	if high > top - 0.1 then
		air(cf * CFrame.new(0, (high - top) / 2 + 1.5, 0), Vector3.new(s[1] - 4, high - top + 3, s[2] - 4))
		cut += 1
	end
	-- cutting terrain away also lowers flat ground by about 1, so only where it is too high in front; the doorstep then covers the cut
	local step = 6
	if front[9] > top + 0.2 then
		air(cf * CFrame.new(0, 3, -s[2] / 2 - 2), Vector3.new(s[1], 6, 6))
		step = 11
		for u = -0.5, 0.5, 0.125 do
			local q = cf * Vector3.new(u * s[1], 4, -s[2] / 2 - 10)
			local hit = workspace:Raycast(q, up * -8, solid)
			if hit and hit.Instance:GetAttribute("Drive") then
				step = 6
			end
		end
	end
	if name == "Mid_Gate" then
		for _, u in { -40, 40 } do
			part("Foundation", Vector3.new(38, top - low + 2, 58), cf * CFrame.new(u, -(top - low + 2) / 2 - 0.01, 0), PALE2, M.Limestone)
			part("Threshold", Vector3.new(40, 3, step), cf * CFrame.new(u, -1.52, -s[2] / 2 + 1 - step / 2), PALE2, M.Limestone)
			-- the frames beside the passage have no panes: nobody gets in between them
			part("LobbyWall", Vector3.new(35, 19, 56), cf * CFrame.new(u * 40.75 / 40, 9.5, 0), PALE2, M.SmoothPlastic, { Transparency = 1, CanQuery = false })
		end
	else
		part("Foundation", Vector3.new(s[1] - 1.5, top - low + 2, s[2] - 1.5), cf * CFrame.new(0, -(top - low + 2) / 2 - 0.01, 0), PALE2, M.Limestone)
		part("Threshold", Vector3.new(s[1], 3, step), cf * CFrame.new(0, -1.52, -s[2] / 2 + 1 - step / 2), PALE2, M.Limestone)
	end
	lobby(model, name, cf, s)
	if name == "Shin_ParkingGarage" then
		garageY = at.Y
		for _, floor in { 10, 23, 36 } do
			for _, u in { -40, 40 } do
				local p = part("LightSpot", Vector3.one * 0.4, cf * CFrame.new(u, floor, 0), WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false })
				light(p, 50, 0.7)
				p:SetAttribute("NeonColor", WARM)
				CS:AddTag(p, "StreetLight")
			end
		end
	end
	if made.buildings % 15 == 0 then
		task.wait()
	end
end
task.wait(0.5)

-- 2. Lanes: asphalt that follows the ground, 10 % at most, level at corners, straight on to the road at both ends
local lanes = {}
local function lane(name, P, w, startY)
	local V = {}
	for i, p in P do
		V[i] = Vector3.new(p[1], 0, p[2])
	end
	local function mouth(i, j) -- end i, seen from its neighbour j
		local dir = (V[i] - V[j]).Unit
		local side = dir:Cross(up)
		openKerb(V[i] + up * 18.5, dir, side, w)
		return V[i] + dir * (toRoad(V[i], dir, side, w) + 0.8)
	end
	if not startY then
		V[1] = mouth(1, 2)
	end
	V[#V] = mouth(#V, #V - 1)
	-- stations every 8 studs; around a corner the lane is level over its whole width
	local S = {}
	for i = 1, #V - 1 do
		local d = V[i + 1] - V[i]
		local dir, len = d.Unit, d.Magnitude
		local a, b = if i > 1 then w / 2 else 0, if i < #V - 1 then len - w / 2 else len
		local n = math.ceil((b - a) / 8)
		for k = 0, n do
			table.insert(S, { p = V[i] + dir * (a + (b - a) * k / n), dir = dir, leg = i, first = k == 0, last = k == n })
		end
	end
	for _, q in S do
		q.y = -math.huge
		local side = q.dir:Cross(up)
		for _, u in { -0.47, -0.25, 0, 0.25, 0.47 } do -- not at 0.5: the kerb left beside the mouth starts there
			for _, v in { -2, 0, 2 } do
				local at = q.p + side * (u * w) + q.dir * v
				local g = ground(at.X, at.Z)
				if v == 0 or math.abs(g - ground(q.p.X, q.p.Z)) < 1.5 then
					q.y = math.max(q.y, g + 0.08)
				end
			end
		end
	end
	if startY then
		S[1].y = math.max(S[1].y, startY)
	end
	local y0, y1 = S[1].y, S[#S].y
	for _ = 1, 4 do
		for i = 2, #S do
			local step = if S[i].first then 0 else (S[i].p - S[i - 1].p).Magnitude
			S[i].y = math.max(S[i].y, S[i - 1].y - 0.1 * step)
		end
		for i = #S - 1, 1, -1 do
			local step = if S[i + 1].first then 0 else (S[i + 1].p - S[i].p).Magnitude
			S[i].y = math.max(S[i].y, S[i + 1].y - 0.1 * step)
		end
		for i = 2, #S - 1 do -- single dips and bumps out
			if not (S[i].first or S[i].last) then
				S[i].y = math.max(S[i].y, (S[i - 1].y + S[i + 1].y) / 2)
			end
		end
	end
	-- the ends stay level with the street: near them the lane cuts into higher ground instead of rising above the road
	S[1].y, S[#S].y = y0, y1
	for i = 2, #S do
		S[i].y = math.min(S[i].y, S[i - 1].y + (if S[i].first then 0 else 0.1 * (S[i].p - S[i - 1].p).Magnitude))
	end
	for i = #S - 1, 1, -1 do
		S[i].y = math.min(S[i].y, S[i + 1].y + (if S[i + 1].first then 0 else 0.1 * (S[i + 1].p - S[i].p).Magnitude))
	end
	local dug = false
	for i = 2, #S do -- ground that would come up through the asphalt goes
		local a, b = S[i - 1].p + up * S[i - 1].y, S[i].p + up * S[i].y
		local side, high = S[i].dir:Cross(up), false
		for _, u in { -0.48, -0.24, 0, 0.24, 0.48 } do
			for k = 0, 4 do
				local q = a:Lerp(b, k / 4) + side * (u * w)
				local t = workspace:Raycast(q + up * 6, up * -8, terrain)
				high = high or (t ~= nil and t.Position.Y > q.Y - 0.05)
			end
		end
		if high and (b - a).Magnitude > 0.5 then
			air(CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, 1.5, 0), Vector3.new(w - 1, 7, (b - a).Magnitude))
			dug = true
		end
	end
	if dug then
		task.wait(0.5)
	end
	local function piece(a, b, y0, y1)
		local s, e = a + up * y0, b + up * y1
		local cf = CFrame.lookAt((s + e) / 2, e)
		local len = (e - s).Magnitude
		local d = part("Lane", Vector3.new(w, 2, len + 0.1), cf * CFrame.new(0, -1, 0), DARK, M.Asphalt)
		d:SetAttribute("Drive", true)
		d:SetAttribute("RoadId", name)
		return cf, len
	end
	local function shoulder(edge, u, len) -- where the ground beside the lane is lower, a stone slope of 8 leads down to it
		local low, drive = math.huge, false
		for _, v in { -0.5, 0, 0.5 } do
			for _, out in { 1.5, 8 } do
				local q = edge * Vector3.new(u * out, 0, v * len)
				local hit = workspace:Raycast(q + up * 4, up * -12, solid)
				drive = drive or (hit ~= nil and hit.Instance:GetAttribute("Drive") == true)
				low = math.min(low, ground(q.X, q.Z))
			end
		end
		local drop = edge.Y - low
		if drop > 0.8 and drop < 6 and not drive then
			local a, b = edge.Position - up * 0.05, (edge * CFrame.new(u * 8, 0, 0)).Position - up * (drop + 0.1)
			local cf = CFrame.lookAt((a + b) / 2, b)
			part("LaneShoulder", Vector3.new(len + 0.1, 1, (b - a).Magnitude), cf * CFrame.new(0, -0.5, 0), PALE2, M.Limestone)
		end
	end
	local steep = 0
	for i = 2, #S do
		local a, b = S[i - 1], S[i]
		if b.first then -- corner: a level square
			local c = V[b.leg]
			local d = part("Lane", Vector3.new(w, 2, w), CFrame.new(c.X, b.y - 1, c.Z), DARK, M.Asphalt)
			d:SetAttribute("Drive", true)
			d:SetAttribute("RoadId", name)
		else
			steep = math.max(steep, math.abs(a.y - b.y) / (b.p - a.p).Magnitude)
			local cf, len = piece(a.p, b.p, a.y, b.y)
			for _, u in { -1, 1 } do
				part("LaneEdge", Vector3.new(0.6, 0.1, len + 0.1), cf * CFrame.new(u * (w / 2 - 0.4), 0.03, 0), EDGE, M.Limestone, GHOST)
				shoulder(cf * CFrame.new(u * w / 2, 0, 0), u, len)
			end
			if i % 2 == 0 and w < 40 then
				part("RoadLine", Vector3.new(0.4, 0.05, len), cf * CFrame.new(0, 0.03, 0), rgb(228, 228, 224), M.SmoothPlastic, GHOST)
			end
		end
	end
	for _, q in { S[1], S[#S] } do -- what stands in the mouths
		for _, p in workspace:GetPartBoundsInBox(CFrame.lookAt(q.p + up * (q.y + 5), q.p + up * (q.y + 5) + q.dir), Vector3.new(w - 1, 8, 24), others) do
			table.insert(blocked, ("%s, mouth at (%d, %d): %s (%.0f, %.0f)"):format(name, q.p.X, q.p.Z, p:GetFullName(), p.Position.X, p.Position.Z))
		end
	end
	table.insert(lanes, ("%s %.1f %%, ends %.2f and %.2f above the street"):format(name, steep * 100, S[1].y - ground(S[1].p.X, S[1].p.Z), S[#S].y - ground(S[#S].p.X, S[#S].p.Z)))
end
for i, l in D.lanes do
	lane("mid_lane_" .. i, l.p, l.w)
end
if garageY then
	lane("mid_parking_drive", D.drive.p, D.drive.w, garageY + 0.05)
end

-- 3. Trees in planters, lamps
for _, t in D.trees do
	local y = -math.huge
	local low = math.huge
	for _, u in { -4, 0, 4 } do
		for _, v in { -4, 0, 4 } do
			local g = ground(t[1] + u, t[2] + v)
			y, low = math.max(y, g), math.min(low, g)
		end
	end
	local at = Vector3.new(t[1], y, t[2])
	if not onRoad("tree", CFrame.new(at), 9, 9) and not taken("tree", CFrame.new(at), Vector3.new(9, 3, 9)) then
		cylinder("Planter", 9, 2.2 + y - low, at - up * (y - low), EDGE, M.Marble)
		cylinder("PlanterGlow", 9.5, 0.25, at, BLUE, M.Neon, GHOST)
		cylinder("Soil", 8, 0.2, at + up * 2.1, rgb(66, 92, 54), M.Grass, GHOST)
		if place("Zelkova_Tree_V3", CFrame.new(at + up * 2) * CFrame.Angles(0, t[1] * 1.7 + t[2], 0), 0.6) then
			made.trees += 1
		end
	end
end
for _, l in D.lamps do
	local at = Vector3.new(l[1], ground(l[1], l[2]), l[2])
	local cf = CFrame.lookAt(at, at + Vector3.new(l[3], 0, l[4]))
	if not onRoad("lamp", cf, 1.4, 1.4) and not taken("lamp", cf, Vector3.new(1.4, 14, 1.4)) and place("Streetlight_Single", cf) then
		made.lamps += 1
	end
end
local gone = {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
local msg = ("BuildMidtownDistrict: %d of %d buildings (ground cut out of %d, tallest foundation %.1f), %d trees, %d lamps, %d parts; missing: %s\nlanes: %s\nkerbs opened: %s\nblocked %d:\n%s"):format(
	made.buildings, #D.buildings, cut, deepest + 2, made.trees, made.lamps, made.parts, if #gone > 0 then table.concat(gone, ", ") else "nothing", table.concat(lanes, "; "),
	if #kerbs > 0 then table.concat(kerbs, "; ") else "none", #blocked, table.concat(blocked, "\n"))
print(msg)
return msg
