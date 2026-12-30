-- Police-free PvP chases (design doc section 8, PHASE5_PLAN.md). Every event is printed as "[Chase] ...".
-- Clients draw from the model's Chase* attributes, ChaseHit / ChaseEnded, and ChaseUpdate (UpdateRate Hz, sent to
-- participants and players in the zone: map markers, zone ring, HUD).
-- A chase starts on any player-car steal, and on a world-spawn steal of a rarity in Config.Chase.Rarities.
--   Phase 0 (player cars): the car is held (park brake, server physics) for CutsceneTime while the owner picks a car
--           (PickChaseCar; their best car when time runs out). It spawns beside them and the chase starts.
--   Phase 1: HP StolenCarHP. Players in the zone may join for JoinWindow s (driving). Hits by chasers and the owner
--           take DamagePerHit. HP 0: the top hitter (ties: who hit last) takes the car: the owner -> it's recovered;
--           a chaser is seated in it -> phase 2.
--   Phase 2: HP Phase2HP, the new holder's store lock starts. Owner at OwnerHitsToRecover phase-2 hits -> recovered.
--           HP 0: the top phase-2 hitter gets the car (owner -> recovered).
-- Ends: delivery (DealershipService stores it), Take back (StealService), holder leaves / abandon (StealService
-- returns it), timeout. Timers (from the start of phase 1): chasers may chase for MaxDuration. A player car must be
-- delivered by Steal.DeliverTime (Super/Hyper: DeliverTimeRare), else it goes back to its owner; for Super/Hyper the
-- chasers are dropped at MaxDuration and the chase goes on owner-only until the deadline. A spawn-car chase ends at
-- MaxDuration and the thief keeps the car (it never times out; deliver it any time). Phase 2 has its own Phase2Duration. If the owner leaves, the chase goes on without them (chasers only, no owner share); a rejoined
-- owner isn't put back in. Every ending works with the owner offline (Phase 4 paths: ProfileStore message on delivery). Data changes only at the end, by the Phase 4 paths.
-- The holder is always the car's OwnerUserId, so an on-foot re-steal by someone outside the chase just changes it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarImpact = require(ReplicatedStorage.Shared.CarImpact)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local StealService = require(script.Parent.StealService)
local VehicleService = require(script.Parent.VehicleService)
local ProgressService = require(script.Parent.ProgressService)

type Part = {
	role: "chaser" | "owner", hits: number, hits2: number, lastHit: number, earned: number,
	touching: boolean, scored: boolean, minGap: number, peak: number, jumpT: number, selfJumpT: number,
}
type Chase = {
	id: number, model: Model, kind: string, ownerId: number?, phase: number, hp: number, startedAt: number?,
	joinUntil: number, parts: { [Player]: Part }, invited: { [Player]: boolean }, marked: { [Player]: boolean },
	travelled: number, lastPos: Vector3?, holdUntil: number, holdFrom: CFrame?, holdMax: number, picked: boolean,
	ownerCar: Model?, ended: boolean, ownerName: string?, ownerGone: boolean, endsAt: number,
	chasersUntil: number, chasersOut: boolean, holders: { [Player]: boolean },
}
type Sample = { pos: Vector3, vel: Vector3, cf: CFrame }

local ChaseService = {}
ChaseService.Log = {} :: { string } -- last 50 events, for playtest evals

local cfg = Config.Chase
local FLAT = Vector3.new(1, 0, 1)
local MEASURE_SPAN = 0.08 -- s: measured velocity is taken over at least this long (server positions arrive in steps)

local chases: { [Model]: Chase } = {}
local byId: { [number]: Chase } = {}
local nextId = 0
local frames: { { t: number, cars: { [Model]: Sample } } } = {} -- Heartbeat samples of cars in chases
local pairPaid: { [string]: { { t: number, amount: number } } } = {} -- "earnerId:holderId" -> payments

-- Cars outside chases that other players can damage with the same hit check (Hot contracts, ContractService):
-- model -> target. Every player but `driver` who drives a car is checked against it; onHit(hitter, part) runs on each
-- hit, after part.hits and part.lastHit are updated.
type Target = { driver: Player?, parts: { [Player]: Part }, onHit: (Player, Part) -> () }
ChaseService.Targets = {} :: { [Model]: Target }

local function log(text: string)
	table.insert(ChaseService.Log, ("%.2f %s"):format(os.clock(), text))
	if #ChaseService.Log > 50 then
		table.remove(ChaseService.Log, 1)
	end
	print("[Chase] " .. text)
end

local function notify(player: Player?, text: string)
	if player and player.Parent == Players then
		Remotes.Notify:FireClient(player, text)
	end
end

local function carName(model: Model): string
	local car = CarCatalog[model:GetAttribute("CarId")]
	return car and car.Name or "car"
end

local function holderOf(chase: Chase): Player?
	return Players:GetPlayerByUserId(chase.model:GetAttribute("OwnerUserId") or 0)
end

-- nil once the owner has left, even if they rejoin: they're out of the chase for good.
local function ownerOf(chase: Chase): Player?
	return chase.ownerId and not chase.ownerGone and Players:GetPlayerByUserId(chase.ownerId) or nil
end

-- Holder, owner and chasers still in the game.
local function everyone(chase: Chase): { Player }
	local list = {}
	local holder = holderOf(chase)
	if holder then
		table.insert(list, holder)
	end
	for p in chase.parts do
		if p.Parent == Players and p ~= holder then
			table.insert(list, p)
		end
	end
	return list
end

local function tell(chase: Chase, text: string)
	for _, p in everyone(chase) do
		notify(p, text)
	end
end

-- The chase this player is in (holder, owner or chaser), if any.
local function chaseOf(player: Player): Chase?
	for _, chase in chases do
		if chase.parts[player] or holderOf(chase) == player then
			return chase
		end
	end
	return nil
end

-- The car (in workspace.Cars) this player is driving.
local function drivenCar(player: Player): Model?
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	if not seat or not seat:IsA("VehicleSeat") then
		return nil
	end
	local cars = workspace:FindFirstChild("Cars")
	local node: Instance? = seat
	while node and node.Parent ~= cars do
		node = node.Parent
	end
	return node :: Model?
