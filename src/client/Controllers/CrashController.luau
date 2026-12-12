-- Car-vs-car crashes between two driven cars (Phase 4 playtest). Each driven car is simulated by its own driver, so
-- on your screen the other car is a copy that arrives a little late and can't be pushed: the engine's answer was
-- lag-dependent (a head-on swapped the cars' speeds or slid one through the other; a T-bone stopped the striker
-- dead and left the other car unmoved). So on your screen your hull ignores other driven cars' hulls (local
-- collision groups CarHullMine / CarHullDriven, VehicleService) and this works the crash out instead, for your own
-- car only: from the frame before the hulls meet (this frame's closing movement is predicted) and while they touch,
-- your car's speed along the hit becomes the two-car result (CarImpact.Response: CarCatalog weights, speeds from
-- just before the contact). The other driver's screen does the
-- same for their car with the same numbers, so both agree. On the hit your car is moved the last bit to meet the
-- other bumper, and if it still sinks into the car you see (lag) it backs out by its share (Config.Crash.MaxSnap).
--   Above CarImpact.GentleSpeed: Config.Crash.Restitution, a yaw spin above HardSpeed, sound, camera shake, sparks.
--   Below it: restitution 0, nothing else (a gentle nudge stays a nudge, and you can't drive through a car).
-- Flat and capped (MaxKnock), and only ever away from the other car, so it can't launch anything. The server
-- doesn't check it (cosmetic physics on your own car). Parked cars near you are simulated by you
-- (VehicleService), so the engine handles them; a hit on one gets the feedback only.
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local CarImpact = require(ReplicatedStorage.Shared.CarImpact)
local Config = require(ReplicatedStorage.Shared.Config)
local Settings = require(script.Parent.Parent.Settings)

local player = Players.LocalPlayer
local CrashController = {}
CrashController.Log = {} :: { string } -- test hook: the last hits on this client (playtest measurements)

local function log(text: string)
	table.insert(CrashController.Log, ("%.2f %s"):format(os.clock(), text))
	if #CrashController.Log > 10 then
		table.remove(CrashController.Log, 1)
	end
end

type Sample = { pos: Vector3, vel: Vector3 }
-- Each car's hull over the last two Heartbeats: a new contact uses the older one (speeds from before the contact).
local samples: { [Model]: { new: Sample, old: Sample } } = {}
-- In contact last frame: the hit direction (you -> other) fixed when the contact began, so a deep overlap can't
-- flip it and push you through the other car.
local touching: { [Model]: Vector3 } = {}
local lastHit: { [Model]: number } = {} -- feedback cooldown
local myCar: Model? = nil
-- Loaded at start: a Sound made on the hit was still loading and the first crash was silent (playtest), and loading
-- on the first hit can stall that frame right when the crash is worked out.
local crashSound: Sound? = nil
local sparkEmitter: ParticleEmitter? = nil

local function carOf(part: Instance): Model?
	local cars = workspace:FindFirstChild("Cars")
	local node: Instance? = part
	while node and node.Parent ~= cars do
		node = node.Parent
	end
	return node :: Model?
end

local function drivenCar(): Model?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	return seat and seat:IsA("VehicleSeat") and carOf(seat) or nil
end

local function isDriven(car: Model): boolean
	local seat = car:FindFirstChildWhichIsA("VehicleSeat", true)
	return seat ~= nil and seat.Occupant ~= nil
end

local FLAT = Vector3.new(1, 0, 1)

-- How deep my hull sinks into another hull at bFrame, flat (X/Z), separating-axis test: > 0 overlap, < 0 the gap
-- (-inf when one is above the other).
local function depth(a: BasePart, b: BasePart, bFrame: CFrame): number
	if math.abs(a.Position.Y - bFrame.Y) > (a.Size.Y + b.Size.Y) / 2 then
		return -math.huge
	end
	local d = (bFrame.Position - a.Position) * FLAT
	local function radius(frame: CFrame, size: Vector3, axis: Vector3): number
		return math.abs(frame.RightVector:Dot(axis)) * size.X / 2 + math.abs(frame.LookVector:Dot(axis)) * size.Z / 2
	end
	local least = math.huge
	for _, axis in { a.CFrame.RightVector, a.CFrame.LookVector, bFrame.RightVector, bFrame.LookVector } do
		axis = (axis * FLAT).Unit
		least = math.min(least, radius(a.CFrame, a.Size, axis) + radius(bFrame, b.Size, axis) - math.abs(d:Dot(axis)))
	end
	return least
end

-- Moves the whole car (body and wheels, every assembly) by a flat offset.
local function shift(car: Model, offset: Vector3)
	for _, part in car:GetDescendants() do
		if part:IsA("BasePart") and part.AssemblyRootPart == part and not part.Anchored then
			part.CFrame += offset
		end
	end
end

-- Where another driver's car really is now: your screen shows it about one replication delay late (both pings plus
-- the interpolation buffer), so move its copy forward along its velocity by that much before testing the overlap.
local function replicationDelay(): number
	return math.min(player:GetNetworkPing() * 2 + Config.Crash.Lookahead, 0.5)
