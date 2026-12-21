--!nocheck
-- M3b: dealership plot ground. Run in EDIT mode in CarGame_MapV2 after BuildMarkers and BuildDealerships, before BuildJunctions
-- (its kerbs open where a driveway reaches the road). For every plot in markers.json:
--   1. terrain above the pad top is cleared inside the 110 x 120 footprint plus MARGIN on every side;
--   2. where the ground under a pad edge is more than GAP below the pad, a concrete skirt fills down to it;
--   3. a sloped driveway runs from the garage bay (plot x 19..41, as BuildDealerships lays it out) to its road's edge.
-- Everything it makes is tagged MapV2Plot and destroyed first on a rerun. Returns, per plot, the largest height of ground left above the
-- pad before and after, and the largest step at either end of the driveway.
assert(game.PlaceId == 101347881120570, "LevelPlots: wrong place, only CarGame_MapV2 (101347881120570)")
local CS = game:GetService("CollectionService")
local H = game:GetService("HttpService")
local TAG = "MapV2Plot"
local PLOT_W, PLOT_D, ROAD_TOP = 110, 120, 0.2 -- as BuildMarkers
local MARGIN, GAP = 4, 0.3
local BAY_X0, BAY_X1 = 19, 41
local MAX_OUT = 60 -- a driveway is at most this long
-- M3c: plots whose driveway may slide along the pad front (within the pad) to where the road is nearest the pad height, when the
-- garage bay faces a steep stretch of road. D19: hanamori_rd climbs 10 along its front, so the bay's driveway was 36%.
local SLIDE = { D19 = true }