end

local function setHP(chase: Chase, phase: number, hp: number)
	chase.phase, chase.hp = phase, hp
	chase.model:SetAttribute("ChasePhase", phase)
	chase.model:SetAttribute("ChaseHP", hp)
end

-- Keeps the InChase player attribute (fast travel checks it, Phase 11) on exactly the current participants.
local function markPlayers(chase: Chase, ending: boolean)
	local now = {}
	if not ending then
		for _, p in everyone(chase) do
			now[p] = true
			chase.marked[p] = true
		end
	end
	for p in chase.marked do
		local want = now[p] or chaseOf(p) ~= nil
		if p:GetAttribute("InChase") ~= (want or nil) then
			p:SetAttribute("InChase", want or nil)
		end
	end
end

local function newPart(role: "chaser" | "owner"): Part
	return { role = role, hits = 0, hits2 = 0, lastHit = -math.huge, earned = 0, touching = false, scored = false,
		minGap = math.huge, peak = 0, jumpT = 0, selfJumpT = 0 }
end

-- ── Holding the car during the cutscene ─────────────────────────────────────

local function hold(chase: Chase, on: boolean)
	local primary = chase.model.PrimaryPart
	local brake = primary and primary:FindFirstChild("ParkBrake") :: LinearVelocity?
	if not primary or not brake then
		return
	end
	if on then
		-- The server simulates it, so the thief's client (A-Chassis sets them as owner when they sit) can't drive it.
		brake.MaxForce = primary.AssemblyMass * Config.Vehicle.ParkBrakeAccel
		brake.Enabled = true
		if primary:CanSetNetworkOwnership() and primary:GetNetworkOwner() ~= nil then
			primary:SetNetworkOwner(nil)
		end
		local moved = ((primary.Position - (chase.holdFrom :: CFrame).Position) * FLAT).Magnitude
		chase.holdMax = math.max(chase.holdMax, moved)
	else
		chase.model:SetAttribute("ChaseHold", nil)
		brake.Enabled = false
		local seat = chase.model:FindFirstChildWhichIsA("VehicleSeat", true)
		local driver = seat and seat.Occupant and Players:GetPlayerFromCharacter(seat.Occupant.Parent)
		if driver and primary:CanSetNetworkOwnership() then
			primary:SetNetworkOwner(driver)
		end
	end
end

-- ── Ending ──────────────────────────────────────────────────────────────────

-- Profile stats (PHASE8_PLAN.md §11): a thief who escapes wins, one caught or timed out loses; the owner wins by
-- recovering the car and loses when a thief or chaser keeps it; a chaser who takes the car wins. A car that went
-- back by timeout or abandon counts for nobody on the owner's side.
local function results(chase: Chase, outcome: string)
	local holder, owner = holderOf(chase), ownerOf(chase)
	local won, lost = {}, {}
	if outcome == "owner recovers" then
		if owner then
			table.insert(won, owner)
			ProgressService.Event(owner, "recover")
		end
		for p in chase.holders do
			table.insert(lost, p)
		end
	elseif outcome == "thief keeps" or outcome == "chaser takes" then
		if holder then
			table.insert(won, holder)
		end
		for p in chase.holders do
			if p ~= holder then
				table.insert(lost, p)
			end
		end
		if owner then
			table.insert(lost, owner)
		end
		if outcome == "thief keeps" and holder and chase.model:GetAttribute("State") == "Hot" then
			chase.model:SetAttribute("EscapedBy", holder.UserId) -- a spawn car kept after its chase: delivering it counts
		end
	else -- timeout, holder left, abandoned
		for p in chase.holders do
			table.insert(lost, p)
		end
	end
	ProgressService.ChaseResult(won, lost)
end

local function finish(chase: Chase, outcome: string, text: string)
	if chase.ended then
		return
	end
	chase.ended = true
	results(chase, outcome)
	local who = everyone(chase)
	chases[chase.model], byId[chase.id] = nil, nil
	if chase.phase == 0 then
		hold(chase, false)
	end
	for _, attr in { "ChaseId", "ChaseHP", "ChasePhase", "ChaseHold" } do
		chase.model:SetAttribute(attr, nil)
	end
	if chase.ownerCar and chase.ownerCar.Parent then
		chase.ownerCar:SetAttribute("CutsceneCar", nil)
	end
	markPlayers(chase, true)
	for _, p in who do -- ChaseController shows the end banner
		Remotes.ChaseEnded:FireClient(p, { chaseId = chase.id, outcome = outcome, text = text })
	end
	local stats = {}
	for p, part in chase.parts do
		table.insert(stats, ("%s(%s) hits %d/%d $%d"):format(p.Name, part.role, part.hits, part.hits2, part.earned))
	end
	log(("#%d ended: %s (%s) after %.1fs, travelled %d | %s"):format(chase.id, outcome, text,
		chase.startedAt and os.clock() - chase.startedAt or 0, chase.travelled, table.concat(stats, ", ")))
end

-- The car goes back to its owner (a spawn: removed).
local function recover(chase: Chase, why: string)
	finish(chase, "owner recovers", "Owner recovered the car")
	log(("#%d recovered: %s"):format(chase.id, why))
	StealService.ReturnCar(chase.model)
end

-- The player gets the car for good now (StealService.GiveCar yields, so it runs on its own thread).
local function award(chase: Chase, player: Player, outcome: string)
	finish(chase, outcome, ("%s got the car — chase over"):format(player.DisplayName))
	task.spawn(function()
		if not StealService.GiveCar(chase.model, player) and chase.model.Parent then
			log(("#%d GiveCar to %s failed, returning the car"):format(chase.id, player.Name))
			StealService.ReturnCar(chase.model)
		end
	end)
end

-- ── Starting ────────────────────────────────────────────────────────────────

-- uuid -> record of the owner's cars that can be spawned (not out stolen).
local function spawnable(owner: Player): { [string]: { [string]: any } }
	local data = DataService.GetData(owner)
	local stolen = {}
	for _, m in workspace.Cars:GetChildren() do
		if m:GetAttribute("HotPlayerCar") and m:GetAttribute("OriginalOwnerUserId") == owner.UserId then
			stolen[m:GetAttribute("CarUuid") or ""] = true
		end
	end
	local list = {}
	for uuid, record in data and data.Cars or {} do
		if not stolen[uuid] and CarCatalog[record.ModelId] then
			list[uuid] = record
		end
	end
	return list
