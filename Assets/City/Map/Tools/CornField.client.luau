--!nocheck
-- The corn of the farmland, on this screen only: about a million stalks as a plan, of which a few thousand pieces exist at a time. Cars press it flat; after REGROW seconds it
-- stands again. Every player's computer does this for every car it sees, so all see the same tracks and nothing has to be sent.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Needs ReplicatedStorage.FarmCorn (ImportFarmKit) and FarmData (BuildFarmland).
-- Plan: blocks of 8 x 8 cells, a cell is 5.4 x 5.4 with 8 stalks. Near: real leaves; further: cards; far: a whole block as one piece (rows and a roof of leaves).
-- Attributes of the script, also while playing: On, Wind (true or false), Near, Mid, Far (studs), Regrow (seconds).
local RS, Run, Http = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("HttpService")
local touch = game:GetService("UserInputService").TouchEnabled
local V3, CF = Vector3.new, CFrame.new
local low = touch
pcall(function()
	local q = UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	low = low or q > 0 and q <= 4
end)
for name, value in { On = true, Wind = true, Near = if low then 30 else 46, Mid = if low then 92 else 150, Far = if low then 1300 else 2400, Regrow = 5 } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local NEAR, MID, FAR, REGROW, WIND
local function settings()
	local detail = script.Parent and script.Parent:GetAttribute("Detail") or 1 -- DetailCare: less on a screen that can't keep up
	NEAR, MID, FAR, REGROW, WIND = script:GetAttribute("Near") * detail, script:GetAttribute("Mid") * detail, script:GetAttribute("Far"), script:GetAttribute("Regrow"), script:GetAttribute("Wind")
end
settings()
script.AttributeChanged:Connect(settings)
if script.Parent then
	script.Parent:GetAttributeChangedSignal("Detail"):Connect(settings)
end
local GROW = 0.9 -- seconds of growing
local ROWS = if low then 420 else 800 -- rows of cards up to here
local HOT_AT, HOT_MOST = 700, if low then 8 else 16 -- blocks far away in which a car drives are shown stalk by stalk as well
local PER_FRAME = if low then 1 else 2 -- blocks changed in one frame
local corn, data = RS:WaitForChild("FarmCorn"), RS:WaitForChild("FarmData")
local G = Http:JSONDecode(data:WaitForChild("Ground").Value)
local P = Http:JSONDecode(data:WaitForChild("Blocks").Value)
local CELL, X0, Z0 = P.cell, P.x0, P.z0
local BLOCK = CELL * 8
local X1, Z1 = X0 + P.nx * BLOCK, Z0 + P.nz * BLOCK
local CODE = {}
for i = 0, 63 do
	CODE[("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"):byte(i + 1)] = i
end
local rows, columns = #G.rows, #G.rows[1] // 2
local heights = table.create(rows * columns, 0)
for j, row in G.rows do
	for i = 1, columns do
		heights[(j - 1) * columns + i] = G.low + 0.02 * (CODE[row:byte(2 * i - 1)] * 64 + CODE[row:byte(2 * i)])
	end
end
local function ground(x, z)
	local u, v = math.clamp((x - G.x0) / G.step, 0, columns - 1.001), math.clamp((z - G.z0) / G.step, 0, rows - 1.001)
	local i, j = math.floor(u), math.floor(v)
	local p, q, k = u - i, v - j, j * columns + i + 1
	return (heights[k] * (1 - p) + heights[k + 1] * p) * (1 - q) + (heights[k + columns] * (1 - p) + heights[k + columns + 1] * p) * q
end