end

local function presentFrame(hull: BasePart): CFrame
	return hull.CFrame + hull.AssemblyLinearVelocity * Vector3.new(1, 0, 1) * replicationDelay()
end

-- Closest point of a hull box to a world point.
local function closestOnBox(box: BasePart, point: Vector3): Vector3
	local p = box.CFrame:PointToObjectSpace(point)
	local h = box.Size / 2
	return box.CFrame:PointToWorldSpace(Vector3.new(math.clamp(p.X, -h.X, h.X), math.clamp(p.Y, -h.Y, h.Y),
		math.clamp(p.Z, -h.Z, h.Z)))
end

local function shake(amount: number)
	if not Settings.Get("CrashShake") then
		return
	end
	local camera = workspace.CurrentCamera
	local start = os.clock()
	local name = "CrashShake" .. start
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 1, function()
		local left = 1 - (os.clock() - start) / Config.Crash.ShakeTime
		if left <= 0 then
			RunService:UnbindFromRenderStep(name)
			return
		end
		local a = amount * left
		camera.CFrame *= CFrame.new((math.random() - 0.5) * a, (math.random() - 0.5) * a, 0)
			* CFrame.Angles(0, 0, math.rad((math.random() - 0.5) * a * 4))
	end)
end

local function sparks(at: Vector3, closing: number)
	local attachment = Instance.new("Attachment")
	attachment.WorldPosition = at
	attachment.Parent = workspace.Terrain
	if not Settings.Get("LowEffects") then
		local emitter = (sparkEmitter :: ParticleEmitter):Clone()
		emitter.Parent = attachment
		emitter:Emit(math.clamp(math.floor(closing / 2), 10, 50))
	end
	if crashSound then
		local sound = crashSound:Clone()
		sound.Volume = math.clamp(closing / 60, 0.3, 1)
		sound.Parent = attachment
		sound:Play()
	end
	Debris:AddItem(attachment, 3)
end

-- Sound, shake and sparks once per hit above GentleSpeed (any car, parked too). Returns the contact point.
local function feedback(myHull: BasePart, otherHull: BasePart, other: Model, closing: number): Vector3?
	if closing < CarImpact.GentleSpeed or os.clock() - (lastHit[other] or 0) < Config.Crash.Cooldown then
		return nil
	end
	lastHit[other] = os.clock()
	local contact = (closestOnBox(myHull, otherHull.Position) + closestOnBox(otherHull, myHull.Position)) / 2
	sparks(contact, closing)
	shake(math.min(Config.Crash.MaxShake, (closing - CarImpact.GentleSpeed) * Config.Crash.ShakePerSpeed))
	return contact
end