end

-- Phase 1: the chase officially starts (players nearby are invited from now on).
local function begin(chase: Chase)
	if chase.phase == 0 then
		hold(chase, false)
	end
	setHP(chase, 1, cfg.StolenCarHP)
	chase.startedAt = os.clock()
	chase.chasersUntil = os.clock() + cfg.MaxDuration
	local rare = cfg.Rarities[chase.model:GetAttribute("Rarity")]
	chase.endsAt = os.clock() + (if chase.kind ~= "player" then cfg.MaxDuration
		elseif rare then Config.Steal.DeliverTimeRare else Config.Steal.DeliverTime)
	chase.joinUntil = os.clock() + cfg.JoinWindow
	chase.lastPos = chase.model.PrimaryPart and chase.model.PrimaryPart.Position
	tell(chase, "The chase is on!")
	log(("#%d phase 1 (%s %s)"):format(chase.id, chase.kind, carName(chase.model)))
end

-- The owner's chase car: spawned beside them (nothing if they're already driving), then phase 1.
local function pick(chase: Chase, uuid: string?, auto: boolean)
	if chase.picked or chase.ended then
		return
	end
	chase.picked = true
	local owner = ownerOf(chase)
	local humanoid = owner and owner.Character and owner.Character:FindFirstChildOfClass("Humanoid")
	local root = humanoid and humanoid.RootPart
	local data = owner and DataService.GetData(owner)
	local record = data and uuid and data.Cars[uuid]
	local spawned = "nothing"
	if owner and humanoid and root and humanoid.Health > 0 and record then
		if humanoid.SeatPart then
			spawned = "nothing (already driving)"
		else
			-- shortcut: 9 studs beside the owner, away from the stolen car, with no clearance check; find a free road
			-- spot if cars spawn inside walls in playtests.
			local carPos = chase.model.PrimaryPart and chase.model.PrimaryPart.Position or root.Position
			local away = (root.Position - carPos) * FLAT
			away = if away.Magnitude > 1 then away.Unit else (root.CFrame.RightVector * FLAT).Unit
			local pos = root.Position + away * 9
			local look = chase.model.PrimaryPart and chase.model.PrimaryPart.CFrame.LookVector * FLAT or Vector3.zAxis
			local car = VehicleService.SpawnCar(owner, record.ModelId, CFrame.lookAt(pos, pos + look.Unit), uuid :: string)
			if car then
				car:SetAttribute("CutsceneCar", true)
				chase.ownerCar = car
				task.spawn(VehicleService.SeatDriver, car, humanoid)
				spawned = record.ModelId
			end
		end
	end
	local holdTime = os.clock() - (chase.holdUntil - cfg.CutsceneTime)
	log(("#%d %s pick %s after %.2fs; car moved %.2f studs during the hold"):format(chase.id,
		if auto then "auto" else "owner", spawned, holdTime, chase.holdMax))
	begin(chase)
end

function ChaseService.OnSteal(model: Model, thief: Player, kind: string)
	if chases[model] or (kind == "spawn" and not cfg.Rarities[model:GetAttribute("Rarity")]) then
		return
	end
	nextId += 1
	local chase: Chase = {
		id = nextId, model = model, kind = kind, ownerId = nil, phase = 0, hp = cfg.StolenCarHP, startedAt = nil,
		joinUntil = 0, parts = {}, invited = {}, marked = {}, travelled = 0, lastPos = nil, holdUntil = 0,
		holdFrom = nil, holdMax = 0, picked = false, ownerCar = nil, ended = false, ownerName = nil, ownerGone = false, endsAt = math.huge,
		chasersUntil = math.huge, chasersOut = false, holders = { [thief] = true },
	}
	chases[model], byId[chase.id] = chase, chase
	model:SetAttribute("ChaseId", chase.id)
	for _, other in chases do -- a chaser who steals a car is that chase's holder now, not a chaser elsewhere
		local part = other.parts[thief]
		if other ~= chase and part and part.role == "chaser" then
			other.parts[thief] = nil
			log(("#%d %s left (stole another car)"):format(other.id, thief.Name))
		end
	end
	log(("#%d started: %s stole %s %s"):format(chase.id, thief.Name, kind, carName(model)))
	if kind ~= "player" then
		begin(chase)
		markPlayers(chase, false)
		return
	end
	chase.ownerId = model:GetAttribute("OriginalOwnerUserId")
	local owner = ownerOf(chase)
	if owner then
		chase.parts[owner] = newPart("owner")
		chase.ownerName = owner.DisplayName
	else
		chase.ownerGone = true
	end
	setHP(chase, 0, cfg.StolenCarHP)
	chase.holdUntil = os.clock() + cfg.CutsceneTime
	chase.holdFrom = model.PrimaryPart and model.PrimaryPart.CFrame
	model:SetAttribute("ChaseHold", true)
	markPlayers(chase, false)
	local cars = {}
	for uuid, record in owner and spawnable(owner) or {} do
		table.insert(cars, { uuid = uuid, carId = record.ModelId })
	end
	local info = { chaseId = chase.id, car = model:GetAttribute("CarId"), cars = cars,
		endsAt = workspace:GetServerTimeNow() + cfg.CutsceneTime }
	Remotes.ChaseCutscene:FireClient(thief, info)
	if owner then
		Remotes.ChaseCutscene:FireClient(owner, info)
	end
end

-- ── Remotes ─────────────────────────────────────────────────────────────────

local function onPickChaseCar(player: Player, id: unknown, uuid: unknown)
	if not RateLimit.Allow(player, "PickChaseCar", 0.5) then
		return
	end
	local chase = typeof(id) == "number" and byId[id]
	if not chase or chase.phase ~= 0 or chase.picked or chase.ownerId ~= player.UserId or typeof(uuid) ~= "string" then
		log(("pick refused for %s"):format(player.Name))
		return
	end
	if not spawnable(player)[uuid :: string] then
		log(("pick refused for %s: not a spawnable car of theirs"):format(player.Name))
		return
	end
	pick(chase, uuid :: string, false)