-- The plan. block.cells[1..64]: false = no corn here
local blocks, list = {}, {}
for j, line in P.blocks do
	local i = 0
	for token in line:gmatch("[^,]+") do
		if token ~= "0" then
			local b = { x = X0 + (i + 0.5) * BLOCK, z = Z0 + (j - 0.5) * BLOCK, i = i, j = j - 1, way = P.way[j]:sub(i + 1, i + 1) == "1", cells = {}, n = 0, hot = 0 }
			for a = 0, 7 do
				for k = 0, 7 do
					local yes = token == "1" or token ~= "1" and bit32.extract(tonumber(token:sub(a * 2 + k // 4 + 1, a * 2 + k // 4 + 1), 16), k % 4) == 1
					b.cells[a * 8 + k + 1] = yes and {} or false
					b.n += yes and 1 or 0
				end
			end
			blocks[(j - 1) * P.nx + i] = b
			table.insert(list, b)
		end
		i += 1
	end
end
local home = Instance.new("Folder")
home.Name, home.Parent = "CornField", workspace
-- Pieces are used again and again: a piece that is not needed waits high above the map
local AWAY = CF(0, 20000, 0)
local pools, sizes, centers, made = {}, {}, {}, 0
local moveParts, moveTo, moveAt = {}, {}, {}
local function move(p, cf) -- one place for every piece and frame: the last one counts
	local i = moveAt[p]
	if not i then
		i = #moveParts + 1
		moveAt[p], moveParts[i] = i, p
	end
	moveTo[i] = cf
end
local function take(name)
	local pool = pools[name]
	if not pool then
		pool = {}
		pools[name] = pool
		local src = corn:WaitForChild(name)
		sizes[name], centers[name] = src.Size, src:GetAttribute("Center")
	end
	local p = table.remove(pool)
	if not p then
		p = corn[name]:Clone()
		p.CFrame = AWAY
		p.Parent = home
		made += 1
	end
	return p
end
local function give(p, name)
	table.insert(pools[name], p)
	move(p, AWAY)
end
local PI = math.pi
local function rest(c, h) -- where the piece of cell c stands: h = its share of the full height above the ground (1 = grown)
	local m = centers[c.name]
	return CF(c.x, c.y - (1 - h) * 9 * c.s, c.z) * CFrame.Angles(0, c.turn, 0) * CF(m.X, m.Y * c.s, m.Z)
end
local function dress(c, near) -- the standing piece of a cell: real leaves or cards
	local name = (if near then "Corn_Near_V" .. c.v % 3 + 1 else "Corn_Mid_V" .. c.v % 2 + 1) .. "_" .. c.tone
	if c.name == name and c.part then
		return
	end
	if c.part then
		give(c.part, c.name)
	end
	c.part, c.name, c.near = take(name), name, near
	local s = sizes[name]
	c.part.Size = V3(s.X, s.Y * c.s, s.Z)
	c.base = rest(c, 1)
	move(c.part, c.base)
end
local function strip(c)
	if c.part then
		give(c.part, c.name)
		c.part = nil
	end
	if c.flat then
		give(c.flat, c.flatName)
		c.flat = nil
	end
end
local function plan(b, a, k, c) -- fixed for every cell, the same on all screens
	c.x, c.z = b.x + (k - 3.5) * CELL, b.z + (a - 3.5) * CELL
	c.y = ground(c.x, c.z)
	local i, j = b.i * 8 + k, b.j * 8 + a
	local n = (i * 7919 + j * 104729 + i * j * 31) % 1009
	c.v = n
	c.tone = 1 + math.clamp(math.floor(1.5 + 1.6 * math.noise(i / 23, j / 23, 3) + (n % 10) / 10), 0, 2)
	c.s = 0.94 + 0.16 * math.noise(i / 17, j / 17, 7) + (n % 13) / 100
	c.turn = (if b.way then PI / 2 else 0) + (if n % 2 == 0 then PI else 0)
	c.phase = c.x * 0.021 + c.z * 0.013
end
local live = {} -- blocks shown cell by cell
local function open(b, at)
	b.mode = "cells"
	live[b] = true
	for a = 0, 7 do
		for k = 0, 7 do
			local c = b.cells[a * 8 + k + 1]
			if c then
				if not c.x then
					plan(b, a, k, c)
				end
				if not c.down then
					dress(c, (c.x - at.X) ^ 2 + (c.z - at.Z) ^ 2 < NEAR * NEAR)
				end
			end
		end
	end
end
local farParts = {}
local function closeCells(b)
	live[b] = nil
	for _, c in b.cells do
		if c then
			strip(c)
		end
	end
end
local function showFar(b, mode) -- the whole block as one piece; blocks with holes by quarters
	local q = {}
	if b.n >= 40 then
		table.insert(q, { b.x, b.z, 1 })
	else
		for a = 0, 1 do
			for k = 0, 1 do
				local n = 0
				for u = 0, 3 do
					for v = 0, 3 do
						n += b.cells[(a * 4 + u) * 8 + k * 4 + v + 1] and 1 or 0
					end
				end
				if n >= 8 then
					table.insert(q, { b.x + (k - 0.5) * BLOCK / 2, b.z + (a - 0.5) * BLOCK / 2, 0.5 })
				end
			end
		end
	end
	b.far = {}
	local n = (b.i * 31 + b.j * 17) % 97
	local tone = 1 + math.clamp(math.floor(1.5 + 1.6 * math.noise(b.i / 3, b.j / 3, 3)), 0, 2)
	for _, t in q do
		local h = t[3] * BLOCK / 2
		local sx, sz = (ground(t[1] + h, t[2]) - ground(t[1] - h, t[2])) / (2 * h), (ground(t[1], t[2] + h) - ground(t[1], t[2] - h)) / (2 * h)
		local y = (ground(t[1] + h, t[2]) + ground(t[1] - h, t[2]) + ground(t[1], t[2] + h) + ground(t[1], t[2] - h)) / 4
		local normal = V3(-sx, 1, -sz).Unit
		local right = (V3(1, sx, 0)).Unit
		local cf = CFrame.fromMatrix(V3(t[1], y, t[2]), right, normal) * CFrame.Angles(0, PI / 2 * (n % 4), 0)
		for _, kind in if mode == "far" then { "Corn_Top_", "Corn_Far_" } else { "Corn_Top_" } do
			local name = kind .. tone
			local p = take(name)
			local s, m = sizes[name], centers[name]
			p.Size = V3(s.X * t[3], s.Y, s.Z * t[3])
			move(p, cf * CF(m.X * t[3], m.Y, m.Z * t[3]))
			table.insert(b.far, { p, name })
		end
	end
	b.mode = mode
end
local function hideFar(b)
	for _, q in b.far or {} do
		give(q[1], q[2])
	end
	b.far = nil
end

-- Cars. Every car in workspace.Cars that touches the field presses its cells flat
local function cellAt(x, z)
	local i, j = math.floor((x - X0) / CELL), math.floor((z - Z0) / CELL)
	if i < 0 or j < 0 or i >= P.nx * 8 or j >= P.nz * 8 then
		return nil
	end
	local b = blocks[j // 8 * P.nx + i // 8]
	return b and b.cells[j % 8 * 8 + i % 8 + 1] or nil, b, i % 8, j % 8
end
local down = {} -- cells lying or growing
local cars = {} -- [model] = { size, last position, emitters }
local function press(c, b, a, k, till, heading)
	if not c.x then
		plan(b, a, k, c)
	end
	if c.down and not c.growing then
		c.down = till
		return false
	end
	if not c.down then
		b.hot += 1
	end
	c.down, c.growing, c.heading = till, nil, heading
	down[c] = b
	if live[b] then
		if c.part then
			give(c.part, c.name)
			c.part = nil
		end
		if not c.flat then
			c.flatName = "Corn_Flat_V" .. c.v % 2 + 1 .. "_" .. c.tone
			c.flat = take(c.flatName)
			local m = centers[c.flatName]
			local at = V3(c.x, c.y + 0.05, c.z)
			move(c.flat, CFrame.lookAt(at, at - heading) * CFrame.Angles(0, (c.v % 7 - 3) * 0.09, 0) * CF(0, m.Y, m.Z * 0.35))
		end
	end
	return true
end
local function emitter(kind)
	local e = Instance.new("ParticleEmitter")
	e.Enabled, e.Rate, e.EmissionDirection, e.LightInfluence = false, 0, Enum.NormalId.Top, 1
	if kind == "leaves" then
		e.Texture = data:GetAttribute("LeafPicture") or ""
		e.Color = ColorSequence.new(Color3.fromRGB(176, 160, 92), Color3.fromRGB(150, 128, 72))
		e.Size, e.Lifetime, e.Speed = NumberSequence.new(0.75, 0.5), NumberRange.new(0.8, 1.5), NumberRange.new(9, 20)
		e.SpreadAngle, e.Acceleration, e.Drag = Vector2.new(55, 55), V3(0, -30, 0), 1.4
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-320, 320)
	else
		e.Texture = "rbxasset://textures/particles/smoke_main.dds"
		e.Color = ColorSequence.new(Color3.fromRGB(186, 150, 106))
		e.Size, e.Lifetime, e.Speed = NumberSequence.new(3, 11), NumberRange.new(1.2, 2.4), NumberRange.new(2, 6)
		e.SpreadAngle, e.Acceleration, e.Drag, e.WindAffectsDrag = Vector2.new(70, 70), V3(0, 1.5, 0), 1, true
		e.Transparency, e.RotSpeed = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.72), NumberSequenceKeypoint.new(1, 1) }), NumberRange.new(-30, 30)
	end
	return e
