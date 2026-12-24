-- Dealership staff (PHASE9_PLAN.md §4, step D). "Hire staff" (one SORA upgrade) adds a reception desk on the owner's
-- ground floor (back strip x -15..-1, by the entrance) and Config.Staff.Count staff. A visitor uses the desk's
-- "Pick a car" prompt, picks a displayed car from the menu (StaffController), and a free staff member walks them to
-- it (riding the up escalators, coming back down the stairs), waits by the car, then returns to the desk.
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

local cfg = Config.Staff
local StaffService = {}

local BUSY = "All staff are busy, please wait"
local CORRIDOR = -21.3 -- z of the walkway behind the display pads (pads z -41..-23, railing from -19.6)
local LANE_UP, LANE_DOWN = -12.4, -16.8 -- escalator and stairs lanes (FloorService.LANES)
local FOOT, HEAD = -47.3, -12.5 -- x at the bottom (escalator foot / stairs end) and the top landing
local PAD_X = { -43, -31, -19, -7 }
-- Idle spots (plot-local x, z, facing x/z): 4 behind the counter, 2 greeters by the entrance.
local HOMES = { { -2.2, -18, -1, 0 }, { -2.2, -16, -1, 0 }, { -2.2, -14, -1, 0 }, { -2.2, -12, -1, 0 },
	{ -13.8, -12, 1, 0 }, { -13.8, -14.5, 1, 0 } }
local COLORS = {
	skin = { Color3.fromRGB(255, 220, 180), Color3.fromRGB(230, 180, 140), Color3.fromRGB(190, 135, 95),
		Color3.fromRGB(140, 95, 65), Color3.fromRGB(100, 70, 50), Color3.fromRGB(245, 200, 160) },
	uniform = Color3.fromRGB(20, 30, 60),
	trousers = Color3.fromRGB(35, 35, 45),
}
local ANIM = { idle = "rbxassetid://507766388", walk = "rbxassetid://507777826" } -- Roblox's default R15 animations

type Npc = { model: Model, hum: Humanoid, root: BasePart, label: TextLabel, home: number, floor: number,
	busy: Player?, abort: boolean, tracks: { [string]: AnimationTrack } }