end

local function onJoinChase(player: Player, id: unknown)
	if not RateLimit.Allow(player, "JoinChase", 0.5) then
		return
	end
	local chase = typeof(id) == "number" and byId[id]
	local problem
	if not chase or chase.phase < 1 or os.clock() > chase.joinUntil or chase.ownerId == player.UserId then
		problem = "This chase can't be joined any more."
	elseif chaseOf(player) then
		problem = "You're already in a chase."
	else
		local count = 0
		for _, part in chase.parts do
			count += if part.role == "chaser" then 1 else 0
		end
		local car = drivenCar(player)
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local primary = chase.model.PrimaryPart
		if count >= cfg.MaxChasers then
			problem = "This chase is full."
		elseif not car or car == chase.model then
			problem = "Get in a car to join the chase."
		elseif not root or not primary or ((root.Position - primary.Position) * FLAT).Magnitude > cfg.ZoneRadius then
			problem = "You're too far from the chase."
		end
	end
	if problem then
		notify(player, problem)
		log(("join refused for %s: %s"):format(player.Name, problem))
		return
	end
	chase = chase :: Chase
	chase.parts[player] = newPart("chaser")
	markPlayers(chase, false)
	notify(player, "You joined the chase!")
	ProgressService.Event(player, "chaseJoin")
	log(("#%d %s joined"):format(chase.id, player.Name))
end

-- Registered chasers may not break into the chased car (StealService asks).
local function canSteal(player: Player, model: Model): string?
	local chase = chases[model]
	local part = chase and chase.parts[player]
	if part and part.role == "chaser" then
		return "Chasers can't steal the chased car."
	end
	return nil
end

-- ── Hits (every Heartbeat, chase pairs only) ────────────────────────────────

local function topSpeed(model: Model): number
	local car = CarCatalog[model:GetAttribute("CarId")]
	return (car and car.TopSpeed or 210) / 1.008 * cfg.MaxPlausibleSpeedFactor -- km/h -> studs/s (1 stud = 0.28 m)
end

-- Closing speed of A (the hitter) toward B at frames[i]: the smaller of the reported velocities and the movement
-- measured over at least MEASURE_SPAN. nil when there's no sample, or A moves faster than it can (teleport, speed
-- hack), or B faster than both cars' top speeds together (a knocked car can pass its own top speed; too fast for
-- that only teleports).
-- Flat velocity of a car at frames[i], measured from its positions over at least MEASURE_SPAN (nil: no history).
local function measuredVel(model: Model, i: number): Vector3?
	local s = frames[i].cars[model]
	for j = i - 1, 1, -1 do
		local dt = frames[i].t - frames[j].t
		if dt >= MEASURE_SPAN then
			local p = frames[j].cars[model]
			return s and p and (s.pos - p.pos) * FLAT / dt or nil
		end
	end
	return nil
end

local function closingAt(a: Model, b: Model, i: number): number?
	local sa, sb = frames[i].cars[a], frames[i].cars[b]
	local va, vb = measuredVel(a, i), measuredVel(b, i)
	if not sa or not sb or not va or not vb or va.Magnitude > topSpeed(a) or vb.Magnitude > topSpeed(a) + topSpeed(b) then
		return nil
	end
	return math.min(CarImpact.Closing(sa.pos, sb.pos, sa.vel, sb.vel), CarImpact.Closing(sa.pos, sb.pos, va, vb))
end

-- Highest closing speed of A toward B over the last `window` s.
local function peakClosing(a: Model, b: Model, now: number, window: number): number
	local best = 0
	for i = #frames, 1, -1 do
		if now - frames[i].t > window then
			break
		end
		best = math.max(best, closingAt(a, b, i) or 0)
	end
	return best
end

-- If a car's reported speed changed by >= HitJumpSpeed within HitJumpSpan (a crash response on its driver's screen; a
-- hard swerve or drift changes it as much, but builds up evenly over many frames), the index of the frame from before that change: the oldest in HitJumpTime (the
-- server smooths a jump over a few frames, so newer ones are already part-way). One jump per car per 2 x HitJumpTime.
local jumps: { [Model]: { at: number, from: number } } = setmetatable({} :: any, { __mode = "k" })
-- DRIFT released: the way a car travels turns to its nose within a few frames, at the same speed. A knock doesn't do that.
local function isDriftExit(before: Sample, after: Sample): boolean
	local v0, v1 = before.vel * FLAT, after.vel * FLAT
	local n0, n1 = before.cf.LookVector * FLAT, after.cf.LookVector * FLAT
	if v0.Magnitude < 20 or v1.Magnitude < v0.Magnitude * 0.94 or v1.Magnitude > v0.Magnitude * 1.08 then
		return false
	end
	local slip0, slip1 = v0:Angle(n0), v1:Angle(n1)
	return slip0 < math.rad(75) and slip0 - slip1 > math.rad(2) and n0:Angle(n1) < math.rad(12)
end