end
local function carOf(m)
	local car = cars[m]
	if not car then
		local cf, size = m:GetBoundingBox()
		local pivot = m:GetPivot()
		car = { half = V3(size.X / 2, size.Y / 2, size.Z / 2), off = pivot:ToObjectSpace(cf), last = cf.Position }
		if car.half.X > car.half.Z then -- length along Z
			car.off *= CFrame.Angles(0, PI / 2, 0)
			car.half = V3(car.half.Z, car.half.Y, car.half.X)
		end
		cars[m] = car
	end
	return car
end
local anchor = Instance.new("Part")
anchor.Name, anchor.Anchored, anchor.CanCollide, anchor.CanQuery, anchor.CanTouch, anchor.Transparency, anchor.Size = "CornDust", true, false, false, false, 1, V3(1, 1, 1)
anchor.CFrame, anchor.Parent = CF(), home
local bursts = {}
for i = 1, if low then 2 else 5 do
	local a = Instance.new("Attachment")
	a.Parent = anchor
	local l, d = emitter("leaves"), emitter("dust")
	l.Parent, d.Parent = a, a
	bursts[i] = { a, l, d }
end
local nextBurst = 1
local near = {} -- cars close to the camera, for the plants that lean away: { position, half width }
local function drive(now, camera)
	table.clear(near)
	local folder = workspace:FindFirstChild("Cars")
	if not folder then
		return
	end
	for _, m in folder:GetChildren() do
		if m:IsA("Model") then
			local at = m:GetPivot().Position
			if at.X > X0 - 20 and at.X < X1 + 20 and at.Z > Z0 - 20 and at.Z < Z1 + 20 and (at - camera).Magnitude < HOT_AT + 200 then
				local car = carOf(m)
				local cf = m:GetPivot() * car.off
				local p = cf.Position
				if p.Y - car.half.Y - ground(p.X, p.Z) < 4 and cf.UpVector.Y > 0.3 then -- a jumping car touches nothing
					local look = (cf.LookVector * V3(1, 0, 1)).Unit
					local side = V3(-look.Z, 0, look.X)
					local way = (p - car.last) * V3(1, 0, 1)
					local moved = way.Magnitude
					local heading = if moved > 0.15 then way.Unit else (car.heading or look)
					car.heading = heading
					local steps = if moved < 150 then math.ceil(moved / 4) else 1 -- a slow frame leaves no gaps in the track
					local w, l, new = car.half.X + 1.3, car.half.Z + 0.8, 0
					for s = 1, math.max(steps, 1) do
						local q = p - way * (1 - s / math.max(steps, 1)) * (if moved < 150 then 1 else 0)
						for u = -l, l, math.max(l / 3, 1) do
							for v = -w, w, w / 2 do
								local c, b, k, a = cellAt(q.X + look.X * u + side.X * v, q.Z + look.Z * u + side.Z * v)
								if c and c.down ~= now + REGROW then
									new += press(c, b, a, k, now + REGROW, heading) and 1 or 0
								end
							end
						end
					end
					local d = (p - camera).Magnitude
					if d < 90 then
						table.insert(near, { p, car.half.X + 1 })
					end
					if new > 0 and d < 260 and moved > 0.1 then
						local e = bursts[nextBurst]
						nextBurst = nextBurst % #bursts + 1
						e[1].WorldPosition = V3(p.X, p.Y - car.half.Y + 1.5, p.Z) + heading * (car.half.Z * 0.6)
						e[2]:Emit(math.min(new * 2, if low then 5 else 12))
						e[3]:Emit(math.min(new, if low then 1 else 3))
					end
				end
				car.last = p
			end
		end
	end
