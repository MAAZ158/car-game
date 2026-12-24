-- Dealership staff (PHASE9_PLAN.md §4, DEALERSHIP_V2_PLAN.md §5). "Hire staff" (one SORA upgrade) adds Config.Staff.Count
-- staff at the reception: the round desk that every new dealership has, or a counter built here in the old ones (back
-- strip x -15..-1, by the entrance). OLD and NEW below hold each one's places and trails. A visitor uses the desk's
-- "Pick a car" prompt, picks a displayed car from the menu (StaffController), and a free staff member walks them to
-- it (riding the up escalators, coming back down the stairs or the down escalators), waits by the car, then returns to the desk.
-- Staff are server NPCs made from a plain HumanoidDescription (body colours only, no catalog assets). They exist only
-- while a visitor is within Staff.ActiveRange of the desk, idle staff are anchored, and they're in a collision group
-- that touches no player, car or other staff, so they can't be pushed, can't push and can't block an escalator or
-- door. The server owns their physics. A waypoint they don't reach in time is jumped to (never stuck), and one found
-- outside the showroom is put back at the desk.
local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local ShowroomService = require(script.Parent.ShowroomService)
local FloorService = require(script.Parent.FloorService)
local DealershipKit = require(script.Parent.DealershipKit)

local cfg = Config.Staff
local StaffService = {}

local BUSY = "All staff are busy, please wait"

-- One point of a trail: x, z (plot space), floor, and whether to wait there for the customer.
type Step = { x: number, z: number, floor: number, wait: boolean? }
-- homes: idle spots (x, z, facing x/z), 4 at the desk, 2 greeters by the entrance. cars: where the display cars of a floor
-- stand (x, z). lo, hi: the room; staff outside it are put back.
-- up(h, i, floor): from home h to car i on that floor. down(floor, h): from the landing of an upper floor one floor down,
-- and from the ground floor's escalator or stairs to the desk.
type Layout = { homes: { { number } }, cars: { { number } }, lo: Vector3, hi: Vector3,
	up: ({ number }, number, number) -> { Step }, down: (number, { number }) -> { Step } }

local CORRIDOR = -21.3 -- z of the walkway behind the display pads (pads z -41..-23, railing from -19.6)
local LANE_UP, LANE_DOWN = -12.4, -16.8 -- escalator and stairs lanes (FloorService.LANES)
local FOOT, HEAD = -47.3, -12.5 -- x at the bottom (escalator foot / stairs end) and the top landing
local OLD: Layout = {
	homes = { { -2.2, -18, -1, 0 }, { -2.2, -16, -1, 0 }, { -2.2, -14, -1, 0 }, { -2.2, -12, -1, 0 },
		{ -13.8, -12, 1, 0 }, { -13.8, -14.5, 1, 0 } },
	cars = { { -43, -32 }, { -31, -32 }, { -19, -32 }, { -7, -32 } },
	lo = Vector3.new(-51, -5, -51), hi = Vector3.new(1, math.huge, -8),
	up = function(h, i, floor)
		local steps: { Step } = { { x = h[1], z = CORRIDOR, floor = 1 } }
		for f = 1, floor - 1 do
			table.insert(steps, { x = FOOT, z = CORRIDOR, floor = f, wait = true })
			table.insert(steps, { x = FOOT, z = LANE_UP, floor = f, wait = true }) -- boards once the customer is close
			table.insert(steps, { x = HEAD, z = LANE_UP, floor = f + 1 }) -- the escalator
			table.insert(steps, { x = HEAD, z = CORRIDOR, floor = f + 1, wait = true })
		end
		table.insert(steps, { x = ({ -40, -28, -16, -4 })[i], z = CORRIDOR, floor = floor })
		return steps
	end,
	down = function(floor, h)
		return { { x = HEAD, z = CORRIDOR, floor = floor }, { x = HEAD, z = LANE_DOWN, floor = floor },
			{ x = FOOT, z = LANE_DOWN, floor = floor - 1 }, -- the stairs, walked down
			{ x = FOOT, z = CORRIDOR, floor = floor - 1 }, { x = if floor == 2 then h[1] else HEAD, z = CORRIDOR, floor = floor - 1 } }
	end,
}

