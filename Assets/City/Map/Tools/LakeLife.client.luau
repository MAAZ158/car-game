--!nocheck
-- Sakura regions, on this screen only: wind in the crowns, reeds and boats; petals that glow when the sun stands behind them; moving light on the lake bed.
-- (Points 8, 7 and 6 of Docs/REALISM.md. Roblox has none of the three itself.) Only things near the camera, fewer on phones.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes of the script switch parts of it, also while playing:
-- Wind, Glow, Caustics (true or false); CausticsOn = "Bed" (light lies on the ground under water) or "Water" (just above the surface);
-- (measured: "Bed" can't be seen through the water, neither at graphics level 21 nor at 3.)
-- SignU, SignV: 1 or -1, if the net of light breaks at the edges of its tiles.
local CS, RS, Lighting = game:GetService("CollectionService"), game:GetService("RunService"), game:GetService("Lighting")
local touch = game:GetService("UserInputService").TouchEnabled
local V3, up = Vector3.new, Vector3.yAxis
local TREES, REEDS, LIGHTS, TILES = if touch then 10 else 24, if touch then 6 else 14, if touch then 3 else 6, if touch then 40 else 120
local TREE_AT, REED_AT, TILE_AT = 130, 110, 60
for name, value in { Wind = true, Glow = true, Caustics = true, CausticsOn = "Water", SignU = 1, SignV = 1 } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local terrain = workspace.Terrain
local home = Instance.new("Folder")
home.Name, home.Parent = "LakeLife", workspace

local function day() -- 0 at night, 1 by day
	local t = Lighting.ClockTime
	return math.clamp(math.min(t - 6, 18 - t) / 1, 0, 1)
end

-- What moves: [thing] = { parts, their places at rest, pivot, how far, phase }
local trees, reeds, boats = {}, {}, {}
local MapCells = require(script.Parent:WaitForChild("MapCells")) -- looks only into the squares round the camera, not through every tree of the map
local function nearest(tag, spot, reach, most)
	return MapCells.tagged(tag, spot):near(workspace.CurrentCamera.CFrame.Position, reach, most)
end
local function rest(list, m) -- back to exactly where it was
	for i, p in list[m].parts do
		if p.Parent and (not list[m].owner or p.Parent.Parent == list[m].owner) then
			p.CFrame = list[m].rest[i]
		end
	end
	list[m] = nil
end
local function follow(list, found, take)
	local keep = {}
	for _, q in found do
		keep[q[2]] = true
		if not list[q[2]] then
			list[q[2]] = take(q[2], q[3])
		end
	end
	for m in list do
		if not keep[m] then
			rest(list, m)
		end
	end
end
local function entry(parts, pivot, far)
	local places = {}
	for i, p in parts do
		places[i] = p.CFrame
	end
	return { parts = parts, rest = places, pivot = pivot, far = far, phase = pivot.X * 0.021 + pivot.Z * 0.017 }
end
local crowns = {} -- the nearest crowns, for the glow
task.spawn(function()
	while true do
		local wind = script:GetAttribute("Wind")
		local found = nearest("TreeSwap", function(m)
			return m:GetAttribute("Foot")
		end, TREE_AT, TREES)
		crowns = found
		follow(trees, if wind then found else {}, function(m, foot)
			local near, parts, tall = m:FindFirstChild("Near"), {}, 0
			for _, n in { "Branches", "Blossom", "Leaves", "Needles" } do -- Leaves: bamboo
				local p = near and near:FindFirstChild(n)
				if p then
					table.insert(parts, p)
					tall = math.max(tall, p.Position.Y + p.Size.Y / 2 - foot.Y)
				end
			end
			-- turns round the fork of the trunk; a high crown moves about a third of a stud
			local e = if #parts == 2 then entry(parts, foot + up * tall * 0.22, (if m:GetAttribute("Bamboo") then 0.7 elseif m:GetAttribute("Mountain") then 0.95 else 0.34) / math.max(tall * 0.78, 12)) else nil -- tall bamboo sways about twice as far
			if e then
				e.owner = m
			end
			return e
		end)
		task.wait()
		local function pivot(m)
			local cf = m:GetAttribute("Rest")
			return cf and cf.Position
		end
		local function all(m)
			local parts = {}
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then
					table.insert(parts, p)
				end
			end
			return parts
		end
		follow(reeds, if wind then nearest("WindReed", pivot, REED_AT, REEDS) else {}, function(m, at)
			local parts = all(m)
			return if #parts > 0 then entry(parts, at, 0.045) else nil
		end)
		follow(boats, if wind then nearest("LakeBoat", pivot, 260, 6) else {}, function(m, at)
			local parts = all(m)
			return if #parts > 0 then entry(parts, at, 0.02) else nil
		end)
		task.wait(0.8)
	end
end)

-- Glow: light passes through petals. A few weak pink lights inside the nearest crowns, stronger when you look towards the sun
local lamps = {}
for i = 1, LIGHTS do
	local a = Instance.new("Attachment")
	a.Name, a.Parent = "PetalGlow", terrain
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows, l.Enabled, l.Parent = Color3.fromRGB(255, 190, 196), 24, 0, false, false, a
	lamps[i] = { a, l }
end
task.spawn(function()
	while true do
		local sun, look = day(), workspace.CurrentCamera.CFrame.LookVector
		local towards = math.max(0, look:Dot(Lighting:GetSunDirection()))
		for i, l in lamps do
			local q = crowns[i]
			local near = q and q[2]:FindFirstChild("Near")
			local p = near and near:FindFirstChild("Blossom")
			local on = p ~= nil and sun > 0 and script:GetAttribute("Glow") == true
			if on then
				l[1].WorldPosition = p.Position
				l[2].Brightness = sun * (0.22 + 0.55 * towards * towards)
			end
			l[2].Enabled = on
		end
		task.wait(0.15)
	end
end)

-- Caustics: a net of light that wanders over the bed where the water is shallow. Tiles of 5 studs, laid where the camera is;
-- each as bright as there is open water round it, so that the net fades out towards the shore and towards its own edge instead of ending in squares
local picture = workspace:WaitForChild("City"):GetAttribute("CausticsPicture")
local tiles, free, seen = {}, {}, {}
local SIDE = 5
if picture then
	for i = 1, TILES do
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = "Caustics", true, false, false, false, false, 1
		p.Size = V3(SIDE, 0.05, SIDE)
		local t = {}
		for k = 1, 2 do
			t[k] = Instance.new("Texture")
			t[k].Texture, t[k].Face, t[k].StudsPerTileU, t[k].StudsPerTileV, t[k].Transparency, t[k].Parent = picture, Enum.NormalId.Top, if k == 1 then 22 else 15, if k == 1 then 22 else 15, 1, p
		end
		free[i] = { part = p, a = t[1], b = t[2] }
	end
end
local dry, wet = RaycastParams.new(), RaycastParams.new()
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
wet.FilterType, wet.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
local fresh = 0
local function spot(cx, cz, y) -- a tile's place: { frame on the bed, water level, depth }, or false. Looked up once
	local key = cx * 100000 + cz
	if seen[key] == nil then
		local x, z = (cx + 0.5) * SIDE, (cz + 0.5) * SIDE
		local top = workspace:Raycast(V3(x, y + 60, z), V3(0, -160, 0), wet)
		local low = top and top.Material == Enum.Material.Water and workspace:Raycast(V3(x, y + 60, z), V3(0, -160, 0), dry)
		if not top then
			return nil -- not streamed in yet
		end
		seen[key] = false
		fresh += 1
		if low then
			local depth = top.Position.Y - low.Position.Y
			if depth > 0.5 and depth < 6 and low.Normal.Y > 0.75 then
				local n = low.Normal
				local side = (Vector3.xAxis - n * n.X).Unit
				local open = true -- water at all four corners: just above the surface a tile would else lie on the shore
				for _, c in { { -1, -1 }, { -1, 1 }, { 1, -1 }, { 1, 1 } } do
					local hit = workspace:Raycast(V3(x + c[1] * SIDE / 2, y + 60, z + c[2] * SIDE / 2), V3(0, -160, 0), wet)
					open = open and hit ~= nil and hit.Material == Enum.Material.Water
				end
				local share = 0 -- how much of the surroundings is water: 0 at the shore, 1 two tiles away from it
				for a = 0, if open then 11 else -1 do
					local far = if a % 2 == 0 then 1.1 * SIDE else 1.9 * SIDE
					local hit = workspace:Raycast(V3(x + math.cos(a * math.pi / 6) * far, y + 60, z + math.sin(a * math.pi / 6) * far), V3(0, -160, 0), wet)
					share += if hit and hit.Material == Enum.Material.Water then 1 / 12 else 0
				end
				seen[key] = { CFrame.fromMatrix(low.Position + n * 0.12, side, n), top.Position.Y, depth, open, share }
			end
		end
	end
	return seen[key]
end
task.spawn(function()
	while picture do
		local cam = workspace.CurrentCamera.CFrame
		local on = script:GetAttribute("Caustics") == true and day() > 0
		local want, list = {}, {}
		local onWater = script:GetAttribute("CausticsOn") == "Water"
		if on then
			local mid = cam.Position + cam.LookVector * V3(1, 0, 1) * 20
			local cx, cz = math.floor(mid.X / SIDE), math.floor(mid.Z / SIDE)
			local r = math.ceil(TILE_AT / SIDE)
			for dx = -r, r do
				for dz = -r, r do
					local d = math.sqrt(dx * dx + dz * dz) * SIDE
					local s = d < TILE_AT and spot(cx + dx, cz + dz, cam.Position.Y)
					if s and (s[4] or not onWater) then
						table.insert(list, { d, (cx + dx) * 100000 + cz + dz, s, cx + dx, cz + dz })
					end
					if fresh >= 30 then
						fresh = 0
						task.wait() -- the first look-up is spread over some frames
					end
				end
			end
			table.sort(list, function(a, b)
				return a[1] < b[1]
			end)
		end
		local rim = if #list > TILES then list[TILES][1] else TILE_AT -- the net fades out before it runs out of tiles
		for i = 1, math.min(#list, TILES) do
			want[list[i][2]] = list[i]
		end
		for key, t in tiles do
			if not want[key] then
				t.part.Parent = nil
				tiles[key] = nil
				table.insert(free, t)
			end
		end
		for key, q in want do
			local t = tiles[key]
			if not t then
				t = table.remove(free)
				tiles[key] = t
			end
			local s = q[3]
			t.part.CFrame = if onWater then CFrame.new((q[4] + 0.5) * SIDE, s[2] + 0.07, (q[5] + 0.5) * SIDE) else s[1]
			t.x, t.z = q[4] * SIDE, q[5] * SIDE
			-- strongest in one to three studs of water, gone where it is deep, at the shore and far from the camera
			local k = math.clamp((s[3] - 0.4) / 0.8, 0, 1) * math.clamp((6 - s[3]) / 3, 0, 1) * math.clamp((rim - q[1]) / math.min(rim * 0.45, 25), 0, 1) * (if onWater then math.clamp((s[5] - 0.4) / 0.6, 0, 1) else 1) * day()
			t.shine = 1 - k * (if onWater then 0.27 else 0.6)
			t.a.Transparency, t.b.Transparency = t.shine, t.shine
			t.part.Parent = home
		end
		task.wait(0.5)
	end
end)

-- One clock for everything that moves, 30 times a second
local clock, last = 0, 0
local parts, frames = {}, {}
RS.PreRender:Connect(function(dt)
	clock += dt
	if clock - last < 1 / 31 then
		return
	end
	last = clock
	local wind = workspace.GlobalWind
	local force = math.clamp(wind.Magnitude / 7, 0, 2)
	local to = if wind.Magnitude > 0.1 then (wind * V3(1, 0, 1)).Unit else Vector3.xAxis
	local axis = up:Cross(to)
	table.clear(parts)
	table.clear(frames)
	local function sway(list, slow, lift)
		for _, e in list do
			-- gusts run over the land with the wind; between them it is nearly still
			local t = clock * slow - e.phase
			local gust = 0.55 + 0.45 * math.noise(clock * 0.13 - (e.pivot:Dot(to)) * 0.004, 3.7) * 2
			local a = e.far * force * gust * (0.35 + math.sin(t) * 0.7 + math.sin(t * 2.3 + 1) * 0.3)
			local b = e.far * force * gust * math.sin(t * 0.8 + 2) * 0.35
			local turn = CFrame.new(e.pivot + up * (if lift then lift * math.sin(t * 0.9) else 0)) * CFrame.fromAxisAngle(axis, a) * CFrame.fromAxisAngle(to, b) * CFrame.new(-e.pivot)
			for i, p in e.parts do
				-- the mountains' trees are used again elsewhere: then they no longer belong to this entry
				if p.Parent and (not e.owner or p.Parent.Parent == e.owner) then
					table.insert(parts, p)
					table.insert(frames, turn * e.rest[i])
				end
			end
		end
	end
	sway(trees, 1.1)
	sway(reeds, 1.9)
	sway(boats, 0.9, 0.09)
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	local su, sv = script:GetAttribute("SignU"), script:GetAttribute("SignV")
	for _, t in tiles do -- the two nets wander against each other; every tile continues its neighbour's pattern
		local x, z = t.x * su, t.z * sv
		t.a.OffsetStudsU, t.a.OffsetStudsV = (x + clock * 0.9) % 22, (z + clock * 0.5) % 22
		t.b.OffsetStudsU, t.b.OffsetStudsV = (x - clock * 0.7) % 15, (z + clock * 0.8) % 15
	end
end)