end
local function regrow(now)
	for c, b in down do
		if c.growing then
			local t = (now - c.growing) / GROW
			if t >= 1 then
				c.down, c.growing = nil, nil
				down[c] = nil
				b.hot -= 1
				if live[b] then
					dress(c, c.near and c.part ~= nil)
					move(c.part, c.base)
				end
			elseif c.part then
				local e = 1 - (1 - t) ^ 3
				move(c.part, rest(c, e + 0.05 * math.sin(t * PI)))
			end
		elseif now >= c.down then
			c.growing = now
			if live[b] then
				if c.flat then
					give(c.flat, c.flatName)
					c.flat = nil
				end
				local at = workspace.CurrentCamera.CFrame.Position
				dress(c, (c.x - at.X) ^ 2 + (c.z - at.Z) ^ 2 < NEAR * NEAR)
				move(c.part, rest(c, 0))
			end
		end
	end
end

-- Which block is shown how. Far blocks stand all the time; the camera opens the ones around it
local queue, asleep = {}, true
local function wanted(b, at)
	local d = math.sqrt((b.x - at.X) ^ 2 + (b.z - at.Z) ^ 2)
	b.d = d
	if d < MID + (if b.mode == "cells" then 24 else 0) or b.hot > 0 and d < HOT_AT and b.hotOk then
		return "cells"
	elseif d < ROWS + (if b.mode == "far" then 40 else 0) then
		return "far"
	elseif d < FAR + (if b.mode == "top" then 60 else 0) then
		return "top" -- so far away only the roof of leaves
	end
	return "none"
