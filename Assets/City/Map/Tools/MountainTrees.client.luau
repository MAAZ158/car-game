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
for name, value in { Near = 95, Far = 240, Night = Color3.fromRGB(150, 160, 146) } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local EDGE, BUDGET, NEW = 22, 0.002, 6 -- (at 300 studs/s 95 trees a second come into reach, and one costs 0.3 ms) hysteresis; seconds per frame; most new trees in one frame (more only right round the camera)
local home = Instance.new("Folder")
home.Name, home.Parent = "MountainTrees", workspace
-- which kind a card is: by its mesh
local kinds = {}
for _, card in kit:GetChildren() do
	local kind = card:GetAttribute("Kind")
	if kind then
		local p = card:FindFirstChildWhichIsA("BasePart")
		kinds[p.MeshId] = { near = kit:WaitForChild(kind), far = kit:WaitForChild(kind .. "_LOD"), high = p.Size.Y, rel = card:GetPivot():ToObjectSpace(p.CFrame), pool = {} }
	end
end
local terrain = RaycastParams.new()
terrain.FilterType, terrain.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { workspace.Terrain }
local made = 0
local function copy(src, cf, size, shadow)
	local m = src:Clone()
	m:ScaleTo(src:GetScale() * size)
	m:PivotTo(cf)
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
			p.CastShadow = shadow and p.Name ~= "Branches"
		end
	end
	made += 1
	return m
end
local function patch(name, foot, normal, size, lift) -- contact shadow and needles round the trunk
	local src = kit:FindFirstChild(name)
	if not src then
		return nil
	end
	local p = src:Clone()
	local side = (Vector3.xAxis - normal * normal.X).Unit
	p.Size = V3(size, 0.1, size)
	p.CFrame = CFrame.fromMatrix(foot + normal * lift, side, normal) * CFrame.Angles(0, foot.X % 6.28, 0)
	return p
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
local function setNear(q)
	local m = copy(q.kind.near, q.cf, q.size, true)
	m.Name = "Near"
	local hit = workspace:Raycast(q.foot + up * 12, V3(0, -24, 0), terrain)
	if hit and hit.Normal.Y > 0.8 then
		for _, d in { { "ContactShadow", 15 * q.size, 0.3 }, if q.foot.X % 2 < 1 then { "Litter", 17, 0.42 } else nil } do
			local p = patch(d[1], hit.Position, hit.Normal, d[2], d[3])
			if p then
				p.Parent = m
			end
		end
	end
	m.Parent = q.model
	q.near = m
end
local function setFar(q)
	local pool = q.kind.pool
	local m = table.remove(pool)
	if m then
		m:ScaleTo(q.kind.far:GetScale() * q.size)
		m:PivotTo(q.cf)
	else
		m = copy(q.kind.far, q.cf, q.size, false)
		m.Name = "Far"
	end
	m.Parent = q.model
	q.far = m
end
local function dropNear(q)
	if q.near then
		q.near:Destroy()
		q.near = nil
	end
end
local function dropFar(q)
	if q.far then
		q.far.Parent = nil
		table.insert(q.kind.pool, q.far)
		q.far = nil
	end
end
local cards = MapCells.new(64, 3)
local fresh, NEAR, FAR = 0, 95, 240
local function look(q, d, p)
	local was = q.now
	local at = if q.first then NEAR else 0
	local now = if d < (if was == "near" then at + EDGE else at) then "near" elseif d < (if was == "card" or not was then FAR else FAR + EDGE) then "far" else "card"
	if now ~= was then
		if now ~= "card" and fresh >= NEW and d > 60 then
			return -1 -- next frame; until then the card stands
		end
		if now == "card" then
			p.LocalTransparencyModifier = 0
			dropNear(q)
			dropFar(q)
			if q.model then
				q.model:Destroy()
				q.model = nil
			end
		else
			fresh += 1
			if not q.model then
				enter(q)
			end
			if now == "near" then
				setNear(q)
				dropFar(q)
			else
				setFar(q)
				dropNear(q)
			end
			p.LocalTransparencyModifier = 1
		end
		q.now = now
	end
	if now == "card" then
		if d >= q.own then
			return d - q.own
		end
		p.LocalTransparencyModifier = 0 -- after a jump from far away FarHide has left it hidden
	end
	return if now == "near" then at + EDGE - d elseif now == "far" then math.min(if at > 0 then d - at else math.huge, FAR + EDGE - d) else d - FAR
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
		cards:add(p, foot, { kind = kind, size = size, cf = cf, foot = foot, first = p:GetAttribute("First") == true, own = p:GetAttribute("NearAt") + 80 })
		colour(p)
	end
end
CS:GetInstanceAddedSignal("FarHide"):Connect(add)
CS:GetInstanceRemovedSignal("FarHide"):Connect(function(p)
	local w = cards.where[p]
	if w then
		local q = w[1].items[w[2]][3]
		dropNear(q)
		dropFar(q)
		if q.model then
			q.model:Destroy()
		end
		cards:remove(p)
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
Run.PreRender:Connect(function()
	local detail = script.Parent:GetAttribute("Detail") or 1 -- DetailCare: less on a screen that can't keep up
	local near, far = script:GetAttribute("Near") * detail, script:GetAttribute("Far") * detail
	if near ~= NEAR or far ~= FAR then
		NEAR, FAR = near, far
		cards:again()
	end
	fresh = 0
	cards:step(workspace.CurrentCamera.CFrame.Position, BUDGET, look)
	home:SetAttribute("Made", made)
end)