local function jumpFrom(model: Model): number?
	local now = frames[#frames].t
	local jump = jumps[model]
	if not jump or now - jump.at > cfg.HitJumpTime * 2 then
		local latest, oldest, found = frames[#frames].cars[model], nil, false
		for i = #frames - 1, 1, -1 do
			local s = frames[i].cars[model]
			if now - frames[i].t > cfg.HitJumpTime then
				break
			elseif s and latest then
				oldest = i
				if now - frames[i].t <= cfg.HitJumpSpan or i == #frames - 1 then -- a slow server: at least one frame
					-- A swerve or drift pushes on evenly, a knock comes out of nothing: take off what the same time just before had
					local change, before = (latest.vel - s.vel) * FLAT, Vector3.zero
					for j = i - 1, 1, -1 do
						local p, span = frames[j].cars[model], frames[i].t - frames[j].t
						if p and span >= now - frames[i].t - 0.002 then
							before = (s.vel - p.vel) * FLAT * ((now - frames[i].t) / span)
							break
						end
					end
					found = found or math.min(change.Magnitude, (change - before).Magnitude) >= cfg.HitJumpSpeed and not isDriftExit(s, latest)
				end
			end
		end
		if not found or not oldest then
			return nil
		end
		jump = { at = now, from = frames[oldest].t }
		jumps[model] = jump
	end
	for i = #frames, 1, -1 do
		if frames[i].t == (jump :: any).from then
			return i
		end
	end
	return nil
end

-- A car's turn rate at frames[i] (rad/s about +Y, from its heading over at least MEASURE_SPAN).
local function turnRate(model: Model, i: number): number
	local s = frames[i].cars[model]
	for j = i - 1, 1, -1 do
		local dt = frames[i].t - frames[j].t
		local p = frames[j].cars[model]
		if dt >= MEASURE_SPAN then
			if not s or not p then
				return 0
			end
			local a, b = p.cf.LookVector * FLAT, s.cf.LookVector * FLAT
			return math.clamp(math.atan2(a:Cross(b).Y, a:Dot(b)) / dt, -cfg.HitMaxTurn, cfg.HitMaxTurn)
		end
	end
	return 0
end

local PROJECT_STEP = 1 / 60

-- Moves A and B on from frames[i] (before a jump) with their speed and turn rate for up to `horizon` s. Returns the
-- time until the hulls would overlap while closing at >= HitMinRelSpeed, or nil and why not. Speeds are the reported
-- ones, but never more than the measured movement (+10%) so a client can't report a lunge it didn't make.
local function wouldHit(a: Model, sizeA: Vector3, b: Model, sizeB: Vector3, i: number, horizon: number)
	: (number?, string)
	local sa, sb = frames[i].cars[a], frames[i].cars[b]
	local closing = closingAt(a, b, i)
	if not sa or not sb or not closing then
		return nil, "no data"
	elseif closing < cfg.HitMinRelSpeed then
		return nil, ("closing %.0f"):format(closing)
	end
	local function speed(s: Sample, model: Model): Vector3
		local v, m = s.vel * FLAT, measuredVel(model, i)
		local cap = m and m.Magnitude * 1.1 + 2 or 0
		return if v.Magnitude > cap then (if v.Magnitude > 0 then v.Unit * cap else v) else v
	end
	local va, vb = speed(sa, a), speed(sb, b)
	local wa, wb = turnRate(a, i), turnRate(b, i)
	local ca, cb = sa.cf, sb.cf
	local best, t = math.huge, 0
	while t < horizon do
		t += PROJECT_STEP
		local ra, rb = CFrame.Angles(0, wa * PROJECT_STEP, 0), CFrame.Angles(0, wb * PROJECT_STEP, 0)
		ca = CFrame.new(ca.Position + va * PROJECT_STEP) * ra * ca.Rotation
		cb = CFrame.new(cb.Position + vb * PROJECT_STEP) * rb * cb.Rotation
		va, vb = ra:VectorToWorldSpace(va), rb:VectorToWorldSpace(vb)
		local gap = CarImpact.GapAt(ca, sizeA, cb, sizeB)
		best = math.min(best, gap)
		if gap < 0 and CarImpact.Closing(ca.Position, cb.Position, va, vb) >= cfg.HitMinRelSpeed then
			return t, ""
		end
	end
	return nil, ("min gap %.2f in %.2f s, turn %.2f/%.2f rad/s"):format(best, horizon, wa, wb)
end

local function pingOf(player: Player?): number
	return if player and player.Parent == Players then player:GetNetworkPing() else 0
end

-- Checks a new jump of either car in this pair: the target's own (the rammer's client can't cause it), then the
-- rammer's (a short fixed window). Each jump is checked once per pair. Returns whether it counts, and what was
-- checked (for the hit log).
local function projectedHit(pr: any, part: Part): (boolean, string?)
	local horizon = math.min(cfg.HitProjectTime + (pingOf(pr.player) + pingOf(pr.driver)) * cfg.HitProjectPerPing,
		cfg.HitProjectMax)
	local notes = nil
	for _, side in { "target", "rammer" } do
		local i = jumpFrom(if side == "target" then pr.model else pr.car)
		local field = if side == "target" then "jumpT" else "selfJumpT"
		if i and frames[i].t ~= (part :: any)[field] then
			(part :: any)[field] = frames[i].t
			local t, why = wouldHit(pr.car, pr.hull.Size, pr.model, pr.target.Size, i,
				if side == "target" then horizon else math.min(horizon, cfg.HitProjectSelf))
			notes = (if notes then notes .. "; " else "") .. (if t then ("%s jumped, overlap in %.2f s"):format(side, t)
				else ("%s jumped, no: %s"):format(side, why))
			if t then
				return true, notes
			end
		end
	end
	return false, notes
end

-- ── Hit log (diagnostics for the known issue in PROGRESS.md: rams on moving cars often don't register) ──
-- One line per close approach in a chase or Hot contract (hulls within DIAG_RANGE studs with a peak closing speed
-- >= HitMinRelSpeed), written when they separate again: both speeds, the closest server gap, the peak closing speed,
-- each "would they have hit" check, and whether it counted and how (or the likely reason not). The last DIAG_KEEP stay in
-- memory, live servers too; the Studio dev panel's "Hit log" prints them. Read-only: changes no hit decision.
-- shortcut: an approach that ends because the pair goes away (chase over, driver out) is dropped unlogged; log those
-- too if the data needs them.
local DIAG_RANGE, DIAG_KEEP = 20, 50
ChaseService.HitLog = {} :: { string }
type Approach = { id: string, who: string, minGap: number, peak: number, va: number, vb: number, counted: boolean,
	why: string?, proj: string?, via: string? }
local approaches: { [Part]: Approach } = setmetatable({} :: any, { __mode = "k" })

local function flatSpeed(model: Model): number
	local s = frames[#frames].cars[model]
	return s and (s.vel * FLAT).Magnitude or 0
end

local function diagFinish(a: Approach)
	local why = if a.counted then "HIT via " .. (a.via or "?")
		elseif a.why then a.why
		elseif a.minGap > cfg.HitRange then "not counted: no touch, and no projected overlap"
		else "not counted: touched, but the closing speed was too low"
	table.insert(ChaseService.HitLog, ("%s %s by %s: hitter %.0f, target %.0f studs/s, min gap %.2f, peak closing %.1f, "
		.. "projection: %s -> %s"):format(os.date("!%H:%M:%S"), a.id, a.who, a.va, a.vb, a.minGap, a.peak,
		a.proj or "no jump", why))
	if #ChaseService.HitLog > DIAG_KEEP then
		table.remove(ChaseService.HitLog, 1)
	end
end

local function diagUpdate(pr: any, part: Part, gap: number, now: number)
	local a = approaches[part]
	if gap > DIAG_RANGE then
		if a then
			approaches[part] = nil
			diagFinish(a)
		end
		return
	end
	local peak = peakClosing(pr.car, pr.model, now, cfg.HitWindow)
	if not a then
		if peak < cfg.HitMinRelSpeed then
			return
		end
		a = { id = pr.id, who = pr.player.Name, minGap = math.huge, peak = 0, va = 0, vb = 0, counted = false }
		approaches[part] = a
	end
	local ap = a :: Approach
	ap.minGap, ap.peak = math.min(ap.minGap, gap), math.max(ap.peak, peak)
	ap.va, ap.vb = math.max(ap.va, flatSpeed(pr.car)), math.max(ap.vb, flatSpeed(pr.model))
end

-- Prints the hit log to the output (Studio dev panel "Hit log").
function ChaseService.PrintHitLog()
	print(("[HitLog] %d approaches (newest last):"):format(#ChaseService.HitLog))
	for _, line in ChaseService.HitLog do
		print("[HitLog] " .. line)
	end
end

local function pairLeft(earner: number, holder: number): (string, number)
	local key = earner .. ":" .. holder
	local list = pairPaid[key] or {}
	pairPaid[key] = list
	local now, sum = os.clock(), 0
	for i = #list, 1, -1 do
		if now - list[i].t > cfg.PairRewardWindow then
			table.remove(list, i)
		else
			sum += list[i].amount
		end
	end
	return key, cfg.PairRewardCap - sum
end

local function payTo(player: Player, holderId: number, want: number): number
	local key, left = pairLeft(player.UserId, holderId)
	local amount = math.min(want, left)
	if amount <= 0 or not DataService.AddCash(player, amount) then
		return 0
	end
	table.insert(pairPaid[key], { t = os.clock(), amount = amount })
	return amount
end

-- Hit cash, paid now (design: instant). Returns what the hitter got, the owner's share and why nothing was paid.
local function pay(chase: Chase, hitter: Player, part: Part): (number, number, string)
	local holder = holderOf(chase)
	if part.role ~= "chaser" or not holder or holder == hitter then
		return 0, 0, "not a chaser"
	elseif chase.travelled < cfg.MinRewardDistance then
		return 0, 0, ("car travelled %d < %d"):format(chase.travelled, cfg.MinRewardDistance)
	end
	local paid = payTo(hitter, holder.UserId, math.min(cfg.HitReward, cfg.MaxRewardPerChase - part.earned))
	part.earned += paid
	if paid <= 0 then
		return 0, 0, "cap reached"
	end
	local owner = ownerOf(chase)
	local ownerPart = owner and chase.parts[owner]
	local share = 0
	if owner and ownerPart then
		share = payTo(owner, holder.UserId,
			math.min(math.floor(paid * cfg.OwnerHitShare), cfg.OwnerShareCap - ownerPart.earned))
		ownerPart.earned += share
	end
	return paid, share, ""
end

-- The participant with the most hits in this phase (ties: who hit last), still in the game.
local function topHitter(chase: Chase, field: string): (Player?, Part?)
	local best, bestPart = nil, nil
	for p, part in chase.parts do
		local n = (part :: any)[field]
		if p.Parent == Players and n > 0 and (not bestPart or n > (bestPart :: any)[field]
			or (n == (bestPart :: any)[field] and part.lastHit > bestPart.lastHit)) then
			best, bestPart = p, part
		end
	end
	return best, bestPart
end

local function hit(chase: Chase, hitter: Player, part: Part, peak: number, gap: number)
	part.lastHit = os.clock()
	if chase.phase == 1 then
		part.hits += 1
	else
		part.hits2 += 1
	end
	setHP(chase, chase.phase, math.max(0, chase.hp - cfg.DamagePerHit))
	local paid, share, why = pay(chase, hitter, part)
	ProgressService.Event(hitter, "chaseHit")
	if paid > 0 then
		ProgressService.Event(hitter, "income", { amount = paid })
	end
	if share > 0 then
		ProgressService.Event(ownerOf(chase), "income", { amount = share })
	end
	log(("#%d HIT by %s (%s): peak %.1f gap %.2f -> HP %d, paid $%d + owner $%d %s"):format(chase.id, hitter.Name,
		part.role, peak, gap, chase.hp, paid, share, why))
	for _, p in everyone(chase) do
		Remotes.ChaseHit:FireClient(p, { chaseId = chase.id, hitter = hitter.DisplayName, hp = chase.hp,
			phase = chase.phase, paid = if p == hitter then paid elseif chase.parts[p] and chase.parts[p].role == "owner"
				then share else 0 })
	end

	if chase.phase == 2 and part.role == "owner" and part.hits2 >= cfg.OwnerHitsToRecover then
		recover(chase, ("owner reached %d phase-2 hits"):format(part.hits2))
		return
	elseif chase.hp > 0 then
		return
	end
	local top, topPart = topHitter(chase, if chase.phase == 1 then "hits" else "hits2")
	if not top or not topPart then
		return
	end
	ProgressService.Event(top, "topRammer")
	if topPart.role == "owner" then
		recover(chase, "owner had the most hits at HP 0")
	elseif chase.phase == 2 then
		chase.parts[top] = nil
		chase.holders[top] = true
		StealService.Handover(chase.model, top)
		award(chase, top, "chaser takes")
	else
		local text = if ownerOf(chase) then ("%s took the car — owner's last chance!"):format(top.DisplayName)
			else ("%s took the car — last chance to grab it!"):format(top.DisplayName)
		tell(chase, text) -- before the handover, so the thief who loses it hears it too
		local thief = holderOf(chase)
		chase.parts[top] = nil -- the new holder; never earns
		chase.holders[top] = true
		StealService.Handover(chase.model, top)
		setHP(chase, 2, cfg.Phase2HP)
		chase.endsAt = os.clock() + cfg.Phase2Duration -- the holder's store lock started in Handover just now
		markPlayers(chase, false)
		log(("#%d phase 2: %s took it from %s"):format(chase.id, top.Name, thief and thief.Name or "?"))
	end
end

local function heartbeat()
	local now = os.clock()
	local frame = { t = now, cars = {} }
	local pairs_ = {}
	for model, chase in chases do
		if chase.phase == 0 then
			hold(chase, true)
			if now >= chase.holdUntil then
				local best, bestValue = nil, -1
				local owner = ownerOf(chase)
				for uuid, record in owner and spawnable(owner) or {} do
					if (record.BaseValue or 0) > bestValue then
						best, bestValue = uuid, record.BaseValue or 0
					end
				end
				pick(chase, best, true)
			end
			continue
		end
		local hull = model:FindFirstChild("CarHull") :: BasePart?
		if not hull or not model.PrimaryPart then
			continue
		end
		frame.cars[model] = { pos = hull.Position, vel = model.PrimaryPart.AssemblyLinearVelocity, cf = hull.CFrame }
		local holder = holderOf(chase)
		for p, part in chase.parts do
			local car = p ~= holder and p.Parent == Players and drivenCar(p)
			local other = car and car:FindFirstChild("CarHull") :: BasePart?
			if car and other and car ~= model and car.PrimaryPart then
				frame.cars[car] = { pos = other.Position, vel = car.PrimaryPart.AssemblyLinearVelocity, cf = other.CFrame }
				table.insert(pairs_, { chase = chase, model = model, id = "#" .. chase.id, player = p, part = part, car = car,
					hull = other, target = hull, driver = holder })
			elseif part.touching then
				part.touching, part.scored = false, false
			end
		end
	end
	for model, t in ChaseService.Targets do
		local hull = model:FindFirstChild("CarHull") :: BasePart?
		if not hull or not model.PrimaryPart then
			continue
		end
		frame.cars[model] = { pos = hull.Position, vel = model.PrimaryPart.AssemblyLinearVelocity, cf = hull.CFrame }
		for _, p in Players:GetPlayers() do
			local car = p ~= t.driver and drivenCar(p)
			local other = car and car:FindFirstChild("CarHull") :: BasePart?
			local part = t.parts[p]
			if car and other and car ~= model and car.PrimaryPart then
				if not part then
					part = newPart("chaser")
					t.parts[p] = part
				end
				frame.cars[car] = { pos = other.Position, vel = car.PrimaryPart.AssemblyLinearVelocity, cf = other.CFrame }
				table.insert(pairs_, { hot = t, model = model, id = "contract", player = p, part = part, car = car,
					hull = other, target = hull, driver = t.driver })
			elseif part and part.touching then
				part.touching, part.scored = false, false
			end
		end
	end
	table.insert(frames, frame)
	while frames[1] and now - frames[1].t > cfg.HitWindow + 0.2 do
		table.remove(frames, 1)
	end

	for _, pr in pairs_ do
		local chase, part = pr.chase, pr.part
		if chase and chase.ended then
			continue
		end
		local gap = CarImpact.Gap(pr.hull, pr.target)
		-- A hit: a knock on either driver's screen where the cars would have met (projectedHit; each screen reacts
		-- early by its lag, so the server often never sees them touch), or the hulls touching on the server.
		diagUpdate(pr, part, gap, now)
		local projected, note = false, nil
		if not part.scored then
			projected, note = projectedHit(pr, part)
		end
		local approach = approaches[part]
		if approach and note then
			approach.proj = (if approach.proj then approach.proj .. "; " else "") .. note
		end
		local via = if projected then "projection" else "touch"
		local near = projected or gap <= cfg.HitRange
		if not projected and gap > cfg.HitRange + 1 then
			if part.touching and not part.scored then
				log(("%s contact by %s, no hit: min gap %.2f, peak %.1f"):format(pr.id, pr.player.Name,
					part.minGap, part.peak))
			end
			part.touching, part.scored, part.minGap, part.peak = false, false, math.huge, 0
			continue
		elseif not near then
			continue
		end
		part.touching = true
		part.minGap = math.min(part.minGap, gap)
		if part.scored then
			continue
		end
		local peak = peakClosing(pr.car, pr.model, now, cfg.HitWindow)
		part.peak = math.max(part.peak, peak)
		if peak < cfg.HitMinRelSpeed and not projected then
			continue -- a push; it may still become a hit while touching
		end
		part.scored = true
		if now - part.lastHit < cfg.HitCooldown then
			log(("%s contact by %s, no hit: cooldown (peak %.1f)"):format(pr.id, pr.player.Name, peak))
			if approach and not approach.counted then
				approach.why = "not counted: HitCooldown"
			end
			continue
		end
		if approach then
			approach.counted, approach.via = true, via
		end
		if chase then
			hit(chase, pr.player, part, peak, gap)
		else
			part.hits += 1
			part.lastHit = now
			log(("contract HIT by %s: peak %.1f gap %.2f"):format(pr.player.Name, peak, gap))
			pr.hot.onHit(pr.player, part)
		end
	end
end

-- ── ChaseUpdate: participants and players in the zone (map markers, ring, HUD) ──

local function flatPos(player: Player?): { number }?
	local root = player and player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root and { math.floor(root.Position.X + 0.5), math.floor(root.Position.Z + 0.5) } or nil
end

local function sendUpdate(chase: Chase, now: number)
	local primary = chase.model.PrimaryPart
	if not primary then
		return
	end
	local holder = holderOf(chase)
	local owner = ownerOf(chase)
	local chasers = {}
	for p, part in chase.parts do
		local pos = part.role == "chaser" and p.Parent == Players and flatPos(p)
		if pos then
			table.insert(chasers, pos)
		end
	end
	local info = { chaseId = chase.id, x = math.floor(primary.Position.X + 0.5), z = math.floor(primary.Position.Z + 0.5),
		hp = chase.hp, maxHp = if chase.phase == 2 then cfg.Phase2HP else cfg.StolenCarHP, phase = chase.phase,
		timeLeft = 0, deliver = false, ownerOnly = chase.chasersOut,
		holder = holder and holder.DisplayName or "?", carName = carName(chase.model), radius = cfg.ZoneRadius,
		chasers = chasers, owner = flatPos(owner), role = nil :: string? }
	for _, p in Players:GetPlayers() do
		local part = chase.parts[p]
		local role = if p == holder then "holder" elseif part then part.role else nil
		local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if role or (root and ((root.Position - primary.Position) * FLAT).Magnitude <= cfg.ZoneRadius) then
			info.role = role
			-- Chasers see their own time; the thief of a player car sees the delivery deadline.
			local ends = if role == "chaser" and chase.phase == 1 then math.min(chase.chasersUntil, chase.endsAt) else chase.endsAt
			info.timeLeft = math.max(0, math.ceil(ends - now))
			info.deliver = role == "holder" and chase.kind == "player"
			Remotes.ChaseUpdate:FireClient(p, info)
		end
	end
end

-- Super/Hyper player cars after MaxDuration: the chasers are out; the owner chases on until the delivery deadline.
local function dropChasers(chase: Chase)
	chase.chasersOut = true
	for p, part in chase.parts do
		if part.role == "chaser" then
			chase.parts[p] = nil
			if p.Parent == Players then
				Remotes.ChaseEnded:FireClient(p, { chaseId = chase.id, outcome = "chasers out",
					text = "Time's up for chasers — only the owner chases now" })
			end
		end
	end
	markPlayers(chase, false)
	local owner = ownerOf(chase)
	tell(chase, if owner then ("Chasers are out — only %s chases now"):format(owner.DisplayName) else "Chasers are out")
	log(("#%d chasers out after %ds, owner-only until the deadline"):format(chase.id, cfg.MaxDuration))
end

-- ── 10 Hz: ends, owner leaving, timeout, distance, invites ─────────────────

local nextUpdate = 0

local function update()
	local now = os.clock()
	local sendNow = now >= nextUpdate
	if sendNow then
		nextUpdate = now + 1 / cfg.UpdateRate
	end
	for model, chase in chases do
		local holder = holderOf(chase)
		if not model.Parent then
			-- StealService removed it: the holder left, or left the car for AbandonTime.
			local left = holder == nil
			finish(chase, if left then "holder left" else "abandoned",
				if chase.kind == "player" then "The car went back to its owner — chase over"
					else "The car is gone — chase over")
			continue
		elseif model:GetAttribute("State") ~= "Hot" then
			if chase.ownerId and model:GetAttribute("OwnerUserId") == chase.ownerId then
				finish(chase, "owner recovers", "Owner recovered the car") -- Take back
			elseif chase.phase == 2 then
				finish(chase, "chaser takes", ("%s got the car — chase over"):format(holder and holder.DisplayName or "?"))
			else
				finish(chase, "thief keeps", "Thief escaped")
			end
			continue
		end
		if chase.ownerId and not chase.ownerGone and not Players:GetPlayerByUserId(chase.ownerId) then
			chase.ownerGone = true -- the chase goes on; their part is dropped below
			tell(chase, ("%s left — the chase goes on"):format(chase.ownerName or "The owner"))
			log(("#%d owner %s left, chase goes on"):format(chase.id, chase.ownerName or "?"))
		end
		if chase.phase == 0 then
			continue
		-- Phase 2's timer ends with the holder's store lock: 0.5 s more lets DealershipService (5 Hz) take a delivery
		-- made right at the end, and a delivery in progress (Storing, yields on DataStores) is never timed out.
		elseif now >= chase.endsAt + (if chase.phase == 2 then 0.5 else 0) and not model:GetAttribute("Storing") then
			if chase.kind == "player" then
				finish(chase, "timeout", "Time's up — the car went back to its owner")
				StealService.ReturnCar(model)
			else -- a spawn car never times out: the chase is over and the thief keeps it until they deliver it
				finish(chase, "thief keeps", ("Chase over — %s keeps the car (deliver it any time)"):format(
					holder and holder.DisplayName or "the thief"))
			end
			continue
		elseif chase.phase == 1 and not chase.chasersOut and now >= chase.chasersUntil then
			dropChasers(chase)
		end

		local primary = model.PrimaryPart
		if primary and chase.lastPos then
			-- Only real driving counts toward MinRewardDistance: a jump faster than the car can go is ignored.
			local step = ((primary.Position - chase.lastPos) * FLAT).Magnitude
			if step <= topSpeed(model) * 0.2 then
				chase.travelled += step
			end
			chase.lastPos = primary.Position
		end
		for p in chase.parts do
			if p.Parent ~= Players then
				chase.parts[p] = nil
			end
		end
		markPlayers(chase, false)
		if sendNow then
			sendUpdate(chase, now)
		end
		if primary and now < chase.joinUntil then
			for _, p in Players:GetPlayers() do
				local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if not chase.invited[p] and root and p ~= holder and p.UserId ~= chase.ownerId and not chase.parts[p] and not chaseOf(p)
					and ((root.Position - primary.Position) * FLAT).Magnitude <= cfg.ZoneRadius then
					chase.invited[p] = true
					Remotes.ChaseInvite:FireClient(p, { chaseId = chase.id, carName = carName(model),
						rarity = model:GetAttribute("Rarity"),
						joinUntil = workspace:GetServerTimeNow() + chase.joinUntil - now })
					notify(p, ("A chase for a %s started nearby!"):format(carName(model)))
				end
			end
		end
	end
end

-- Playtest evals: the live chase objects.
function ChaseService.GetChases(): { [Model]: Chase }
	return chases
end

function ChaseService.Init()
	StealService.OnSteal = ChaseService.OnSteal
	StealService.CanSteal = canSteal
	Remotes.PickChaseCar.OnServerEvent:Connect(onPickChaseCar)
	Remotes.JoinChase.OnServerEvent:Connect(onJoinChase)
end

function ChaseService.Start()
	RunService.Heartbeat:Connect(heartbeat)
	while true do
		task.wait(0.1)
		update()
	end
end

return ChaseService