end
local function survey(at)
	local hot = {}
	for c, b in down do
		if b.d and b.d >= MID and not hot[b] then
			hot[b] = true
			table.insert(hot, b)
		end
	end
	for _, b in list do
		b.hotOk = false
	end
	table.sort(hot, function(a, b)
		return a.d < b.d
	end)
	for i, b in ipairs(hot) do
		b.hotOk = i <= HOT_MOST -- the nearest ones
	end
	table.clear(queue)
	for _, b in list do
		local w = wanted(b, at)
		if w ~= (b.mode or "none") then
			table.insert(queue, { if w == "cells" then b.d - 5000 else b.d, b, w }) -- corn near the camera first
		end
	end
	table.sort(queue, function(a, b)
		return a[1] > b[1]
	end)
end
local function change(b, w, at)
	if w == "cells" then
		open(b, at)
		for _, c in b.cells do -- a car was here already
			if c and c.down and not c.growing then
				local till = c.down
				c.growing = -1e9
				b.hot -= 0
				press(c, b, 0, 0, till, c.heading)
			end
		end
		hideFar(b)
	else
		if b.mode == "cells" then
			closeCells(b)
		else
			hideFar(b)
		end
		b.mode = nil
		if w ~= "none" then
			showFar(b, w)
		end
	end
end