-- One frame of contact with another driven car: set your speed along the hit to the two-car result.
local function respond(mine: Model, myHull: BasePart, other: Model, otherHull: BasePart, isNew: boolean)
	local cfg = Config.Crash
	local primary = mine.PrimaryPart :: BasePart
	-- A new contact uses the speeds from before it; an ongoing push uses the current ones.
	local a = if isNew then samples[mine].old else { pos = myHull.Position, vel = myHull.AssemblyLinearVelocity }
	local b = if isNew then samples[other].old
		else { pos = otherHull.Position, vel = otherHull.AssemblyLinearVelocity }
	local n = touching[other]
	local closing = (a.vel - b.vel):Dot(n)
	local hard = isNew and closing >= CarImpact.GentleSpeed
	local target = CarImpact.Response(a.vel:Dot(n), b.vel:Dot(n), mine:GetAttribute("TuneWeight") or 1,
		other:GetAttribute("TuneWeight") or 1, if hard then cfg.Restitution else 0)
	local now = primary.AssemblyLinearVelocity:Dot(n)
	if not isNew and now < 0 then
		-- Already moving away: an ongoing push never speeds you up, or one screen's early guess could drag your car
		-- along with a car that, on its own driver's screen, never reached you.
		return
	end
	local dv = math.clamp(target - now, -cfg.MaxKnock, 0) -- only ever away from the other car
	if dv < 0 then
		-- Every assembly of the car (body and wheels) gets the same change, flat, so the car moves as one.
		for _, part in mine:GetDescendants() do
			if part:IsA("BasePart") and part.AssemblyRootPart == part and not part.Anchored then
				part.AssemblyLinearVelocity += n * dv
			end
		end
		-- Wheels keep spinning at the old speed and their grip would drive the car back up to it (it crept into
		-- the other car again), so set each wheel's spin to roll at its new speed.
		local wheels = mine:FindFirstChild("Wheels")
		for _, wheel in if wheels then wheels:GetChildren() else {} do
			if wheel:IsA("BasePart") then
				local axle = wheel.CFrame.RightVector
				local spin = wheel.AssemblyAngularVelocity
				wheel.AssemblyAngularVelocity = spin - axle * spin:Dot(axle)
					+ axle * wheel.AssemblyLinearVelocity:Dot(axle:Cross(Vector3.yAxis)) / (wheel.Size.Y / 2)
			end
		end
	end
	if not isNew then
		return
	end
	log(("hit closing=%.1f before %.1f now %.1f target %.1f change %.1f"):format(closing, a.vel:Dot(n), now, target, dv))
	local contact = hard and feedback(myHull, otherHull, other, closing)
	if contact and closing >= cfg.HardSpeed then
		local r = (contact - primary.Position) * Vector3.new(1, 0, 1)
		local lever = math.clamp(r:Cross(-n).Y / (myHull.Size.Z / 2), -1, 1) -- off-centre hits turn you
		primary.AssemblyAngularVelocity += Vector3.new(0, math.min(cfg.MaxSpin, (closing - cfg.HardSpeed)
			* cfg.SpinPerSpeed) * lever, 0)
	end
end

local function setHullGroup(car: Model, group: string)
	local hull = car:FindFirstChild("CarHull") :: BasePart?
	if hull and hull.CollisionGroup ~= group then
		hull.CollisionGroup = group
	end
end

