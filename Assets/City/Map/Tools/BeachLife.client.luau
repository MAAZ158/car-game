--!nocheck
-- Yuhi Beach, on this screen only: swell that runs in, breaks and runs up the sand; foam that spreads and fades; wet, shining sand behind it; a net of light on the shallow bed;
-- tyre tracks and footprints that the next wave takes away; spray at the rocks, sea mist, sand in the wind, gulls. At night the breaking waves glow blue.
-- Nothing is sent over the network and nothing new is made while you drive: all pieces stand ready and are only moved. Only round the camera.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes, also while playing:
-- On, Glow (blue at night), Period (seconds between two waves), Height (studs), Flip (true if the foam's bright lip lies on the side of the sea).
local RS, Run, HS, Players = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("HttpService"), game:GetService("Players")
local touch = game:GetService("UserInputService").TouchEnabled
local V3, rgb, up = Vector3.new, Color3.fromRGB, Vector3.yAxis
for name, value in { On = true, Glow = true, Period = 6.5, Height = 1.7, Flip = false } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local kit, data = RS:WaitForChild("BeachKit"), RS:WaitForChild("BeachData")
local X0, Z0, X1, Z1 = data:GetAttribute("X0"), data:GetAttribute("Z0"), data:GetAttribute("X1"), data:GetAttribute("Z1")
local plan = HS:JSONDecode(data:WaitForChild("Shore").Value)
local S = plan.shore -- { x, z, direction to the sea x, z, rocky, height of the sand 8, 16, 24, 36, 50 inland }
local REACH, MOST = if touch then 260 else 460, if touch then 24 else 46 -- studs round the camera; pieces of shore at once (20 studs each)
local EVERY = if touch then 2 else 1 -- frames between two moves
local LEN, AT = 34, { 0, 8, 16, 24, 36, 50 }
local AWAY = CFrame.new(0, 21000, 0)
local home = Instance.new("Folder")
home.Name, home.Parent = "BeachLife", workspace

local function sand(s, d) -- height of the sand d studs inland
	d = math.clamp(d, 0, 50)
	for k = 2, 6 do
		if d <= AT[k] then
			local a, b = if k == 2 then 0 else s[3 + k], s[4 + k]
			return a + (b - a) * (d - AT[k - 1]) / (AT[k] - AT[k - 1])
		end
	end
	return s[10]
end
-- pieces between two nodes of the shoreline
local P = {}
for i = 1, #S - 1 do
	local a, b = S[i], S[i + 1]
	local gap = math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2)
	if gap < 34 then
		local x, z = (a[1] + b[1]) / 2, (a[2] + b[2]) / 2
		local nx, nz = a[3] + b[3], a[4] + b[4]
		local l = math.sqrt(nx * nx + nz * nz)
		local n = V3(nx / l, 0, nz / l)
		local function wide(d) -- distance of the two nodes d studs out at sea
			return math.sqrt((a[1] + a[3] * d - b[1] - b[3] * d) ^ 2 + (a[2] + a[4] * d - b[2] - b[4] * d) ^ 2)
		end
		table.insert(P, { a = a, b = b, mid = V3(x, 0, z), n = n, gap = gap, wide = math.min(math.max(wide(70), gap), 34) + 0.5, rocky = a[5] == 1 or b[5] == 1, half = if i % 2 == 0 then "A" else "B", i = i,
			shift = 0.07 * math.sin(x / 410) + 0.035 * math.sin(x / 150 + 2), run = 15 + 5 * math.sin(x / 88) + 3 * math.sin(x / 37 + 1), low = 0.5 + 0.5 * math.sin(x / 260 + 0.7) })
	end
end