type Desk = { owner: Player, base: CFrame, model: Model, staff: { Npc }, spawning: boolean, gone: boolean }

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
	local h = HOMES[i]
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
	local npc: Npc = { model = model, hum = hum, root = root, label = label, home = i, floor = 1, busy = nil,
		abort = false, tracks = {} }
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
	for i = 1, math.min(cfg.Count, #HOMES) do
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

-- Walks to a feet-level point; jumps there if it isn't reached in time (blocked, or knocked off the route).
local function walk(d: Desk, npc: Npc, to: Vector3)
	local flat = Vector3.new(1, 0, 1)
	local limit = ((to - npc.root.Position) * flat).Magnitude / cfg.WalkSpeed * 1.6 + 2
	local t, again = 0, 4
	npc.hum:MoveTo(to)
	while alive(d, npc) and t < limit do
		if ((to - npc.root.Position) * flat).Magnitude < 2 then
			return
		end
		t += task.wait(0.1)
		if t >= again then
			again += 4
			npc.hum:MoveTo(to) -- MoveTo gives up after 8 s on its own
		end
	end
	if alive(d, npc) then
		npc.model:PivotTo(CFrame.new(to + Vector3.new(0, 3, 0)) * npc.root.CFrame.Rotation)
	end
end

-- The plot-local route from where a staff member stands back to its desk spot: down the stairs floor by floor.
local function homeRoute(d: Desk, npc: Npc, fromX: number): { Vector3 }
	local route = {}
	local x = fromX
	for f = npc.floor, 2, -1 do
		table.insert(route, at(d, x, f, CORRIDOR))
		table.insert(route, at(d, HEAD, f, CORRIDOR))
		table.insert(route, at(d, HEAD, f, LANE_DOWN))
		table.insert(route, at(d, FOOT, f - 1, LANE_DOWN)) -- the stairs, walked down
		x = FOOT
	end
	local h = HOMES[npc.home]
	table.insert(route, at(d, x, 1, CORRIDOR))
	table.insert(route, at(d, h[1], 1, CORRIDOR))
	table.insert(route, at(d, h[1], 1, h[2]))
	return route
end

local function goHome(d: Desk, npc: Npc, fromX: number)
	npc.label.Text = "STAFF"
	setAnchored(npc, false)
	for _, p in homeRoute(d, npc, fromX) do
		if not alive(d, npc) then
			return
		end
		walk(d, npc, p)
	end
	if alive(d, npc) then
		npc.floor = 1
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
	local carX = PAD_X[(slot - 1) % Config.Upgrades.DisplaysPerFloor + 1]
	local h = HOMES[npc.home]
	npc.label.Text = "Follow me!"
	setAnchored(npc, false)
	-- Route: corridor, then per floor: escalator foot, ride up, top landing, corridor; then the car.
	local steps: { { pos: Vector3, floor: number, wait: boolean } } = {
		{ pos = at(d, h[1], 1, CORRIDOR), floor = 1, wait = false },
	}
	for f = 1, floor - 1 do
		table.insert(steps, { pos = at(d, FOOT, f, CORRIDOR), floor = f, wait = true })
		table.insert(steps, { pos = at(d, FOOT, f, LANE_UP), floor = f, wait = true }) -- boards once the customer is close
		table.insert(steps, { pos = at(d, HEAD, f + 1, LANE_UP), floor = f + 1, wait = false }) -- the escalator
		table.insert(steps, { pos = at(d, HEAD, f + 1, CORRIDOR), floor = f + 1, wait = true })
	end
	table.insert(steps, { pos = at(d, carX + 3, floor, CORRIDOR), floor = floor, wait = false })
	local x = h[1]
	local ok = true
	for _, s in steps do
		if s.wait and not waitFor(d, npc, customer, cfg.FollowRange, cfg.WaitForCustomer) then
			ok = false
			break
		end
		if not alive(d, npc) or npc.abort then
			ok = false
			break
		end
		walk(d, npc, s.pos)
		npc.floor = s.floor
		x = d.base:PointToObjectSpace(s.pos).X
	end
	if ok and alive(d, npc) then
		-- Face the car and wait for the customer, then stay a moment.
		local car = at(d, carX, floor, -32)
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
		goHome(d, npc, x)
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

-- Builds the desk on the owner's plot if they hired staff (claimed plot, data loaded). Safe to call often.
function StaffService.Build(owner: Player)
	local data = DataService.GetData(owner)
	local spot1 = DealershipService.GetPlotPart(owner, "DisplaySpot1")
	if desks[owner] or not data or not data.Dealership.Upgrades.Staff or not spot1 or spot1.Parent:GetAttribute("Style") then -- new dealerships: step 6
		return
	end
	local d: Desk = { owner = owner, base = spot1.CFrame * CFrame.new(43, -0.5, 32), -- BuildDealerships' plot frame
		model = Instance.new("Model"), staff = {}, spawning = false, gone = false }
	d.model.Name = "Reception"
	-- Counter along the right wall, out of the walkway from the entrance (x -15..-5 stays free).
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
	for _, other in { "Staff", "Characters", "CharactersSeated", "CarBody", "CarHull", "CarHullMine", "CarHullDriven" } do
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
				if l.X < -51 or l.X > 1 or l.Z < -51 or l.Z > -8 or l.Y < -5 then
					warn(("[StaffService] %s left the showroom; put back at the desk"):format(npc.model.Name))
					npc.abort = true -- an escort ends; its walk home starts from the desk spot
					npc.floor = 1
					npc.model:PivotTo(homeCFrame(d, npc.home))
				end
			end
		end
		task.wait(1)
	end
end

return StaffService
