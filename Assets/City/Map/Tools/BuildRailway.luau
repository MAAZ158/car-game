--!nocheck
-- N4: the elevated railway of Shinbaya: takes four corner buildings out, builds deck, supports, station and both ends, and prepares the train.
-- Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.ShinbayaRail (Data/shinbaya_rail.json as text) and ServerStorage.CityKit.
-- The train itself is moved on each player's own device by RailTrain.client.luau in ReplicatedStorage.Railway. A rerun replaces everything.
assert(game.PlaceId == 101347881120570, "BuildRailway: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = H:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("ShinbayaRail").Value)
local kit = assert(store:FindFirstChild("CityKit"), "BuildRailway: no CityKit")
for _, n in { "Rail_Track_V1", "Rail_Track_V3", "Rail_Train_V1", "Rail_Train_V2" } do
	assert(kit:FindFirstChild(n), "BuildRailway: CityKit has no " .. n)
end
local TAG, M = "MapV2Railway", Enum.Material
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Railway"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local CONCRETE, NAVY, BLUE = Color3.fromRGB(150, 151, 156), Color3.fromRGB(24, 33, 58), Color3.fromRGB(61, 140, 255)

-- 1. The four buildings on the bend (owner's yes, 25 Dec 2026)
local gone = 0
for _, g in D.gone do
	for _, m in CS:GetTagged("ShinBuilding") do
		local p = m:GetPivot().Position
		if m.Name == g[1] and math.abs(p.X - g[2]) < 1.5 and math.abs(p.Z - g[3]) < 1.5 then
			m:Destroy()
			gone += 1
		end
	end
end

-- 2. The line
local P = {}
for i, p in D.line do
	P[i] = Vector3.new(p[1], p[2], p[3])
end
local LAST = (#P - 1) * 10
local function at(s: number): Vector3
	s = math.clamp(s, 0, LAST - 0.01) / 10
	local i = math.floor(s)
	return P[i + 1]:Lerp(P[i + 2], s - i)
end
local function frame(s: number, half: number): CFrame -- front along the line, right side = offset to the right
	s = math.clamp(s, half, LAST - half)
	local a, b = at(s - half), at(s + half)
	return CFrame.lookAt((a + b) / 2, b)
end
local function flat(s: number): CFrame
	local cf = frame(s, 5)
	local look = cf.LookVector * Vector3.new(1, 0, 1)
	return CFrame.lookAt(cf.Position, cf.Position + look)
end
local ray = RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances, ray.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
local function ground(p: Vector3): number
	local hit = workspace:Raycast(Vector3.new(p.X, 70, p.Z), Vector3.new(0, -140, 0), ray)
	return if hit then hit.Position.Y else p.Y - 26
end
local parts = 0
local function part(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, solid: boolean)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.CanCollide, p.Size, p.CFrame, p.Color, p.Material = name, true, false, solid, size, cf, color, mat
	p.TopSurface, p.BottomSurface, p.CastShadow = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, solid
	if mat == M.Neon then
		p:SetAttribute("NeonColor", color)
		CS:AddTag(p, "NeonSign")
	end
	p.Parent = root
	parts += 1
	return p
end
local function place(name: string, cf: CFrame): Model
	local m = kit[name]:Clone()
	m:PivotTo(cf)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			if p.Material == M.Neon then
				p:SetAttribute("NeonColor", p.Color)
				CS:AddTag(p, "NeonSign")
			end
		end
	end
	m.Parent = root
	return m
end

-- 3. Deck: pieces of 40; closer together on the bend, so no gap opens on the outside
local decks, s = 0, 20
while s <= LAST - 19 do
	local lift = if decks % 2 == 0 then 0 else 0.04 -- overlapping pieces don't flicker
	place("Rail_Track_V1", frame(s, 20) + Vector3.new(0, lift, 0))
	decks += 1
	s += if s > D.bend[1] - 40 and s < D.bend[2] then 37 else 39.9 -- from one piece before the bend on
end
local tail = s - 20 -- the deck ends about here
for _, e in { 1, -1 } do -- both ends: a wall and two red lamps
	local cf = if e == 1 then frame(1, 1) else frame(tail, 1)
	part("RailEnd", Vector3.new(26.3, 6, 1.6), cf * CFrame.new(0, 8, 0), CONCRETE, M.Concrete, true)
	for _, x in { -6.4, 6.4 } do
		part("RailEndLamp", Vector3.new(1.4, 1.4, 0.4), cf * CFrame.new(x, 9, -e * 1), Color3.fromRGB(200, 24, 18), M.Neon, false)
	end
end

-- 4. Supports. Everything is measured from the deck's underside
local blocked, tallest = {}, 0
local others = OverlapParams.new()
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { root, workspace.Terrain }
local feet = {}
for _, u in D.supports do
	if u[1] > tail - 3 then
		continue
	end
	local cf, x = flat(u[1]), u[2]
	local beam = if #x == 1 then { -10, 10 } else { x[1] - 3.2, x[2] + 3.2 }
	local w, mid = beam[2] - beam[1], (beam[1] + beam[2]) / 2
	part("RailBeam", Vector3.new(w, 3.6, 7), cf * CFrame.new(mid, -1.9, 0), CONCRETE, M.Concrete, true)
	if #x == 2 then
		for _, z in { -3.6, 3.6 } do
			part("RailTrim", Vector3.new(w, 1.8, 0.3), cf * CFrame.new(mid, -1.3, z), NAVY, M.SmoothPlastic, false)
			part("RailLine", Vector3.new(w, 0.35, 0.34), cf * CFrame.new(mid, -2.4, z), BLUE, M.Neon, false)
		end
	end
	for _, o in x do
		local top = (cf * CFrame.new(o, -3.6, 0)).Position
		local foot = ground(top) - 2
		local h = top.Y - foot
		tallest = math.max(tallest, h)
		local at_ = CFrame.new(top.X, foot + h / 2, top.Z) * cf.Rotation
		part("RailPillar", Vector3.new(5.4, h, 6), at_, CONCRETE, M.Concrete, true)
		part("RailPlinth", Vector3.new(7.2, 4.4, 7.2), CFrame.new(top.X, foot + 2, top.Z) * cf.Rotation, CONCRETE, M.Concrete, true)
		table.insert(feet, top)
		for _, q in workspace:GetPartBoundsInBox(at_ + Vector3.new(0, 4, 0), Vector3.new(7.2, h - 8, 7.2), others) do
			if q.CanCollide and not q:FindFirstAncestor("Streetlight_Single") then
				table.insert(blocked, ("pillar at %d (%d, %d): %s"):format(u[1], top.X, top.Z, q:GetFullName()))
				break
			end
		end
	end
end

-- 5. Station: platforms on the inside of the bend. Their deck side is the model's right, so the front looks back along the line.
-- The model is not centred: its floor ends 10.87 from the pivot, so 24.1 keeps the train clear on the bend
local st = D.station
local before: CFrame? = nil
for k = 0, st.n - 1 do
	local cf = flat(st.at + (k - (st.n - 1) / 2) * st.step)
	local lift = if k % 2 == 0 then 0 else 0.05
	local now = place("Rail_Track_V3", cf * CFrame.new(st.side * 24.1, -30 + lift, 0) * CFrame.Angles(0, if st.side == 1 then math.pi else 0, 0)):GetPivot()
	if before then -- the wedge between two platforms on the bend: a slab just under their floor (38.04 above the model's foot, x -1.5 to 10.85, z -18.3 to 21.7)
		local a, b = before * Vector3.new(10.85, 0, if st.side == 1 then 21.7 else -18.3), now * Vector3.new(10.85, 0, if st.side == 1 then -18.3 else 21.7)
		local way = (b - a) * Vector3.new(1, 0, 1)
		local inward = Vector3.new(-way.Z, 0, way.X).Unit
		if inward:Dot(now.RightVector) > 0 then
			inward = -inward
		end
		local c = (a + b) / 2 + inward * 6.2
		c = Vector3.new(c.X, math.min(before.Y, now.Y) + 38 - 1.5, c.Z)
		part("RailSlab", Vector3.new(12.2, 3, way.Magnitude + 1.4), CFrame.lookAt(c, c + way), CONCRETE, M.Concrete, true)
	end
	before = now
end

-- 6. Street lamps that reach into the deck or stand in a pillar go
local lamps = 0
for _, city in CS:GetTagged("MapV2Shinbaya") do
	for _, m in city:GetDescendants() do
		if m:IsA("Model") and m.Name == "Streetlight_Single" then
			local box, size = m:GetBoundingBox()
			local p, out = m:GetPivot().Position, false
			for i = 1, #P do
				local d = (P[i] - p) * Vector3.new(1, 0, 1)
				if d.Magnitude < 15.5 and box.Y + size.Y / 2 > P[i].Y - 0.5 then
					out = true
					break
				end
			end
			for _, f in feet do
				out = out or ((f - p) * Vector3.new(1, 0, 1)).Magnitude < 6.5
			end
			if out then
				m:Destroy()
				lamps += 1
			end
		end
	end
end

-- 7. What else reaches into the space of deck and train
for d = 10, tail - 10, 20 do
	local cf = frame(d, 10)
	for _, q in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 11.7, 0), Vector3.new(25, 22.6, 20), others) do
		table.insert(blocked, ("deck at %d: %s"):format(d, q:GetFullName()))
		break
	end
end

-- 8. The train, for every player's own device
local shared_ = game:GetService("ReplicatedStorage")
local box = shared_:FindFirstChild("Railway") or Instance.new("Folder")
box.Name, box.Parent = "Railway", shared_
for _, c in box:GetChildren() do
	if not c:IsA("LuaSourceContainer") then
		c:Destroy()
	end
end
local train = Instance.new("Model")
train.Name = "Train"
for i, n in { "Rail_Train_V1", "Rail_Train_V2", "Rail_Train_V1" } do
	local car = kit[n]:Clone()
	car.Name = "Car" .. i
	for _, p in car:GetDescendants() do
		if p:IsA("BasePart") then -- scenery: no collision, no shadow
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			if p.Name:sub(1, 5) == "Neon_" then
				p:SetAttribute("NeonColor", p.Color)
				CS:AddTag(p, "NeonSign")
			end
		end
	end
	car.Parent = train
end
train.Parent = box
local line = Instance.new("StringValue")
line.Name, line.Value = "Line", H:JSONEncode({ line = D.line, last = tail, stop = st.at, bend = D.bend, side = st.side })
line.Parent = box
return ("BuildRailway: %d buildings out, %d deck pieces to %d, %d plain parts, tallest pillar %.1f, %d lamps out; script in ReplicatedStorage.Railway: %s\nblocked %d:\n%s"):format(
	gone, decks, tail, parts, tallest, lamps, tostring(box:FindFirstChildWhichIsA("LuaSourceContainer") ~= nil), #blocked, table.concat(blocked, "\n"))