local function step(dt: number)
	local cars = workspace:FindFirstChild("Cars")
	local mine = drivenCar()
	if myCar and myCar ~= mine and myCar.Parent then
		setHullGroup(myCar, "CarHull")
	end
	myCar = mine
	if not cars then
		return
	end
	local myHull = mine and mine:FindFirstChild("CarHull") :: BasePart?
	if mine then
		setHullGroup(mine, "CarHullMine")
	end
	for _, car in cars:GetChildren() do
		if car ~= mine then
			setHullGroup(car, if mine and isDriven(car) then "CarHullDriven" else "CarHull")
		end
	end

	if mine and myHull then
		for _, car in cars:GetChildren() do
			local hull = car:FindFirstChild("CarHull") :: BasePart?
			if car == mine or not hull then
				continue
			end
			if (hull.Position - myHull.Position).Magnitude > 60 then
				touching[car] = nil
				continue
			end
			local driven = isDriven(car)
			local guess = if driven then presentFrame(hull) else hull.CFrame
			-- The hit direction from the shown copy, not the guess: after a slow frame the guess can already be past
			-- your car's middle, which flipped it (playtest: one car didn't respond and was pushed the wrong way).
			local toward = ((hull.Position - myHull.Position) * FLAT).Unit
			local closing = (myHull.AssemblyLinearVelocity - hull.AssemblyLinearVelocity):Dot(toward)
			-- Respond the frame before the bumpers meet, not the frame after they sank in: the gap closes by
			-- closing x frame time before the next check (at 15 fps a head-on closes 7 studs a frame).
			local gap = -depth(myHull, hull, guess)
			-- An ongoing contact also holds on the shown (late) copy: a car knocked sideways loses that speed to its
			-- tyres faster than its copy shows, so the guess alone let you slide into it.
			local shown = depth(myHull, hull, hull.CFrame)
			local inContact = gap < math.max(closing, 0) * dt + Config.Crash.ContactMargin
				or (touching[car] ~= nil and shown > -Config.Crash.ContactMargin)
			if inContact then
				local isNew = not touching[car] and samples[car] ~= nil and samples[mine] ~= nil
				touching[car] = touching[car] or toward
				if driven then
					local n = touching[car]
					local mA, mB = mine:GetAttribute("TuneWeight") or 1, car:GetAttribute("TuneWeight") or 1
					if isNew and gap > 0 and closing > 0 then
						-- Meet bumper to bumper: move on by your own speed over the time left until contact (both
						-- screens use the same gap and closing speed, so the two moves add up to the gap).
						local mySpeed = math.max(myHull.AssemblyLinearVelocity:Dot(n), 0)
						shift(mine, n * math.min(mySpeed * gap / closing, Config.Crash.MaxSnap))
					elseif shown > 0 then
						-- Still sunk into the car you see (lag, a bad guess): back out by your share of the overlap
						-- (heavier moves less; the other driver backs out their share), flat and capped.
						shift(mine, -n * math.min(shown * mB / (mA + mB), Config.Crash.MaxSnap))
					end
					-- Right after a hard hit your screen still shows the other car's old speed (lag) until its
					-- own response arrives; pushing against that would undo the crash, so wait that long (no longer:
					-- a driver still on the throttle would drive into the other car meanwhile).
					local settling = os.clock() - (lastHit[car] or 0) < replicationDelay() + 0.05
					if isNew or not settling then
						respond(mine, myHull, car, hull, isNew)
					end
				elseif isNew then -- a parked car: the engine does the physics, you get the feedback
					local a, b = samples[mine].old, samples[car].old
					feedback(myHull, hull, car, CarImpact.Closing(a.pos, b.pos, a.vel, b.vel))
				end
			else
				touching[car] = nil
			end
		end
	end

	-- New samples last, so a contact this frame used the ones from before it.
	for car in samples do
		if not car.Parent or not mine then
			samples[car] = nil
		end
	end
	for car in touching do
		if not car.Parent or not mine then
			touching[car] = nil
		end
	end
	for car in lastHit do
		if not car.Parent then
			lastHit[car] = nil
		end
	end
	if mine and myHull then
		for _, car in cars:GetChildren() do
			local hull = car:FindFirstChild("CarHull") :: BasePart?
			if hull and (hull.Position - myHull.Position).Magnitude < 150 then
				local s = { pos = hull.Position, vel = hull.AssemblyLinearVelocity }
				local h = samples[car]
				samples[car] = { new = s, old = if h then h.new else s }
			end
		end
	end
end

function CrashController.Start()
	local emitter = Instance.new("ParticleEmitter")
	emitter.Texture = "rbxasset://textures/particles/sparkles_main.dds" -- built into Roblox, no asset upload
	emitter.Color = ColorSequence.new(Color3.fromRGB(255, 230, 120), Color3.fromRGB(255, 120, 20))
	emitter.LightEmission = 1
	emitter.Size = NumberSequence.new(0.5, 0)
	emitter.Lifetime = NumberRange.new(0.2, 0.5)
	emitter.Speed = NumberRange.new(20, 40)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.Acceleration = Vector3.new(0, -60, 0)
	emitter.Drag = 3
	emitter.Enabled = false
	sparkEmitter = emitter
	task.spawn(ContentProvider.PreloadAsync, ContentProvider, { emitter })
	if Config.Sounds.Crash ~= "" then
		local sound = Instance.new("Sound")
		sound.Name = "CrashSound"
		sound.SoundId = Config.Sounds.Crash
		sound.Parent = game:GetService("SoundService") -- loads only in the game tree
		crashSound = sound
		task.spawn(ContentProvider.PreloadAsync, ContentProvider, { sound })
	end
	RunService.Heartbeat:Connect(step)
end

return CrashController