local moveParts, moveTo = {}, {}
local function move(p, cf)
	moveParts[#moveParts + 1], moveTo[#moveTo + 1] = p, cf
end
local function seen(p, v) -- transparency, only when it can be noticed
	v = math.clamp(math.round(v * 40) / 40, 0, 1)
	if p.Transparency ~= v then
		p.Transparency = v
	end
end
local function piece(mesh, picture, color, clear, parent)
	local p = kit[mesh]:FindFirstChildWhichIsA("BasePart"):Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Color, p.Material, p.DoubleSided, p.CFrame = clear, color, Enum.Material.SmoothPlastic, true, AWAY
	local d = nil
	if picture then
		d = Instance.new("Decal")
		d.Texture, d.Transparency, d.Parent = kit:GetAttribute(picture), 1, p
	end
	p.Parent = parent or home
	return p, d
end
local WATER = rgb(40, 104, 112)
local store = { A = {}, B = {} }
for half, list in store do
	for _ = 1, MOST // 2 do
		local q = { ridges = {} }
		for _ = 1, 2 do
			local p, d = piece("Wave_Ridge_" .. half, "Foam_Crest", WATER, 1)
			p.Reflectance = 0.25
			table.insert(q.ridges, { p, d })
		end
		q.swash, q.foam = piece("Wave_Sheet_" .. half, "Foam_Swash", WATER, 1)
		q.old, q.lace = piece("Wave_Sheet_" .. half, "Foam_Old", WATER, 1)
		q.wet = piece("Wave_Sheet_" .. half, nil, rgb(104, 84, 62), 1)
		q.wet.Reflectance = if touch then 0.06 else 0.12
		if not touch or _ % 2 == 0 then
			q.net, q.light = piece("Wave_Sheet_" .. half, "Coast_Caustic", WATER, 1)
		end
		local g = Instance.new("Part")
		g.Name, g.Anchored, g.CanCollide, g.CanQuery, g.CanTouch, g.CastShadow = "Glow", true, false, false, false, false
		g.Material, g.Color, g.Transparency, g.Size, g.CFrame, g.Parent = Enum.Material.Neon, rgb(64, 176, 255), 1, V3(20, 0.16, 0.5), AWAY, home
		q.glow = g
		table.insert(list, q)
	end
end
local function level(p, size) -- a size only when it changed
	if (p.Size - size).Magnitude > 0.3 then
		p.Size = size
	end
end
local active, count = {}, 0
local function give(k)
	local q = active[k]
	active[k] = nil
	count -= 1
	for _, r in q.ridges do
		move(r[1], AWAY)
	end
	for _, p in { q.swash, q.old, q.wet, q.net or q.wet, q.glow } do
		move(p, AWAY)
	end
	table.insert(store[k.half], q)
end
local function choose(at)
	local near = {}
	for _, k in P do
		local d = (k.mid - at) * V3(1, 0, 1)
		if not k.rocky and d.Magnitude < REACH then
			table.insert(near, { d.Magnitude, k })
		end
	end
	table.sort(near, function(a, b)
		return a[1] < b[1]
	end)
	local want = {}
	for i = 1, math.min(#near, MOST - 2) do
		want[near[i][2]] = near[i][1]
	end
	for k in active do
		if not want[k] then
			give(k)
		end
	end
	for k, d in want do
		if active[k] then
			active[k].d = d
		else
			local q = table.remove(store[k.half])
			if q then
				active[k], q.d = q, d
				count += 1
				local face = CFrame.lookAt(V3(), -k.n) -- front = towards the beach
				local flip = if script:GetAttribute("Flip") then CFrame.Angles(0, math.pi, 0) else CFrame.identity
				q.face, q.flip = face, flip
				for _, r in q.ridges do
					level(r[1], V3(k.wide, 2.6, 13))
				end
				level(q.glow, V3(k.wide, 0.16, 0.5))
				level(q.swash, V3(k.gap + 0.6, 0.05, LEN))
				level(q.old, V3(k.wide, 0.05, 38))
				level(q.wet, V3(k.gap + 0.6, 0.05, 30))
				-- wet sand: where the highest waves reach, on the slope
				local y0, y1 = (sand(k.a, 0) + sand(k.b, 0)) / 2, (sand(k.a, 24) + sand(k.b, 24)) / 2
				local p0, p1 = k.mid + k.n * 4 + up * (y0 - 0.1), k.mid - k.n * 24 + up * (y1 + 0.07)
				move(q.wet, CFrame.lookAt((p0 + p1) / 2, p1))
				q.shine = 0
				if q.net then
					level(q.net, V3(k.wide, 0.05, 44))
				end
			end
		end
	end
end

local night, clock = 0, 0
local function wave(k, q, dt)
	local period, high = script:GetAttribute("Period"), script:GetAttribute("Height")
	local t = clock / period + k.shift
	local n = math.floor(t)
	local w = t - n -- 0: a wave breaks here now, its water runs up the sand and back until 1
	-- two swells on their way in: the next one (arrives at w = 1) and the one after it
	for r = 1, 2 do
		local p, d = q.ridges[r][1], q.ridges[r][2]
		local to = r - w -- periods until it breaks
		local size = 0.55 + 0.45 * math.noise((n + r) * 3.7, k.mid.X / 300) * 2 * 0.5 + 0.25 * k.low
		local s = 7 + 62 * to ^ 0.85 -- distance from the line of the water
		local rise = math.clamp(1.9 - to, 0, 1) -- grows in shallow water
		local broken = math.clamp((0.36 - to) / 0.36, 0, 1) -- falls over close to the beach
		local h = high * size * (0.45 + 0.55 * rise) * (1 - 0.62 * broken ^ 2)
		move(p, q.face * q.flip + k.mid + k.n * s + up * (h - 1.3 + 0.05))
		local there = math.clamp((1.95 - to) * 5, 0, 1)
		seen(p, 1 - there * (0.34 - 0.2 * broken))
		seen(d, 1 - there * (math.clamp((0.62 - to) * 3.2, 0, 1) * (0.55 + 0.45 * size) * (1 - 0.35 * broken)))
		if r == 1 then
			local glow = if script:GetAttribute("Glow") then night * math.clamp((0.5 - to) * 3, 0, 1) else 0
			move(q.glow, q.face + k.mid + k.n * (s - 1.5) + up * (h + 0.05))
			seen(q.glow, 1 - 0.62 * glow)
		end
	end
	-- the sheet of foam: up quickly, back slowly, thinner and thinner
	local far = k.run * (0.75 + 0.5 * math.noise(n * 5.3, k.mid.X / 210, 3))
	local out = if w < 0.34 then -6 + (far + 6) * math.sin(w / 0.34 * math.pi / 2) else far - (far + 8) * ((w - 0.34) / 0.66) ^ 1.7
	local y1 = (sand(k.a, out) + sand(k.b, out)) / 2
	local back = out - LEN * 0.94
	local y0 = if back < 0 then 0.06 else (sand(k.a, back) + sand(k.b, back)) / 2
	local mid = (sand(k.a, (out + back) / 2) + sand(k.b, (out + back) / 2)) / 2
	local lift = math.max(mid - (y0 + y1) / 2, 0) + 0.14
	local p0, p1 = k.mid - k.n * back + up * (y0 + lift), k.mid - k.n * out + up * (math.max(y1, 0) + lift)
	move(q.swash, CFrame.lookAt((p0 + p1) / 2, p1) * q.flip)
	local fade = if w < 0.05 then w / 0.05 elseif w < 0.4 then 1 else 1 - (w - 0.4) / 0.6
	seen(q.swash, 1 - 0.20 * fade)
	seen(q.foam, 1 - 0.95 * fade)
	-- old foam drifts on the shallow water
	move(q.old, q.face + k.mid + k.n * (26 + 7 * math.sin((w - 0.2) * 2 * math.pi)) + up * 0.1)
	seen(q.lace, 0.5 + 0.28 * math.cos((w - 0.25) * 2 * math.pi))
	-- the sand shines while the water runs off and dries until the next wave
	q.shine = if w < 0.34 then 1 else 1 - (w - 0.34) * 0.75
	seen(q.wet, 1 - 0.2 * q.shine)
	if q.net then
		local on = q.d < 190 and night < 0.5
		move(q.net, if on then q.face + k.mid + k.n * (34 + 3 * math.sin(clock * 0.31 + k.i)) + up * (0.07 + 0.02 * math.sin(clock + k.i)) else AWAY)
		seen(q.light, if on then 0.8 + 0.07 * math.sin(clock * 1.3 + k.i * 0.9) else 1)
	end
end

-- Tyre tracks and footprints: laid behind every car and person near the camera, gone after a while or with the next wave
local fine = kit:GetAttribute("Fine") -- the new print has its pushed-up edges in the picture
local MARKS = if touch then 110 else 260
local marks, nextMark = {}, 1
for i = 1, MARKS do
	local p, d = piece(if fine then "Rut_Sheet" else "Wave_Sheet_A", "Sand_Track", WATER, 1)
	local foot = Instance.new("Decal")
	foot.Texture, foot.Transparency, foot.Parent = kit:GetAttribute("Sand_Foot"), 1, p
	marks[i] = { p, d, foot, 0, nil, 0 }
end
local ground = RaycastParams.new()
ground.FilterType, ground.IgnoreWater, ground.FilterDescendantsInstances = Enum.RaycastFilterType.Include, true, { workspace.Terrain }
local function inland(at) -- how far from the water, and which piece of shore
	local best, k = math.huge, nil
	for _, q in P do
		local d = (q.mid.X - at.X) ^ 2 + (q.mid.Z - at.Z) ^ 2
		if d < best then
			best, k = d, q
		end
	end
	return k and -((at - k.mid):Dot(k.n)), k
end
local SAND = { [Enum.Material.Sand] = true, [Enum.Material.Glacier] = true, [Enum.Material.CrackedLava] = true, [Enum.Material.Ice] = true } -- the last three are the beach's own sand (SandBeach)
local function mark(at, look, wide, long, foot)
	local hit = workspace:Raycast(at + up * 3, up * -9, ground)
	if not hit or hit.Instance == workspace.Terrain and not SAND[hit.Material] or hit.Normal.Y < 0.8 then
		return
	end
	local m = marks[nextMark]
	nextMark = nextMark % MARKS + 1
	local right = look:Cross(hit.Normal)
	if right.Magnitude < 0.1 then
		return
	end
	right = right.Unit
	level(m[1], V3(wide, 0.05, long))
	move(m[1], CFrame.fromMatrix(hit.Position + hit.Normal * (if fine then 0.22 else 0.05), right, hit.Normal, right:Cross(hit.Normal)))
	local d, k = inland(hit.Position)
	m[8] = nil
	m[4], m[5], m[6], m[7] = clock, if d and d < 34 then k else nil, d or 99, foot
	seen(m[2], if foot then 1 else 0.15)
	seen(m[3], if foot then 0.3 else 1)
end
local movers = {} -- [model] = { last position, side, half the width }
local function follow(m, foot, eye)
	local at = m:GetPivot().Position
	if at.X < X0 or at.X > X1 or at.Z < Z0 - 20 or at.Z > Z1 or (at - eye).Magnitude > (if touch then 180 else 320) then
		movers[m] = nil
		return
	end
	local q = movers[m]
	if not q then
		local _, size = m:GetBoundingBox()
		movers[m] = { at, 1, if foot then 0.55 else math.clamp(math.min(size.X, size.Z) / 2 - 1.3, 1.5, 4), clock }
		return
	end
	q[4] = clock
	local step, way = if foot then 2.7 else 4.6, (at - q[1]) * V3(1, 0, 1)
	local long = way.Magnitude
	if long < step then
		return
	elseif long > 60 then
		q[1] = at
		return
	end
	local dir = way.Unit
	local side = V3(-dir.Z, 0, dir.X)
	for i = 1, math.min(long // step, 8) do
		local p = q[1] + (at - q[1]) * (i * step / long)
		if foot then
			mark(p + side * q[2] * q[3], dir, 0.9, 1.7, true)
			q[2] = -q[2]
		else
			mark(p + side * q[3], dir, if fine then 2.6 else 1.7, step + 0.5)
			mark(p - side * q[3], dir, if fine then 2.6 else 1.7, step + 0.5)
		end
	end
	q[1] = q[1] + (at - q[1]) * (math.min(long // step, 8) * step / long)
end

-- Spray at the rocks, mist over the sea, sand in the wind
local function emitter(name, size, rate, set)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency, p.Size, p.CFrame, p.Parent = name, true, false, false, false, 1, size, AWAY, home
	local e = Instance.new("ParticleEmitter")
	e.Rate, e.Enabled, e.LightInfluence = rate, false, 1
	for k, v in set do
		e[k] = v
	end
	e.Parent = p
	return p, e
end
local K = NumberSequenceKeypoint.new
local function soft(v)
	return NumberSequence.new({ K(0, 1), K(0.25, v), K(0.7, v + (1 - v) * 0.5), K(1, 1) })
end
local sprays = {}
for i = 1, if touch then 2 else 5 do
	local p, e = emitter("Spray", V3(13, 1, 5), 0, { Texture = "rbxasset://textures/particles/smoke_main.dds", Lifetime = NumberRange.new(0.8, 1.7), Speed = NumberRange.new(9, 21), SpreadAngle = Vector2.new(26, 26), Acceleration = V3(0, -19, 0),
		Size = NumberSequence.new(1.1, 5.5), Transparency = soft(0.55), Color = ColorSequence.new(rgb(240, 250, 250)), RotSpeed = NumberRange.new(-40, 40) })
	sprays[i] = { p, e, nil, 0 }
end
local mistPart, mist = emitter("SeaMist", V3(260, 8, 120), if touch then 2 else 5, { Texture = "rbxasset://textures/particles/smoke_main.dds", Lifetime = NumberRange.new(9, 14), Speed = NumberRange.new(0.5, 2), SpreadAngle = Vector2.new(180, 20),
	Size = NumberSequence.new(20, 46), Transparency = soft(0.94), Color = ColorSequence.new(rgb(226, 238, 240)), RotSpeed = NumberRange.new(-5, 5) })
local blowPart, blow = emitter("SandBlow", V3(120, 1, 70), if touch then 5 else 14, { Texture = "rbxasset://textures/particles/smoke_main.dds", Lifetime = NumberRange.new(1.5, 3), Speed = NumberRange.new(3, 9), EmissionDirection = Enum.NormalId.Right, SpreadAngle = Vector2.new(4, 12),
	Size = NumberSequence.new(2, 9), Transparency = soft(0.93), Color = ColorSequence.new(rgb(226, 200, 152)) })
mist.Shape, blow.Shape = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShape.Box
mist.ShapeStyle, blow.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, Enum.ParticleEmitterShapeStyle.Volume

-- Gulls: wide circles over the surf, now and then a few beats of the wings, then gliding
local gulls = {}
for i = 1, if touch then 3 else 7 do
	local m = kit.Gull:Clone()
	local pivot, q = m:GetPivot(), { parts = {}, r = 45 + 22 * i, high = 26 + 8 * (i % 4), pace = (if i % 2 == 0 then 1 else -1) * (0.20 + 0.03 * (i % 3)), at = i * 1.9 }
	for _, p in m:GetChildren() do
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.CFrame = true, false, false, false, false, AWAY
		table.insert(q.parts, { p, if p.Name == "WingL" then 1 elseif p.Name == "WingR" then -1 else 0, pivot:ToObjectSpace(p.CFrame) })
	end
	m:PivotTo(pivot)
	for _, t in q.parts do
		t[3] = pivot:ToObjectSpace(t[1].CFrame)
		t[1].CFrame = AWAY
	end
	m.Parent, gulls[i] = home, q
end

local frame, wait_, was, flock = 0, 0, false, nil
local function off()
	for k in active do
		give(k)
	end
	for _, m in marks do
		move(m[1], AWAY)
		m[4] = 0
	end
	for _, q in gulls do
		for _, t in q.parts do
			move(t[1], AWAY)
		end
	end
	mist.Enabled, blow.Enabled = false, false
	table.clear(movers)
end
Run.PreRender:Connect(function(dt)
	local eye = workspace.CurrentCamera.CFrame.Position
	local here = script:GetAttribute("On") and eye.X > X0 - 500 and eye.X < X1 + 500 and eye.Z > Z0 - 500 and eye.Z < Z1 + 900 and eye.Y < 420
	if here then
		clock += dt
		frame += 1
		wait_ -= dt
		if wait_ <= 0 then
			wait_ = 0.25
			choose(eye)
			local hours = game:GetService("Lighting").ClockTime
			night = math.clamp(math.max(hours - 18.3, 6.2 - hours) / 0.6, 0, 1)
			ground.FilterDescendantsInstances = { workspace.Terrain, workspace.City:FindFirstChild("Beach") and workspace.City.Beach:FindFirstChild("SandWay") or workspace.Terrain }
			local _, k = inland(eye)
			if k then
				flock = k.mid + k.n * 70
				mistPart.CFrame = CFrame.lookAt(k.mid + k.n * 110 + up * 5, k.mid + up * 5)
				blowPart.CFrame = CFrame.new(k.mid - k.n * 75 + up * ((k.a[10] + k.b[10]) / 2 + 1.5))
				mist.Enabled, blow.Enabled = true, not touch or k.i % 2 == 0
			end
			for m, q in movers do
				if clock - q[4] > 1 or not m.Parent then
					movers[m] = nil
				end
			end
			table.sort(plan.spray, function(a, b)
				return (a[1] - eye.X) ^ 2 + (a[2] - eye.Z) ^ 2 < (b[1] - eye.X) ^ 2 + (b[2] - eye.Z) ^ 2
			end)
		end
		if frame % EVERY == 0 then
			for k, q in active do
				if q.d < 220 or (k.i + frame // EVERY) % 2 == 0 then -- far ones every second time
					wave(k, q, dt)
				end
			end
		end
		for i, q in sprays do
			local at = plan.spray[i]
			if at and clock > q[4] and (at[1] - eye.X) ^ 2 + (at[2] - eye.Z) ^ 2 < 420 ^ 2 then
				q[4] = clock + script:GetAttribute("Period") * (0.8 + 0.5 * math.random())
				q[1].CFrame = CFrame.new(at[1] + 9 * (math.random() - 0.5), 0.6, at[2] + 9)
				q[2]:Emit(if touch then 7 else 18)
			end
		end
		local cars = workspace:FindFirstChild("Cars")
		for _, m in if cars then cars:GetChildren() else {} do
			if m:IsA("Model") then
				follow(m, false, eye)
			end
		end
		if frame % 4 == 0 then
			for _, player in Players:GetPlayers() do
				local c = player.Character
				local h = c and c:FindFirstChildOfClass("Humanoid")
				if h and h.FloorMaterial ~= Enum.Material.Air and not h.Sit then
					follow(c, true, eye)
				end
			end
		end
		-- a tenth of the marks per frame: old ones fade, a wave takes those it reaches
		for i = frame % 10 + 1, MARKS, 10 do
			local m = marks[i]
			if m[4] > 0 then
				local age, k = clock - m[4], m[5]
				local gone = math.clamp((age - 24) / 8, 0, 1)
				if k and age > 0.6 then
					local w = (clock / script:GetAttribute("Period") + k.shift) % 1
					if w > 0.2 and w < 0.42 and m[6] < k.run + 1 then
						gone = math.max(gone, 0.55 + (m[8] or 0))
						m[8] = (m[8] or 0) + 0.25
					end
				end
				if gone >= 1 then
					move(m[1], AWAY)
					m[4], m[8] = 0, nil
				elseif gone > 0 then
					seen(if m[7] then m[3] else m[2], 0.2 + 0.8 * gone)
				end
			end
		end
		for _, q in if flock then gulls else {} do
			q.at += dt * q.pace
			q.centre = if q.centre then q.centre:Lerp(flock, math.min(dt * 0.25, 1)) else flock
			if (q.centre - flock).Magnitude > 500 then
				q.centre = flock
			end
			local c, s = math.cos(q.at), math.sin(q.at)
			local pos = q.centre + V3(c * q.r, q.high + 5 * math.sin(q.at * 2.3 + q.r), s * q.r * 0.7)
			local way = V3(-s * q.r, 0, c * q.r * 0.7) * math.sign(q.pace)
			local cf = CFrame.lookAt(pos, pos + way) * CFrame.Angles(0, 0, 0.3 * math.sign(q.pace))
			local beat = math.clamp(math.sin(clock * 0.5 + q.r) * 3 - 1.2, 0, 1)
			local flap = 0.10 + beat * 0.55 * math.sin(clock * 9 + q.r)
			for _, t in q.parts do
				move(t[1], if t[2] == 0 then cf * t[3] else cf * CFrame.Angles(0, 0, flap * t[2]) * t[3])
			end
		end
		was = true
	elseif was then
		was = false
		off()
	end
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveTo, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(moveParts)
		table.clear(moveTo)
	end
	home:SetAttribute("Shore", count)
end)