-- New dealerships: two free columns beside the escalators, right (x -16: displays 1 and 3 of a floor, the way up) and left
-- (x -36: displays 2 and 4, the way down). FRONT: the line between the front platforms and the desk.
local RIGHT, LEFT, FRONT = -16, -36, -35.7
local UP_X, DOWN_X, FOOT_Z, HEAD_Z = -22.3, -29.7, -12.5, 25.5 -- escalator lanes, and where they are left and entered
-- Between home h and a column: out of the desk's open back (in front of the art wall), or along the front for the greeters.
local function join(h: { number }, column: number): { Step }
	local desk = h[2] > FRONT
	local z = if desk then -22.5 else FRONT
	return { { x = if desk then -26 else h[1], z = z, floor = 1 }, { x = column, z = z, floor = 1 } }
end
local NEW: Layout = {
	homes = { { -28.2, -29.2, 0, -1 }, { -23.8, -29.2, 0, -1 }, { -28.2, -26.2, 0, -1 }, { -23.8, -26.2, 0, -1 },
		{ -31, -46, 0, -1 }, { -21, -46, 0, -1 } },
	cars = { { -11, -42 }, { -41, -42 }, { -7.4, 18 }, { -44.6, 18 } },
	lo = Vector3.new(-53, -5, -51), hi = Vector3.new(1, math.huge, 31),
	up = function(h, i, floor)
		local column = if i % 2 == 1 then RIGHT else LEFT
		local steps = join(h, if floor > 1 then RIGHT else column)
		for f = 1, floor - 1 do
			table.insert(steps, { x = RIGHT, z = FOOT_Z, floor = f, wait = true })
			table.insert(steps, { x = UP_X, z = FOOT_Z, floor = f, wait = true }) -- boards once the customer is close
			table.insert(steps, { x = UP_X, z = HEAD_Z, floor = f + 1 }) -- the escalator
			table.insert(steps, { x = if f + 1 == floor then column else RIGHT, z = HEAD_Z, floor = f + 1, wait = true })
		end
		if i > 2 then
			table.insert(steps, { x = column, z = 16, floor = floor })
		else
			if floor > 1 then
				table.insert(steps, { x = column, z = FOOT_Z, floor = floor, wait = true }) -- halfway along the room
			end
			table.insert(steps, { x = column, z = FRONT, floor = floor })
			table.insert(steps, { x = if i == 1 then -14 else -38, z = FRONT, floor = floor })
		end
		return steps
	end,
	down = function(floor, h)
		local steps: { Step } = { { x = DOWN_X, z = HEAD_Z, floor = floor }, { x = DOWN_X, z = FOOT_Z, floor = floor - 1 },
			{ x = LEFT, z = FOOT_Z, floor = floor - 1 } }
		if floor > 2 then
			table.insert(steps, { x = LEFT, z = HEAD_Z, floor = floor - 1 })
		else
			local way = join(h, LEFT)
			table.insert(steps, way[2])
			table.insert(steps, way[1])
		end
		return steps
	end,
}
local COLORS = {
	skin = { Color3.fromRGB(255, 220, 180), Color3.fromRGB(230, 180, 140), Color3.fromRGB(190, 135, 95),
		Color3.fromRGB(140, 95, 65), Color3.fromRGB(100, 70, 50), Color3.fromRGB(245, 200, 160) },
	uniform = Color3.fromRGB(20, 30, 60),
	trousers = Color3.fromRGB(35, 35, 45),
}
local ANIM = { idle = "rbxassetid://507766388", walk = "rbxassetid://507777826" } -- Roblox's default R15 animations

type Npc = { model: Model, hum: Humanoid, root: BasePart, label: TextLabel, home: number, floor: number,
	trail: { Step }, lost: boolean, busy: Player?, abort: boolean, tracks: { [string]: AnimationTrack } }
type Desk = { owner: Player, base: CFrame, layout: Layout, model: Model, staff: { Npc }, spawning: boolean, gone: boolean }

local desks: { [Player]: Desk } = {}
local escorts: { [Player]: Npc } = {}
local folder: Folder

local function notify(player: Player, text: string)
	Remotes.Notify:FireClient(player, text)
end

local function rootOf(player: Player): BasePart?
	local character = player.Character
	local hum = character and character:FindFirstChildOfClass("Humanoid")
	return if hum and hum.Health > 0 then character:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
