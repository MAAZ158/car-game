--!nocheck
-- The trees of the three mountain parts, on this screen only. In the place stand a card for the distance (persistent, so never missing) and an invisible trunk that cars
-- hit; the trees you see close up are made here from ReplicatedStorage.TreeKit, where the card stands, and taken away again. So 11,000 trees no longer have to be sent
-- to every device while it drives, and there is never a card and a tree in one place. Made ready by Tools/SlimMountains.luau.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Needs the ModuleScript MapCells beside it.
-- Attributes, also while playing: Near, Far (studs: full detail, light model), Night (the cards' tint at night).
local CS, RS, Run = game:GetService("CollectionService"), game:GetService("ReplicatedStorage"), game:GetService("RunService")
local MapCells = require(script.Parent:WaitForChild("MapCells"))
local kit = RS:WaitForChild("TreeKit")
local V3, up = Vector3.new, Vector3.yAxis
-- From 1 Jan 2027 (evening) no tree is made while you drive: all of them are made at the start and only moved, which takes a tenth of the time. They stand ready further ahead
-- in the direction of travel: at 300 studs/s full trees 190 and light ones 360 studs ahead (before: 95 and 240, on a slow device half of that, so they appeared right before the car).
for name, value in { Near = 130, Far = 300, Ahead = 60, Night = Color3.fromRGB(150, 160, 146) } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local EDGE, BUDGET, MAKE = 22, 0.0025, 2 -- hysteresis; seconds per frame; trees made in one frame if the store runs out
local LEAST = 0.8 -- DetailCare may not bring the trees nearer than this share
-- the most trees of each kind that can be in reach at once, counted from Data/trees_placed.json along all roads, and some more: { light, full }
local STORE = { Mountain_Pine_V1 = { 75, 14 }, Cedar_Tree_V2 = { 130, 34 }, Mountain_Pine_V2 = { 130, 24 }, Cedar_Tree_V1 = { 130, 34 }, Zelkova_Tree_V1 = { 85, 18 }, Maple_Tree_V1 = { 122, 18 },
	Coast_Pine_V1 = { 60, 30 }, Coast_Pine_V2 = { 50, 26 }, Coast_Pine_V3 = { 36, 24 } } -- the beach
local home = Instance.new("Folder")
home.Name, home.Parent = "MountainTrees", workspace
local AWAY = CFrame.new(0, 20000, 0)
local moveParts, moveTo, moveAt = {}, {}, {}
local function move(p, cf) -- one place for every part and frame: the last one counts
	local i = moveAt[p]
	if not i then
		i = #moveParts + 1
		moveAt[p], moveParts[i] = i, p
	end
	moveTo[i] = cf
end
local function flush()
	if #moveParts > 0 then
		workspace:BulkMoveTo(moveParts, moveTo, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(moveParts)
		table.clear(moveTo)
		table.clear(moveAt)
	end
end
local kinds = {} -- which kind a card is: by its mesh
for _, card in kit:GetChildren() do
	local kind = card:GetAttribute("Kind")
	if kind then
		local p = card:FindFirstChildWhichIsA("BasePart")
		-- two cards of the same kind share one store
		local twin = nil
		for _, k in kinds do
			twin = if k.name == kind then k else twin
		end
		kinds[p.MeshId] = { name = kind, near = kit:WaitForChild(kind), far = kit:WaitForChild(kind .. "_LOD"), high = p.Size.Y, rel = card:GetPivot():ToObjectSpace(p.CFrame), nears = {}, fars = {}, facing = card:GetAttribute("Facing") == true }
		if twin then
			kinds[p.MeshId].nears, kinds[p.MeshId].fars, kinds[p.MeshId].twin = twin.nears, twin.fars, true
		end
	end
end
local terrain = RaycastParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { workspace.Terrain }
local made, making = 0, 0
local function build(kind, full) -- a tree for the store: its parts with their places and sizes at size 1
	local m = (if full then kind.near else kind.far):Clone()
	local pivot, unit = m:GetPivot(), { model = m, parts = {}, pads = {}, full = full, kind = kind }
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			local rel = pivot:ToObjectSpace(p.CFrame)
			table.insert(unit.parts, { p, rel.Position, rel.Rotation, p.Size })
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.CastShadow = full and p.Name ~= "Branches"
			p.CFrame = AWAY
		end
	end
	for _, name in if full then { "ContactShadow", "Litter" } else {} do -- contact shadow and needles round the trunk
		local src = kit:FindFirstChild(name)
		if src then
			local p = src:Clone()
			p.CFrame, p.Parent = AWAY, m
			table.insert(unit.pads, p)
		end
	end
	m.Name, m.Parent = if full then "Near" else "Far", home
	made += 1
	return unit
end
local function take(kind, full)
	local unit = table.remove(if full then kind.nears else kind.fars)
	if not unit and making < MAKE then
		making += 1
		unit = build(kind, full)
	end
	return unit
end
local function place(unit, q)
	local k = q.size
	for _, t in unit.parts do
		local size = t[4] * k
		if t[1].Size ~= size then
			t[1].Size = size
		end
		move(t[1], q.cf * (CFrame.new(t[2] * k) * t[3]))
	end
	if #unit.pads > 0 then
		local hit = workspace:Raycast(q.foot + up * 12, V3(0, -24, 0), terrain)
		local flat = hit and hit.Normal.Y > 0.8
		for _, p in unit.pads do
			local litter = p.Name == "Litter"
			if flat and (not litter or q.foot.X % 2 < 1) then
				local wide = if litter then 17 else 15 * k
				local normal = hit.Normal
				local side = (Vector3.xAxis - normal * normal.X).Unit
				p.Size = V3(wide, 0.1, wide)
				move(p, CFrame.fromMatrix(hit.Position + normal * (if litter then 0.42 else 0.3), side, normal) * CFrame.Angles(0, q.foot.X % 6.28, 0))
			else
				move(p, AWAY)
			end
		end
	end
end
local function give(unit)
	for _, t in unit.parts do
		move(t[1], AWAY)
	end
	for _, p in unit.pads do
		move(p, AWAY)
	end
	if unit.full then
		unit.model.Parent = home
	end
	table.insert(if unit.full then unit.kind.nears else unit.kind.fars, unit)
end
local function enter(q) -- the tree's own model; other scripts (wind, sun shafts) find it by its tag
	local m = Instance.new("Model")
	m.Name = "Tree"
	m:SetAttribute("Foot", q.foot)
	m:SetAttribute("Mountain", true)
	m.Parent = home
	q.model = m
	m:AddTag("TreeSwap")
end
local function leave(q)
	if q.near then
		give(q.near)
		q.near = nil
	end
	if q.far then
		give(q.far)
		q.far = nil
	end
	if q.model then
		q.model:Destroy()
		q.model = nil
	end
end
local cards = MapCells.new(64, 3)
-- A far tree is one sheet that always faces the player, like in most games with big forests: crossed sheets had one white and one dark half in a low sun.
-- It is turned again when the player has moved round it by about 12 to 17 degrees. Only the far ones, and only where that can have happened.
local TURN = 0.25
local seen = Vector3.zero -- the camera itself (distances are measured from a point ahead of it)
local function face(q, p)
	local x, z = seen.X - q.foot.X, seen.Z - q.foot.Z
	local d = math.sqrt(x * x + z * z)
	if d < 1 then
		return 1
	end
	x, z = x / d, z / d
	if not q.fx or q.fx * x + q.fz * z < 0.985 then
		q.fx, q.fz = x, z
		local at = q.cf.Position + up * (q.kind.rel.Position.Y * q.size)
		move(p, CFrame.lookAt(at, at + V3(x, 0, z)))
	end
	return math.max(d * TURN, 8) -- studs until it has to be looked at again
end
local NEAR, FAR = 130, 300
local function look(q, d, p)
	local was = q.now
	local at = if q.first then NEAR else 0
	local now = if d < (if was == "near" then at + EDGE else at) then "near"
		elseif d < (if was == "near" or was == "far" then FAR + EDGE else FAR) then "far"
		elseif d < (if was == "gone" then q.last - 80 else q.last) then "card"
		else "gone"
	if now ~= was then
		if now == "near" or now == "far" then
			local unit = take(q.kind, now == "near")
			if not unit then
				return -1 -- next frame; until then what stands there stays
			end
			if not q.model then
				enter(q)
			end
			local old = if now == "near" then q.far else q.near
			if now == "near" then
				q.near, q.far = unit, nil
				unit.model.Parent = q.model
			else
				q.far, q.near = unit, nil
			end
			place(unit, q)
			if old then
				give(old)
			end
			p.LocalTransparencyModifier = 1
		else
			leave(q)
			p.LocalTransparencyModifier = if now == "card" then 0 else 1
		end
		q.now = now
	end
	if now == "card" and was ~= "card" and q.kind.facing then
		face(q, p)
	end
	return if now == "near" then at + EDGE - d
		elseif now == "far" then math.min(if at > 0 then d - at else math.huge, FAR + EDGE - d)
		elseif now == "card" then math.min(d - FAR, q.last - d)
		else d - (q.last - 80)
end
-- The turning has its own queue and its own time, so that it never holds up the trees close by
local turns = MapCells.new(128, 8)
local TURN_BUDGET = 0.001
local function watch(q, d, p)
	return if q.now == "card" then face(q, p) elseif q.now == "gone" then 200 else 40
end
-- at night the cards (one flat picture) looked pale beside the real trees
local tint, tintJob = nil, 0
local function colour(p)
	local s = p:FindFirstChildOfClass("SurfaceAppearance")
	if s and tint then
		local own = s:GetAttribute("OwnTint") -- the card's tint as built, kept on it
		if not own then
			own = s.Color
			s:SetAttribute("OwnTint", own)
		end
		s.Color = Color3.new(own.R * tint.R, own.G * tint.G, own.B * tint.B)
	end
end
local function add(p)
	local foot, kind = p:GetAttribute("Foot"), p:GetAttribute("NearAt") and kinds[p.MeshId]
	if foot and kind then
		local size = p.Size.Y / kind.high
		local cf = p.CFrame * (CFrame.new(kind.rel.Position * size) * kind.rel.Rotation):Inverse()
		local q = { kind = kind, size = size, cf = cf, foot = foot, first = p:GetAttribute("First") == true, last = p:GetAttribute("FarAt") or 3200 }
		cards:add(p, foot, q)
		if kind.facing then
			turns:add(p, foot, q)
		end
		colour(p)
	end
end
CS:GetInstanceAddedSignal("FarHide"):Connect(add)
CS:GetInstanceRemovedSignal("FarHide"):Connect(function(p)
	local w = cards.where[p]
	if w then
		leave(w[1].items[w[2]][3])
		cards:remove(p)
		turns:remove(p)
	end
end)
for _, p in CS:GetTagged("FarHide") do
	add(p)
end
local function night()
	tint = if workspace:GetAttribute("IsNight") then script:GetAttribute("Night") else Color3.new(1, 1, 1)
	tintJob += 1
	local job, n = tintJob, 0
	for _, cell in table.clone(cards.list) do
		for _, q in cell.items do
			colour(q[1])
			n += 1
		end
		if n > 150 then
			n = 0
			task.wait()
			if job ~= tintJob then
				return
			end
		end
	end
end
workspace:GetAttributeChangedSignal("IsNight"):Connect(night)
script:GetAttributeChangedSignal("Night"):Connect(night)
task.spawn(night)
-- The store is filled before the first drive (LoadFirst shows its screen until Ready)
task.spawn(function()
	local start = os.clock()
	for _, full in { true, false } do
		for _, kind in kinds do
			if kind.twin then
				continue
			end
			local n = (STORE[kind.name] or { 90, 20 })[if full then 2 else 1]
			local list = if full then kind.nears else kind.fars
			for _ = 1, n do
				table.insert(list, 1, build(kind, full))
				if os.clock() - start > 0.006 then
					task.wait()
					start = os.clock()
				end
			end
		end
	end
	script:SetAttribute("Ready", true)
end)
local before, pace, ahead = nil, Vector3.zero, Vector3.zero
Run.PreRender:Connect(function(dt)
	local detail = math.max(script.Parent:GetAttribute("Detail") or 1, LEAST) -- DetailCare: less on a screen that can't keep up
	local near, far = script:GetAttribute("Near") * detail, script:GetAttribute("Far") * detail
	if near ~= NEAR or far ~= FAR then
		NEAR, FAR = near, far
		cards:again()
	end
	-- the trees stand ready round a point ahead of the camera in the direction in which it travels (not in which it looks)
	local eye = workspace.CurrentCamera.CFrame.Position
	local way = if before then (eye - before) * V3(1, 0, 1) else Vector3.zero
	before = eye
	if way.Magnitude > 60 then -- a jump
		pace, ahead = Vector3.zero, Vector3.zero
	else
		pace = pace:Lerp(way / math.max(dt, 0.001), math.min(dt * 3, 1))
		local most = script:GetAttribute("Ahead") * detail
		ahead = pace * 0.3
		if ahead.Magnitude > most then
			ahead = ahead.Unit * most
		end
	end
	making, seen = 0, eye
	cards:step(eye + ahead, BUDGET, look)
	turns:step(eye, TURN_BUDGET, watch)
	flush()
	home:SetAttribute("Made", made)
end)