-- Wind: waves run over the field in the direction of GlobalWind. Close plants move every frame, the cards behind them in turns
local turn = 0
local TURNS = if low then 6 else 3
local CALM_AT = if low then 75 else 105 -- no wind in the corn beyond
local function sway(t, at)
	local g = workspace.GlobalWind
	local speed = g.Magnitude
	local dir = if speed > 0.1 then g.Unit else V3(1, 0, 0)
	local axis = V3(dir.Z, 0, -dir.X)
	local power = 0.35 + math.min(speed, 20) / 26
	turn = (turn + 1) % TURNS
	local look = workspace.CurrentCamera.CFrame.LookVector
	for b in live do
		local close = b.d and b.d < NEAR
		-- moving the pieces was the most expensive part: cards far away or behind the camera stand still, the sway fades out before
		local calm = if close or not b.d then 1 else math.clamp((CALM_AT - b.d) / 30, 0, 1)
		local seen = close or b.d and (b.x - at.X) * look.X + (b.z - at.Z) * look.Z > -BLOCK
		if close or seen and (calm > 0 or b.calm ~= 0) and (b.i + b.j) % TURNS == turn then
			b.calm = calm
			for _, c in b.cells do
				if c and c.part and not c.down then
					local run = (c.x * dir.X + c.z * dir.Z)
					local wave = math.sin(run * 0.045 - t * 1.5 + c.phase) -- a long wave, gusts on it, a small tremble
					local gust = math.max(0, math.noise(run * 0.011 - t * 0.33, (c.x * axis.X + c.z * axis.Z) * 0.014, 5)) * 1.9
					local a = calm * power * (0.035 + 0.045 * wave + 0.13 * gust + 0.012 * math.sin(t * 5.3 + c.v))
					local cf = CFrame.fromAxisAngle(axis, a)
					if b.d and b.d < NEAR + BLOCK then
						for _, q in near do -- plants beside a car lean away from it
							local dx, dz = c.x - q[1].X, c.z - q[1].Z
							local d = math.sqrt(dx * dx + dz * dz)
							if d < 15 and d > 0.1 then
								cf = CFrame.fromAxisAngle(V3(dz / d, 0, -dx / d), 0.3 * (1 - d / 15)) * cf
							end
						end
					end
					local foot = V3(c.x, c.y, c.z)
					move(c.part, CF(foot) * cf * CF(-foot) * c.base)
				end
			end
		end
	end
end
local function retouch(at) -- real leaves or cards, by distance
	local r, o = NEAR * NEAR, (NEAR + 6) ^ 2
	for b in live do
		if b.d and b.d < NEAR + BLOCK + 20 then
			for _, c in b.cells do
				if c and c.part and not c.down then
					local d = (c.x - at.X) ^ 2 + (c.z - at.Z) ^ 2
					dress(c, d < (if c.near then o else r))
				end
			end
		end
	end
end
local function flush()
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveTo, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(moveParts)
		table.clear(moveTo)
		table.clear(moveAt)
	end
end
local clock = 0
Run.Heartbeat:Connect(function(dt)
	local now = os.clock()
	local at = workspace.CurrentCamera.CFrame.Position
	local dx, dz = math.max(X0 - at.X, at.X - X1, 0), math.max(Z0 - at.Z, at.Z - Z1, 0)
	local away = not script:GetAttribute("On") or math.sqrt(dx * dx + dz * dz) > FAR
	if away then
		if not asleep then
			asleep = true
			for _, b in list do
				if b.mode then
					change(b, "none", at)
				end
			end
			for c, b in down do
				c.down, c.growing = nil, nil
				b.hot = 0
			end
			table.clear(down)
			flush()
		end
		return
	end
	asleep = false
	clock += dt
	if clock > 0.15 then
		clock = 0
		survey(at)
		retouch(at)
		for m in cars do
			if not m.Parent then
				cars[m] = nil
			end
		end
	end
	local left = PER_FRAME
	while left > 0 and #queue > 0 do
		local q = table.remove(queue)
		change(q[2], q[3], at)
		left -= if q[3] == "cells" or q[2].mode == "cells" then 1 else 0.1
	end
	drive(now, at)
	regrow(now)
	if WIND then
		sway(now, at)
	end
	flush()
	home:SetAttribute("Pieces", made)
end)