local d = game.ServerStorage.MapV2Data
local t = {}
while d:FindFirstChild("Markers" .. #t + 1) do
	table.insert(t, d["Markers" .. #t + 1].Value)
end
local M = H:JSONDecode(table.concat(t))
local city = workspace.City
for _, p in CS:GetTagged(TAG) do
	p:Destroy()
end
for _, p in city.Plots:GetChildren() do
	if p.Name == "Driveway" then -- the M3a one from BuildMarkers
		p:Destroy()
	end
end

local function include(list: { Instance }): RaycastParams
	local r = RaycastParams.new()
	r.FilterType = Enum.RaycastFilterType.Include
	r.FilterDescendantsInstances = list
	r.IgnoreWater = true
	return r
end
local onTerrain, onRoads = include({ workspace.Terrain }), include({ city.Roads })
local function part(name: string, size: Vector3, cf: CFrame, class: string?): BasePart
	local p = Instance.new(class or "Part") :: BasePart
	p.Name, p.Anchored, p.Size, p.CFrame = name, true, size, cf
	p.Color, p.Material = Color3.fromRGB(92, 94, 100), Enum.Material.Concrete
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	CS:AddTag(p, TAG)
	p.Parent = city.Plots
	return p
end

-- A flat triangle (top face a-b-c), 1 thick, from two right wedges split at the foot of the height on the longest side.
local function triangle(a: Vector3, b: Vector3, c: Vector3, name: string)
	if (b - c).Magnitude > (a - b).Magnitude and (b - c).Magnitude >= (a - c).Magnitude then
		a, b, c = b, c, a
	elseif (a - c).Magnitude > (a - b).Magnitude then
		a, b, c = a, c, b
	end
	local foot = a + (b - a) * ((c - a):Dot(b - a) / (b - a):Dot(b - a))
	for _, corner in { a, b } do
		if (corner - foot).Magnitude > 0.05 and (foot - c).Magnitude > 0.05 then
			local y, z = (corner - foot).Unit, (foot - c).Unit
			local x = y:Cross(z)
			local up = if x.Y > 0 then x else -x
			part(name, Vector3.new(1, (corner - foot).Magnitude + 0.05, (foot - c).Magnitude), CFrame.fromMatrix((corner + c - y * 0.05) / 2 - up * 0.5, x, y, z), "WedgePart")
		end
	end
end

-- Points over the footprint plus MARGIN, every 2 studs, as plot-local CFrames at pad top height.
local function grid(top: CFrame): { CFrame }
	local out = {}
	for x = -PLOT_W / 2 - MARGIN, PLOT_W / 2 + MARGIN, 2 do
		for z = -PLOT_D / 2 - MARGIN, PLOT_D / 2 + MARGIN, 2 do
			table.insert(out, top * CFrame.new(x, 0, z))
		end
	end
	return out
end
local function above(top: CFrame, inside: boolean): (number, { CFrame }) -- the most ground above the pad top, and the spots with any
	local most, spots = 0, {}
	for _, c in grid(top) do
		local l = top:PointToObjectSpace(c.Position)
		local hit = workspace:Raycast(c.Position + Vector3.new(0, 40, 0), Vector3.new(0, -39.97, 0), onTerrain)
		if hit then
			table.insert(spots, c)
			if not inside or (math.abs(l.X) <= PLOT_W / 2 and math.abs(l.Z) <= PLOT_D / 2) then
				most = math.max(most, hit.Position.Y - c.Position.Y)
			end
		end
	end
	return most, spots
end

local rows, worst = {}, 0
for _, p in M.dealership_plots do
	local pos = Vector3.new(table.unpack(p.pos))
	local cf = CFrame.lookAt(pos, pos + Vector3.new(table.unpack(p.look))) * CFrame.new(0, -ROAD_TOP, 0)
	local top = cf * CFrame.new(0, ROAD_TOP + 0.05, 0) -- the pad's top face (BuildMarkers: 1 thick, centre at ROAD_TOP + 0.05 - 0.5)
	local before = above(top, true)

	-- 1. Clear: every pass a little deeper and wider (drawn ground stands up to 2 over its fill; the same cut twice empties no more).
	local after = before
	for pass = 0, 5 do
		local _, spots = above(top, false)
		after = select(1, above(top, true))
		if #spots == 0 then
			after = 0
			break
		end
		if pass == 5 then
			break
		end
		for _, c in spots do
			workspace.Terrain:FillBlock(c * CFrame.new(0, (30 - pass * 0.8) / 2, 0), Vector3.new(4 + pass, 30 + pass * 0.8, 4 + pass), Enum.Material.Air)
		end
		task.wait(0.3) -- terrain raycasts see an edit only after a frame
	end

	-- 2. Skirts under the pad edges, 10-stud pieces.
	local skirts = 0
	for _, side in { { PLOT_W / 2, 0, PLOT_D }, { -PLOT_W / 2, 0, PLOT_D }, { 0, PLOT_D / 2, PLOT_W }, { 0, -PLOT_D / 2, PLOT_W } } do
		local along = if side[1] ~= 0 then Vector3.new(0, 0, 1) else Vector3.new(1, 0, 0)
		local n = math.ceil(side[3] / 10)
		for k = 1, n do
			local c = Vector3.new(side[1], 0, side[2]) + along * ((k - 0.5) * side[3] / n - side[3] / 2)
			local low = math.huge
			for _, f in { -0.5, 0, 0.5 } do
				local q = (top * CFrame.new(c + along * f * side[3] / n - Vector3.new(side[1], 0, side[2]).Unit * 0.5)).Position
				local hit = workspace:Raycast(q + Vector3.new(0, 5, 0), Vector3.new(0, -66, 0), onTerrain) -- from above: a ray that starts inside the ground misses it
				low = math.min(low, if hit then hit.Position.Y else q.Y - 60)
			end
			local bottom = top.Position.Y - 1
			if bottom - low > GAP then
				local h = bottom - low + 2
				local sz = if side[1] ~= 0 then Vector3.new(1, h, side[3] / n + 0.05) else Vector3.new(side[3] / n + 0.05, h, 1)
				part("PadSkirt", sz, top * CFrame.new(c - Vector3.new(side[1], 0, side[2]).Unit * 0.5) * CFrame.new(0, -1 - h / 2 + 0.01, 0))
				skirts += 1
			end
		end
	end

	-- 3. Driveway: out along the plot's front (-Z) from the bay until every one of three lines across it is over the road.
	local function reach(X0: number, X1: number): (number, number?)
		local o, y0 = 0, nil
		while o < MAX_OUT do
			local all = true
			for _, x in { X0 + 1, (X0 + X1) / 2, X1 - 1 } do
				local hit = workspace:Raycast((top * CFrame.new(x, 8, -PLOT_D / 2 - o)).Position, Vector3.new(0, -20, 0), onRoads)
				all = all and hit ~= nil
				if hit and x == (X0 + X1) / 2 then
					y0 = hit.Position.Y
				end
			end
			if all then
				return o, y0
			end
			o += 0.5
		end
		return o, nil
	end
	local BAY_X0, BAY_X1 = BAY_X0, BAY_X1
	if SLIDE[p.id] then
		local best = math.huge
		for x0 = -PLOT_W / 2 + 2, PLOT_W / 2 - 2 - (BAY_X1 - BAY_X0) do
			local o, y0 = reach(x0, x0 + BAY_X1 - BAY_X0)
			local g = if y0 then math.abs(y0 - top.Position.Y) / math.max(o, 0.5) else math.huge
			if g < best then
				best, BAY_X0, BAY_X1 = g, x0, x0 + 22
			end
		end
	end
	local out, roadY = 0, nil
	while out < MAX_OUT do
		local all, ys = true, {}
		for _, x in { BAY_X0 + 1, (BAY_X0 + BAY_X1) / 2, BAY_X1 - 1 } do
			local hit = workspace:Raycast((top * CFrame.new(x, 8, -PLOT_D / 2 - out)).Position, Vector3.new(0, -20, 0), onRoads)
			all = all and hit ~= nil
			if hit then
				table.insert(ys, hit.Position.Y)
			end
		end
		if #ys > 0 and roadY == nil then
			roadY = ys[1]
		end
		if all then
			break
		end
		out += 0.5
	end
	local stepPad, stepRoad = 0, 0
	if roadY then
		-- Two triangles: corners on the pad top (0.5 onto the pad) and on the road surface at each side, so neither end has a step.
		local function onRoad(x: number): Vector3
			local q = (top * CFrame.new(x, 0, -PLOT_D / 2 - out)).Position
			local hit = workspace:Raycast(q + Vector3.new(0, 8, 0), Vector3.new(0, -20, 0), onRoads)
			return Vector3.new(q.X, (if hit then hit.Position.Y else roadY) - 0.02, q.Z)
		end
		local p0, p1 = (top * CFrame.new(BAY_X0, 0, -PLOT_D / 2 + 0.5)).Position, (top * CFrame.new(BAY_X1, 0, -PLOT_D / 2 + 0.5)).Position
		local r0, r1 = onRoad(BAY_X0), onRoad(BAY_X1)
		triangle(p0, p1, r1, "Driveway")
		triangle(p0, r1, r0, "Driveway")
		task.wait()
		-- Steps: the top at each seam against the surface just past it.
		local onAll = include({ city.Plots, city.Roads, workspace:FindFirstChild("Dealerships") })
		local function y(q: Vector3): number?
			local h2 = workspace:Raycast(q + Vector3.new(0, 6, 0), Vector3.new(0, -12, 0), onAll)
			return h2 and h2.Position.Y
		end
		for _, x in { BAY_X0 + 1, (BAY_X0 + BAY_X1) / 2, BAY_X1 - 1 } do
			local p0, p1 = y((top * CFrame.new(x, 0, -PLOT_D / 2 + 0.6)).Position), y((top * CFrame.new(x, 0, -PLOT_D / 2 - 0.6)).Position)
			if p0 and p1 then
				stepPad = math.max(stepPad, math.abs(p0 - p1))
			end
			local r0 = y((top * CFrame.new(x, 0, -PLOT_D / 2 - out + 0.6)).Position)
			local r1 = y((top * CFrame.new(x, 0, -PLOT_D / 2 - out - 1.5)).Position)
			if r0 and r1 then
				stepRoad = math.max(stepRoad, math.abs(r0 - r1))
			end
		end
	end
	worst = math.max(worst, after)
	local grade = if roadY then math.abs(roadY - top.Position.Y) / math.max(out, 0.5) * 100 else 0
	table.insert(rows, ("%s %.2f>%.2f skirts %d drive %s at x %d..%d grade %.0f%% steps %.2f/%.2f"):format(p.id, before, after, skirts,
		if roadY then ("%.1f"):format(out) else "NO ROAD", BAY_X0, BAY_X1, grade, stepPad, stepRoad))
end
local msg = ("LevelPlots: %d plots, most ground left above a pad %.2f\n%s"):format(#rows, worst, table.concat(rows, "\n"))
print(msg)
return msg