end

-- World position of plot-local (x, floor top, z): feet level.
local function at(d: Desk, x: number, floor: number, z: number): Vector3
	return (d.base * CFrame.new(x, FloorService.Top(floor), z)).Position
end

local function part(parent: Instance, name: string, d: Desk, x0, y0, z0, x1, y1, z1, color: Color3, material: Enum.Material?)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = d.base * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- ── NPCs ───────────────────────────────────────────────────────────────────

local function homeCFrame(d: Desk, i: number): CFrame
	local h = d.layout.homes[i]
	local pos = d.base * CFrame.new(h[1], 3, h[2])
	return CFrame.lookAt(pos.Position, (pos * CFrame.new(h[3], 0, h[4])).Position)
end

local function play(npc: Npc, name: string)
	for k, t in npc.tracks do
		if k == name and not t.IsPlaying then
			t:Play(0.2)
		elseif k ~= name and t.IsPlaying then
			t:Stop(0.2)
		end
	end
end

local function setAnchored(npc: Npc, anchored: boolean)
	npc.root.Anchored = anchored
	if not anchored then
		npc.root:SetNetworkOwner(nil) -- the server moves staff; no client can
	end
end

local function makeNpc(d: Desk, i: number): Npc?
	local desc = Instance.new("HumanoidDescription")
	local skin = COLORS.skin[(d.owner.UserId + i) % #COLORS.skin + 1]
	desc.HeadColor = skin
	desc.LeftArmColor, desc.RightArmColor = COLORS.uniform, COLORS.uniform
	desc.TorsoColor = COLORS.uniform
	desc.LeftLegColor, desc.RightLegColor = COLORS.trousers, COLORS.trousers
	local ok, model = pcall(Players.CreateHumanoidModelFromDescription, Players, desc, Enum.HumanoidRigType.R15)
	if not ok or not model or d.gone then
		if ok and model then
			model:Destroy()
		end
		return nil
	end
	model.Name = ("Staff_%d_%d"):format(d.owner.UserId, i)
	local hum = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart
	local animate = model:FindFirstChild("Animate")
	if animate then
		animate:Destroy() -- a LocalScript can't run on an NPC; the server plays the two tracks below
	end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.WalkSpeed = cfg.WalkSpeed
	hum.BreakJointsOnDeath = false
	hum.RequiresNeck = false
	for _, state in { Enum.HumanoidStateType.Seated, Enum.HumanoidStateType.Ragdoll, Enum.HumanoidStateType.FallingDown,
		Enum.HumanoidStateType.Dead, Enum.HumanoidStateType.Climbing, Enum.HumanoidStateType.Swimming } do
		hum:SetStateEnabled(state, false)
	end
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.CollisionGroup = "Staff"
			p.CanTouch = false -- no seats, kill bricks or prompts triggered by staff
		end
	end
	local gui = Instance.new("BillboardGui")
	gui.Name = "StaffTag"
	gui.Size = UDim2.fromScale(5, 1.1)
	gui.StudsOffset = Vector3.new(0, 3, 0)
	gui.MaxDistance = 45
	gui.LightInfluence = 0
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundColor3 = Color3.fromRGB(20, 30, 60)
	label.BackgroundTransparency = 0.2
	label.TextColor3 = Color3.fromRGB(120, 220, 255)
	label.TextScaled = true
	label.Font = Enum.Font.GothamBold
	label.Text = "STAFF"
	label.Parent = gui
	Instance.new("UICorner", label)
	gui.Adornee = model:FindFirstChild("Head")
	gui.Parent = model
	root.Anchored = true
	model:PivotTo(homeCFrame(d, i))
	model.Parent = folder
	local npc: Npc = { model = model, hum = hum, root = root, label = label, home = i, floor = 1, trail = {}, lost = false,
		busy = nil, abort = false, tracks = {} }
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	for name, id in ANIM do
		local a = Instance.new("Animation")
		a.AnimationId = id
		local track = (animator :: Animator):LoadAnimation(a)
		track.Looped = true
		npc.tracks[name] = track
	end
	play(npc, "idle")
	hum.Running:Connect(function(speed)
		play(npc, if speed > 0.5 then "walk" else "idle")
	end)
	return npc
end

local function spawnStaff(d: Desk)
	d.spawning = true
	for i = 1, math.min(cfg.Count, #d.layout.homes) do
		local npc = makeNpc(d, i)
		if d.gone then
			if npc then
				npc.model:Destroy()
			end
			return
		end
		if npc then
			table.insert(d.staff, npc)
		end
	end
	d.spawning = false
end

local function despawnStaff(d: Desk)
	for _, npc in d.staff do
		npc.abort = true
		npc.model:Destroy()
	end
	table.clear(d.staff)
end

-- ── Walking ────────────────────────────────────────────────────────────────

local function alive(d: Desk, npc: Npc): boolean
	return not d.gone and npc.model.Parent ~= nil
end

-- Walks to a point of a trail; jumps there if it isn't reached in time (blocked, or knocked off the route).
local function walk(d: Desk, npc: Npc, s: Step)
	local to = at(d, s.x, s.floor, s.z)
	local flat = Vector3.new(1, 0, 1)
	local limit = ((to - npc.root.Position) * flat).Magnitude / cfg.WalkSpeed * 1.6 + 2
	local t, again = 0, 4
	npc.hum:MoveTo(to)
	while alive(d, npc) and not npc.lost and t < limit do
		if ((to - npc.root.Position) * flat).Magnitude < 2 then
			return
		end
		t += task.wait(0.1)
		if t >= again then
			again += 4
			npc.hum:MoveTo(to) -- MoveTo gives up after 8 s on its own
		end
	end
	if alive(d, npc) and not npc.lost then
		npc.model:PivotTo(CFrame.new(to + Vector3.new(0, 3, 0)) * npc.root.CFrame.Rotation)
	end
end

-- Back to the desk: the way it came on this floor, then down floor by floor.
local function goHome(d: Desk, npc: Npc)
	npc.label.Text = "STAFF"
	setAnchored(npc, false)
	local h = d.layout.homes[npc.home]
	local route: { Step } = {}
	for i = #npc.trail, 1, -1 do
		table.insert(route, npc.trail[i])
	end
	for f = npc.floor, 2, -1 do
		table.move(d.layout.down(f, h), 1, 5, #route + 1, route)
	end
	table.insert(route, { x = h[1], z = h[2], floor = 1 })
	for _, s in route do
		if not alive(d, npc) then
			return
		end
		walk(d, npc, s)
	end
	if alive(d, npc) then
		npc.floor, npc.trail, npc.lost = 1, {}, false
		setAnchored(npc, true)
		npc.model:PivotTo(homeCFrame(d, npc.home))
		play(npc, "idle")
	end
	npc.busy, npc.abort = nil, false
end

-- Waits until the customer is within FollowRange; false if they left, walked off or took too long.
local function waitFor(d: Desk, npc: Npc, customer: Player, range: number, limit: number): boolean
	local t, away = 0, 0
	while alive(d, npc) and not npc.abort do
		local r = rootOf(customer)
		if not customer.Parent or not r then
			return false
		end
		local dist = (r.Position - npc.root.Position).Magnitude
		if dist <= range then
			return true
		end
		away = if dist > cfg.LostRange then away + 0.25 else 0
		if away >= cfg.LostTime or t >= limit then
			return false
		end
		t += task.wait(0.25)
	end
	return false
end

local function escort(d: Desk, npc: Npc, customer: Player, slot: number)
	npc.busy, npc.abort = customer, false
	escorts[customer] = npc
	local floor = math.ceil(slot / Config.Upgrades.DisplaysPerFloor)
	local i = (slot - 1) % Config.Upgrades.DisplaysPerFloor + 1
	npc.label.Text = "Follow me!"
	setAnchored(npc, false)
	local ok = true
	for _, s in d.layout.up(d.layout.homes[npc.home], i, floor) do
		if s.wait and not waitFor(d, npc, customer, cfg.FollowRange, cfg.WaitForCustomer) then
			ok = false
			break
		end
		if not alive(d, npc) or npc.abort then
			ok = false
			break
		end
		walk(d, npc, s)
		if npc.lost then
			ok = false
			break
		elseif s.floor > npc.floor then
			npc.floor, npc.trail = s.floor, {} -- the way home starts from the landing
		else
			table.insert(npc.trail, s)
		end
	end
	if ok and alive(d, npc) then
		-- Face the car and wait for the customer, then stay a moment.
		local car = at(d, d.layout.cars[i][1], floor, d.layout.cars[i][2])
		npc.model:PivotTo(CFrame.lookAt(npc.root.Position, Vector3.new(car.X, npc.root.Position.Y, car.Z)))
		npc.label.Text = "Here it is!"
		if waitFor(d, npc, customer, cfg.ArriveRange, cfg.WaitAtCar) then
			local t = 0
			while t < cfg.StayAtCar and alive(d, npc) and not npc.abort and customer.Parent do
				t += task.wait(0.25)
			end
		end
	end
	if escorts[customer] == npc then
		escorts[customer] = nil
	end
	if alive(d, npc) then
		goHome(d, npc)
	end
end

-- ── Desk ───────────────────────────────────────────────────────────────────

local function freeStaff(d: Desk): Npc?
	for _, npc in d.staff do
		if not npc.busy then
			return npc
		end
	end
	return nil
end

local function onDeskPrompt(d: Desk, player: Player)
	if player == d.owner then
		return notify(player, "This is your dealership: your staff help visitors find your cars.")
	elseif escorts[player] then
		return notify(player, "A staff member is already helping you.")
	end
	local cars = ShowroomService.Displayed(d.owner)
	if #cars == 0 then
		return notify(player, "No cars on show here right now.")
	elseif not freeStaff(d) then
		return notify(player, if d.spawning then "Staff are on their way, try again in a moment." else BUSY)
	end
	Remotes.StaffMenu:FireClient(player, { owner = d.owner.UserId, name = d.owner.DisplayName, cars = cars })
end

-- C->S PickCar(ownerUserId, slot): a free staff member walks the visitor to that display.
local function onPickCar(player: Player, ownerId: unknown, slot: unknown)
	if not RateLimit.Allow(player, "PickCar", cfg.Cooldown) or typeof(ownerId) ~= "number" or typeof(slot) ~= "number"
		or slot ~= slot or math.floor(slot) ~= slot then
		return
	end
	local owner = Players:GetPlayerByUserId(ownerId)
	local d = owner and desks[owner]
	local r = rootOf(player)
	if not d or d.gone or player == owner or not r then
		return
	elseif escorts[player] then
		return notify(player, "A staff member is already helping you.")
	elseif (r.Position - d.model:GetPivot().Position).Magnitude > cfg.PickRange then
		return notify(player, "Walk up to the reception desk first.")
	end
	local found = false
	for _, car in ShowroomService.Displayed(d.owner) do
		found = found or car.slot == slot
	end
	if not found then
		return notify(player, "That car isn't on show anymore.")
	end
	local npc = freeStaff(d)
	if not npc then
		return notify(player, BUSY)
	end
	npc.busy = player -- claimed now, before the escort's first yield
	task.spawn(escort, d, npc, player, slot)
end

-- The old dealerships' counter along the right wall, out of the walkway from the entrance (x -15..-5 stays free).
local function counterDesk(d: Desk): BasePart
	local counter = part(d.model, "ReceptionDesk", d, -5, 0, -19, -3.5, 3.5, -11, Color3.fromRGB(235, 235, 240))
	part(d.model, "ReceptionTrim", d, -5.1, 3.5, -19.1, -3.4, 3.7, -10.9, Color3.fromRGB(40, 200, 255), Enum.Material.Neon)
	local sign = part(d.model, "ReceptionSign", d, -1, 6, -18, -0.9, 8, -12, Color3.fromRGB(20, 30, 60))
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Left -- faces into the showroom (-x)
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.TextScaled = true
	t.Font = Enum.Font.GothamBlack
	t.TextColor3 = Color3.fromRGB(120, 220, 255)
	t.Text = "RECEPTION"
	t.Parent = gui
	gui.Parent = sign
	return counter
end

-- Builds the desk on the owner's plot if they hired staff (claimed plot, data loaded). Safe to call often.
function StaffService.Build(owner: Player)
	local data = DataService.GetData(owner)
	local spot1 = DealershipService.GetPlotPart(owner, "DisplaySpot1")
	if desks[owner] or not data or not data.Dealership.Upgrades.Staff or not spot1 then
		return
	end
	local plotBase, shell = DealershipService.GetPlotBase(owner)
	local new = shell and shell:GetAttribute("Style") ~= nil -- built by DealershipKit
	local d: Desk = { owner = owner, layout = if new then NEW else OLD,
		base = if new then plotBase :: CFrame + Vector3.new(0, DealershipKit.LIFT, 0) else spot1.CFrame * CFrame.new(43, -0.5, 32), -- BuildDealerships' plot frame
		model = Instance.new("Model"), staff = {}, spawning = false, gone = false }
	d.model.Name = "Reception"
	local counter
	if new then -- the round desk is part of the interior; only the prompt's place on its front is ours
		counter = part(d.model, "ReceptionDesk", d, -28, 2.5, -34.8, -24, 3.5, -34.6, Color3.new(1, 1, 1))
		counter.Transparency, counter.CanCollide, counter.CanQuery, counter.CanTouch, counter.CastShadow = 1, false, false, false, false
	else
		counter = counterDesk(d)
	end
	d.model.PrimaryPart = counter
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "PickCarPrompt"
	prompt.ActionText = "Pick a car"
	prompt.ObjectText = "Reception"
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.MaxActivationDistance = cfg.PromptRange
	prompt.RequiresLineOfSight = false
	prompt.Parent = counter
	prompt.Triggered:Connect(function(player)
		onDeskPrompt(d, player)
	end)
	d.model.Parent = spot1.Parent
	desks[owner] = d
end

local function clear(owner: Player)
	local d = desks[owner]
	if not d then
		return
	end
	desks[owner] = nil
	d.gone = true
	for customer, npc in escorts do
		if table.find(d.staff, npc) then
			escorts[customer] = nil
			notify(customer, "The dealership closed.")
		end
	end
	despawnStaff(d)
	d.model:Destroy()
end

function StaffService.Init()
	if not PhysicsService:IsCollisionGroupRegistered("Staff") then
		PhysicsService:RegisterCollisionGroup("Staff")
	end
	for _, other in { "Staff", "Characters", "CharactersSeated", "CarBody", "CarHull", "CarHullMine", "CarHullDriven", "CarDoor" } do
		if not PhysicsService:IsCollisionGroupRegistered(other) then
			PhysicsService:RegisterCollisionGroup(other)
		end
		PhysicsService:CollisionGroupSetCollidable("Staff", other, false)
	end
	folder = Instance.new("Folder")
	folder.Name = "Staff"
	folder.Parent = workspace
	Remotes.PickCar.OnServerEvent:Connect(onPickCar)
	Players.PlayerRemoving:Connect(function(player)
		clear(player)
		local npc = escorts[player]
		if npc then
			escorts[player] = nil
			npc.abort = true
		end
	end)
end

-- 1 Hz: staff appear when a visitor comes within ActiveRange of a desk and go when none is near (and none is busy);
-- anyone found outside the showroom is put back at the desk.
function StaffService.Start()
	while true do
		for owner, d in desks do
			local near = false
			for _, p in Players:GetPlayers() do
				local r = p ~= owner and rootOf(p)
				if r and (r.Position - d.model:GetPivot().Position).Magnitude <= cfg.ActiveRange then
					near = true
					break
				end
			end
			if near and #d.staff == 0 and not d.spawning then
				task.spawn(spawnStaff, d)
			elseif not near and #d.staff > 0 and not d.spawning then
				local idle = true
				for _, npc in d.staff do
					idle = idle and not npc.busy
				end
				if idle then
					despawnStaff(d)
				end
			end
			for _, npc in d.staff do
				local l = d.base:PointToObjectSpace(npc.root.Position)
				if l:Max(d.layout.lo) ~= l or l:Min(d.layout.hi) ~= l then
					warn(("[StaffService] %s left the showroom; put back at the desk"):format(npc.model.Name))
					npc.abort = true -- an escort ends; its walk home starts from the desk spot
					npc.floor, npc.trail, npc.lost = 1, {}, npc.busy ~= nil
					npc.model:PivotTo(homeCFrame(d, npc.home))
				end
			end
		end
		task.wait(1)
	end
end

return StaffService
