--!nocheck
-- N1: lanes and paved courtyards between the Shinbaya buildings. Run in EDIT mode in CarGame_MapV2, after BuildShinbaya (a rerun of that one brings
-- back the street lamps this script takes out of the lane mouths). Reads ServerStorage.MapV2Data.ShinbayaLanes (Data/shinbaya_lanes.json as text).
-- Heights are measured here on the real ground: every slab lies just above the highest point under it. No terrain is changed.
-- A rerun replaces everything it made.
local ONLY = nil -- { "L90", "Drift yard" } builds just these; nil builds all
assert(game.PlaceId == 101347881120570, "BuildShinbayaLanes: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = H:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("ShinbayaLanes").Value)
local terrain, TAG, M = workspace.Terrain, "MapV2ShinbayaLanes", Enum.Material
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "ShinbayaLanes"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local W, STEP, MAX, SOFT = D.width, 8, 0.11, 0.035 -- lane width, distance between measured points, steepest grade, biggest change of grade
local ASPHALT, LINE, IRON = Color3.fromRGB(47, 48, 54), Color3.fromRGB(214, 212, 204), Color3.fromRGB(58, 56, 54)
local LOOK = { -- courtyards: colour, material, shine
	["City centre"] = { Color3.fromRGB(96, 92, 100), M.Pavement, 0 },
	["Night market"] = { Color3.fromRGB(104, 92, 84), M.Pavement, 0 },
	["Drift yard"] = { Color3.fromRGB(38, 39, 44), M.Asphalt, 0 },
	["Blossom garden"] = { Color3.fromRGB(150, 140, 126), M.Slate, 0 },
	["Car park"] = { Color3.fromRGB(58, 59, 64), M.Asphalt, 0 },
}
local made, notes = { parts = 0, lanes = 0, yards = 0, lamps = 0, manholes = 0 }, {}
local function wanted(name: string): boolean
	return ONLY == nil or table.find(ONLY, name) ~= nil
end
local function part(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, decor: boolean?)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material = name, true, false, size, cf, color, mat
	p.TopSurface, p.BottomSurface, p.CastShadow = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, false
	if decor then
		p.CanCollide, p.CanQuery = false, false
	end
	p.Parent = root
	made.parts += 1
	return p
end

-- Ground: terrain, or a road, pavement or courtyard slab lying up to 3 above it. Buildings and anything higher don't count.
local onlyTerrain, solid = RaycastParams.new(), RaycastParams.new()
onlyTerrain.FilterType, onlyTerrain.FilterDescendantsInstances, onlyTerrain.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local skip = CS:GetTagged("MapV2Shinbaya")
table.insert(skip, terrain)
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, skip
local function ground(x: number, z: number): number?
	local t = workspace:Raycast(Vector3.new(x, 70, z), Vector3.new(0, -140, 0), onlyTerrain)
	if not t then
		return nil
	end
	local y = t.Position.Y
	local s = workspace:Raycast(Vector3.new(x, y + 3, z), Vector3.new(0, -6, 0), solid)
	if s and s.Normal.Y > 0.9 and s.Instance.CanCollide then
		y = math.max(y, s.Position.Y)
	end
	return y
end

-- Lanes lie in a courtyard's slope, not level: without this one edge stands up to 0.6 above the paving
local onYard = RaycastParams.new()
onYard.FilterType = Enum.RaycastFilterType.Include
local function yardAt(p: Vector3): number?
	local r = workspace:Raycast(Vector3.new(p.X, 70, p.Z), Vector3.new(0, -140, 0), onYard)
	return r and r.Position.Y
end
local function sideOf(dir: Vector3, at: Vector3): Vector3
	local side = dir:Cross(Vector3.yAxis).Unit
	local r, l = yardAt(at + side * 10), yardAt(at - side * 10)
	if r and l then
		side = Vector3.new(side.X * 20, r - l, side.Z * 20)
		side = (side - dir * side:Dot(dir)).Unit
	end
	return side
end

-- Courtyards first: strips in one sloping plane, just above the ground
for _, yard in D.yards do
	if not wanted(yard.n) then
		continue
	end
	local ca, sa = math.cos(math.rad(yard.a)), math.sin(math.rad(yard.a))
	local function world(u: number, v: number): (number, number)
		return u * ca - v * sa, u * sa + v * ca
	end
	local pts, n = {}, 0
	local su, sv, sy, suu, svv, suv, suy, svy = 0, 0, 0, 0, 0, 0, 0, 0
	local mu, mv = yard.s[1][1], yard.s[1][3]
	for i, s in yard.s do
		if i % 3 == 1 then
			for u = s[1], s[2], 12 do
				local y = ground(world(u, s[3]))
				if y then
					local a, b = u - mu, s[3] - mv
					table.insert(pts, { a, b, y })
					n += 1
					su += a
					sv += b
					sy += y
					suu += a * a
					svv += b * b
					suv += a * b
					suy += a * y
					svy += b * y
				end
			end
		end
	end
	-- least squares: y = c + p * a + q * b
	local xx, zz, xz, xy, zy = suu - su * su / n, svv - sv * sv / n, suv - su * sv / n, suy - su * sy / n, svy - sv * sy / n
	local det = xx * zz - xz * xz
	local p, q = (xy * zz - zy * xz) / det, (zy * xx - xy * xz) / det
	local c, up, low = (sy - p * su - q * sv) / n, 0, 0
	for _, t in pts do
		local over = t[3] - (c + p * t[1] + q * t[2])
		up, low = math.max(up, over), math.min(low, over)
	end
	c += up + 0.08
	local look = LOOK[yard.n]
	local ux, uz = world(1, 0)
	local vx, vz = world(0, 1)
	local along, across = Vector3.new(ux, p, uz).Unit, Vector3.new(vx, q, vz).Unit
	local normal = across:Cross(along).Unit
	for _, s in yard.s do
		local u, v = (s[1] + s[2]) / 2, s[3]
		local x, z = world(u, v)
		local top = Vector3.new(x, c + p * (u - mu) + q * (v - mv), z)
		local thick = 2 + up - low
		part("Yard", Vector3.new((s[2] - s[1]) * math.sqrt(1 + p * p), thick, yard.w * math.sqrt(1 + q * q) + 0.02), CFrame.fromMatrix(top - normal * thick / 2, along, normal, along:Cross(normal)), look[1], look[2])
	end
	made.yards += 1
	table.insert(notes, ("%s: ground %.1f above to %.1f below its middle plane, slope %.1f%%"):format(yard.n, up, -low, 100 * math.sqrt(p * p + q * q)))
	task.wait()
end

-- Lanes
local paved = {}
for _, p in root:GetChildren() do
	table.insert(paved, p)
end
onYard.FilterDescendantsInstances = paved
local flat = {}
for _, lane in D.lanes do
	if not wanted(lane.id) then
		continue
	end
	local P, len = {}, 0
	for i, q in lane.p do
		P[i] = Vector3.new(q[1], 0, q[2])
		if i > 1 then
			len += (P[i] - P[i - 1]).Magnitude
		end
	end
	local n = math.max(4, math.round(len / STEP))
	local d, Q, k, walked = len / n, { P[1] }, 2, 0
	for i = 1, n - 1 do
		local want = i * d
		while k < #P and walked + (P[k] - P[k - 1]).Magnitude < want do
			walked += (P[k] - P[k - 1]).Magnitude
			k += 1
		end
		Q[i + 1] = P[k - 1]:Lerp(P[k], (want - walked) / math.max((P[k] - P[k - 1]).Magnitude, 0.01))
	end
	Q[n + 1] = P[#P]
	-- highest ground across the lane at every point, then no steeper than MAX; the first and last piece may be a short ramp over the kerb
	local y = {}
	for i, c in Q do
		local dir = (Q[math.min(i + 1, #Q)] - Q[math.max(i - 1, 1)]).Unit
		local side, best = Vector3.new(-dir.Z, 0, dir.X), nil
		for _, off in { -10, -5, 0, 5, 10 } do
			for _, fw in if i == 1 then { 0, 3, 6 } elseif i == #Q then { 0, -3, -6 } else { -4, 0, 4 } do -- mouths: the pavement just inside counts
				local g = ground(c.X + side.X * off + dir.X * fw, c.Z + side.Z * off + dir.Z * fw)
				if g then
					best = if best then math.max(best, g) else g
				end
			end
		end
		local l, mid, r = yardAt(c - side * 10), yardAt(c), yardAt(c + side * 10)
		y[i] = (if l and mid and r then mid else best or 0) + 0.12
	end
	-- only ever raised: level at the sharp bends (pads), no steeper than MAX, and no sudden change of slope, or slabs stick up at the bends
	local level = {}
	for _, b in D.pads do
		local at = {}
		for i, c in Q do
			if (c.X - b[1]) ^ 2 + (c.Z - b[2]) ^ 2 < (b[3] + 2) ^ 2 then
				table.insert(at, i)
			end
		end
		if #at > 1 then
			table.insert(level, at)
		end
	end
	for _ = 1, 80 do
		for i = 2, n + 1 do
			y[i] = math.max(y[i], y[i - 1] - MAX * d)
		end
		for i = n, 1, -1 do
			y[i] = math.max(y[i], y[i + 1] - MAX * d)
		end
		for i = 2, n do
			local bend = y[i - 1] + y[i + 1] - 2 * y[i]
			if bend > SOFT * d then
				y[i] += (bend - SOFT * d) / 2
			elseif bend < -SOFT * d then
				local low = if y[i - 1] < y[i + 1] then i - 1 else i + 1
				y[low] += (-bend - SOFT * d) / 2
			end
		end
		for _, at in level do
			local top = -math.huge
			for _, i in at do
				top = math.max(top, y[i])
			end
			for _, i in at do
				y[i] = top
			end
		end
	end
	for i, c in Q do
		Q[i] = Vector3.new(c.X, y[i], c.Z)
	end
	-- few long slabs: leave out points that lie within 0.07 of the line between their neighbours
	local keep = { 1 }
	while keep[#keep] < #Q do
		local a, b = keep[#keep], keep[#keep] + 1
		while b < #Q do
			local ok = true
			for m = a + 1, b do
				local t = (m - a) / (b + 1 - a)
				if (Q[a]:Lerp(Q[b + 1], t) - Q[m]).Magnitude > 0.07 then
					ok = false
					break
				end
			end
			if not ok then
				break
			end
			b += 1
		end
		table.insert(keep, b)
	end
	local steep = 0
	for j = 1, #keep - 1 do
		local a, b = Q[keep[j]], Q[keep[j + 1]]
		local dir, l = (b - a).Unit, (b - a).Magnitude
		steep = math.max(steep, math.abs(b.Y - a.Y) / Vector3.new(b.X - a.X, 0, b.Z - a.Z).Magnitude)
		-- longer at bends, so that the outer edge has no gap
		local function more(o: Vector3?): number
			return if o then math.min(W / 2 * math.tan(math.acos(math.clamp(dir:Dot(o), -1, 1)) / 2), 6) else 0
		end
		local e0 = more(j > 1 and (a - Q[keep[j - 1]]).Unit or nil)
		local e1 = more(j < #keep - 1 and (Q[keep[j + 2]] - b).Unit or nil)
		local mid = (a - dir * e0 + b + dir * e1) / 2
		local side = sideOf(dir, (a + b) / 2)
		local cf = CFrame.fromMatrix(mid, side, side:Cross(dir), -dir)
		part("Lane", Vector3.new(W, 2.4, l + e0 + e1), cf * CFrame.new(0, -1.2, 0), ASPHALT, M.Asphalt)
		if l > 3 then
			local cl = CFrame.fromMatrix((a + b) / 2, side, side:Cross(dir), -dir)
			for _, s in { -1, 1 } do
				part("EdgeLine", Vector3.new(0.35, 0.05, l), cl * CFrame.new(s * (W / 2 - 1), 0.025, 0), LINE, M.SmoothPlastic, true)
			end
		end
	end
	-- mouths: a ramp from the lane's end down into the street, its foot just under the lowest road surface
	for _, e in { { Q[1], Q[2] }, { Q[#Q], Q[#Q - 1] } } do
		local out = Vector3.new(e[1].X - e[2].X, 0, e[1].Z - e[2].Z).Unit
		local across, reach, foot = Vector3.new(-out.Z, 0, out.X), 6, e[1].Y
		for _ = 1, 6 do -- again with the length the drop needs
			foot = e[1].Y
			for _, off in { -9, -4.5, 0, 4.5, 9 } do
				local at = e[1] + out * reach + across * off
				local hit = workspace:Raycast(at + Vector3.new(0, 2, 0), Vector3.new(0, -6, 0), solid) -- the street, also where it lies high above the terrain
				local g = if hit then hit.Position.Y else ground(at.X, at.Z)
				if g and g > e[1].Y - 4 then
					foot = math.min(foot, g - 0.03)
				end
			end
			reach = math.clamp((e[1].Y - foot) / 0.13, 5, 18)
		end
		local to = e[1] + out * reach
		to = Vector3.new(to.X, foot, to.Z)
		local from = e[1] - out * 0.05
		local dir = (to - from).Unit
		local side = dir:Cross(Vector3.yAxis).Unit
		part("Mouth", Vector3.new(W, 1.2, (to - from).Magnitude), CFrame.fromMatrix((from + to) / 2, side, side:Cross(dir), -dir) * CFrame.new(0, -0.6, 0), ASPHALT, M.Asphalt)
		steep = math.max(steep, (e[1].Y - foot) / reach)
	end
	-- stop lines before the street, manholes on the way
	for _, e in { { Q[4], Q[3] }, { Q[#Q - 3], Q[#Q - 2] } } do
		local dir = (e[2] - e[1]).Unit
		local side = dir:Cross(Vector3.yAxis).Unit
		part("StopLine", Vector3.new(W / 2 - 1.5, 0.06, 1.2), CFrame.fromMatrix(e[2], side, side:Cross(dir), -dir) * CFrame.new(-(W / 4 - 0.4), 0.03, 0), LINE, M.SmoothPlastic, true)
	end
	for i = 9, #Q - 8, 14 do
		local dir = (Q[i + 1] - Q[i]).Unit
		local side = sideOf(dir, Q[i])
		local cf = CFrame.fromMatrix(Q[i], side, side:Cross(dir), -dir) * CFrame.new(if i % 2 == 0 then 3 else -3, 0.03, 0) * CFrame.Angles(0, 0, math.pi / 2)
		part("Manhole", Vector3.new(0.08, 3, 3), cf, IRON, M.DiamondPlate, true).Shape = Enum.PartType.Cylinder
		made.manholes += 1
	end
	for i, c in Q do
		table.insert(flat, c)
	end
	made.lanes += 1
	if steep > 0.13 then
		table.insert(notes, ("%s: steepest piece %.0f%%"):format(lane.id, steep * 100))
	end
	task.wait()
end
-- Wider paving at sharp bends, level with the lane
for _, b in D.pads do
	local near, best = nil, 6
	for _, c in flat do
		local r = math.sqrt((c.X - b[1]) ^ 2 + (c.Z - b[2]) ^ 2)
		if r < best then
			near, best = c, r
		end
	end
	if near then
		part("BendPad", Vector3.new(2, b[3] * 2, b[3] * 2), CFrame.new(b[1], near.Y - 1.03, b[2]) * CFrame.Angles(0, 0, math.pi / 2), ASPHALT, M.Asphalt).Shape = Enum.PartType.Cylinder
	end
end
-- Street lamps of BuildShinbaya that stand in a lane's mouth
for _, city in CS:GetTagged("MapV2Shinbaya") do
	for _, m in city:GetDescendants() do
		if m:IsA("Model") and m.Name == "Streetlight_Single" then
			local at = m:GetPivot().Position
			for _, c in flat do
				if (Vector3.new(at.X, 0, at.Z) - Vector3.new(c.X, 0, c.Z)).Magnitude < W / 2 + 1.5 then
					m:Destroy()
					made.lamps += 1
					break
				end
			end
		end
	end
end
return ("BuildShinbayaLanes: %d lanes, %d courtyards, %d parts, %d manholes, %d street lamps taken out\n%s"):format(made.lanes, made.yards, made.parts, made.manholes, made.lamps, table.concat(notes, "\n"))
