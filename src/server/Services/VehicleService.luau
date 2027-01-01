-- Spawns/despawns cars from ReplicatedStorage.CarModels and tags them with ownership attributes.
-- Replace rule: each player has one active safe car. A Hot or in-chase car is never despawned by a new spawn.
local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarStats = require(ReplicatedStorage.Shared.CarStats)
local CarLook = require(ReplicatedStorage.Shared.CarLook)
local DataService = require(script.Parent.DataService)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)

local VehicleService = {}

local activeCars: { [Player]: Model } = {}
local carsFolder: Folder
local flipCooldown: { [Player]: number } = {}

-- Collision groups (playtest, Phase 4 feedback): cars hit each other only with their flat CarHull box, so a bumper
-- or a round tyre can't ride up another car and launch it. The visible parts (CarBody) still collide with the world
-- and with characters; the hull also blocks characters, so they can't climb the body like stairs.
-- CarHullMine / CarHullDriven are set on each client only (CrashController): your own hull and other players' driven
-- hulls don't collide on your screen, because CrashController works that crash out instead (each car is simulated
-- by its own driver, so the engine's answer there is lag-dependent). Both still hit parked cars and characters.
-- CharactersSeated: a driver's own body touches no car part, or another car's hull would hit the driver's copy on
-- that screen and get the lag-dependent engine answer anyway.
local function setupCollisionGroups()
	local hulls = { "CarHull", "CarHullMine", "CarHullDriven" }
	for _, name in { "CarBody", "Characters", "CharactersSeated", "CarDoor", "CarBumper", table.unpack(hulls) } do
		if not PhysicsService:IsCollisionGroupRegistered(name) then
			PhysicsService:RegisterCollisionGroup(name)
		end
	end
	PhysicsService:CollisionGroupSetCollidable("CarBody", "CarBody", false)
	PhysicsService:CollisionGroupSetCollidable("CharactersSeated", "CarBody", false)
	for _, hull in hulls do
		PhysicsService:CollisionGroupSetCollidable(hull, "CarBody", false)
		PhysicsService:CollisionGroupSetCollidable(hull, "Default", false)
		PhysicsService:CollisionGroupSetCollidable(hull, "Characters", true)
		PhysicsService:CollisionGroupSetCollidable(hull, "CharactersSeated", false)
		for _, other in hulls do
			PhysicsService:CollisionGroupSetCollidable(hull, other, true)
		end
	end
	PhysicsService:CollisionGroupSetCollidable("CarHullMine", "CarHullDriven", false)
	-- CarBumper: meets only the world (Default) and the dealership doors, never cars or people.
	for _, name in { "CarBumper", "CarBody", "Characters", "CharactersSeated", table.unpack(hulls) } do
		PhysicsService:CollisionGroupSetCollidable("CarBumper", name, false)
	end
	-- CarDoor: the invisible wall in a new dealership's entrance (DealershipKit) stops cars only.
	for _, name in { "Default", "Characters", "CharactersSeated" } do
		PhysicsService:CollisionGroupSetCollidable("CarDoor", name, false)
	end
end
setupCollisionGroups() -- at require time: dealerships are built before this service's Init may run

local function groupCharacter(character: Instance?, group: string)
	for _, part in character and character:GetDescendants() or {} do
		if part:IsA("BasePart") then
			part.CollisionGroup = group
		end
	end
end

local function setCharacterGroup(character: Model)
	groupCharacter(character, "Characters")
	character.DescendantAdded:Connect(function(part)
		if part:IsA("BasePart") then
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			part.CollisionGroup = if humanoid and humanoid.SeatPart then "CharactersSeated" else "Characters"
		end
	end)
end

-- Adds the hull and the parking brake. Mass is untouched: the hull is massless, so driving feel stays the same.
local function setupPhysics(model: Model)
	local primary = model.PrimaryPart
	local shell = model:FindFirstChild("Shell", true) :: BasePart?
	local wheels = model:FindFirstChild("Wheels")
	local wheel = wheels and wheels:FindFirstChildWhichIsA("BasePart")
	if not primary or not shell or not wheel then
		warn("[VehicleService] no hull for", model.Name)
		return
	end
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			part.CollisionGroup = "CarBody"
		end
	end
	local frame = primary.CFrame
	local ground = frame:PointToObjectSpace(wheel.Position).Y - wheel.Size.Y / 2
	local shellAt = frame:PointToObjectSpace(shell.Position)
	local top = shellAt.Y + shell.Size.Y / 2
	local bottom = ground + Config.Vehicle.HullLift
	-- Front and back reach the visible body (head- and taillights stick out 0.2 past the shell, so bumpers that met
	-- in a head-on still showed 0.4 studs of overlap). Wheels don't count: they steer.
	local zMin, zMax = shellAt.Z - shell.Size.Z / 2, shellAt.Z + shell.Size.Z / 2
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 and not part:IsDescendantOf(wheels) then
			local at = frame:ToObjectSpace(part.CFrame)
			local half = (at.RightVector * part.Size.X):Abs() + (at.UpVector * part.Size.Y):Abs()
				+ (at.LookVector * part.Size.Z):Abs() -- the part's extent along the car's axes, doubled
			zMin = math.min(zMin, at.Z - half.Z / 2)
			zMax = math.max(zMax, at.Z + half.Z / 2)
		end
	end
	local hull = Instance.new("Part")
	hull.Name = "CarHull"
	hull.Size = Vector3.new(shell.Size.X, top - bottom, zMax - zMin)
	hull.CFrame = frame * CFrame.new(0, (top + bottom) / 2, (zMin + zMax) / 2)
	hull.Transparency = 1
	hull.Massless = true
	hull.CanQuery = false
	hull.CastShadow = false
	hull.CollisionGroup = "CarHull"
	-- Elasticity 0: a crash never bounces. Low friction: cars slide off each other instead of snagging.
	hull.CustomPhysicalProperties = PhysicalProperties.new(0.01, 0.3, 0, 1, 100)
	local weld = Instance.new("WeldConstraint")
	weld.Part0, weld.Part1 = primary, hull
	weld.Parent = hull
	hull.Parent = model

	-- What meets walls, rails and buildings: one flat box from BumperLift up. Before, only the round tyres and the Shell
	-- (2.8 above the ground) did, so a car climbed a 3 high rail and rolled over. Kerbs stay below it.
	local low = ground + Config.Vehicle.BumperLift
	local bumper = Instance.new("Part")
	bumper.Name = "CarBumper"
	bumper.Size = Vector3.new(shell.Size.X - 0.1, top - low, zMax - zMin)
	bumper.CFrame = frame * CFrame.new(0, (top + low) / 2, (zMin + zMax) / 2)
	bumper.Transparency = 1
	bumper.Massless = true
	bumper.CanQuery = false
	bumper.CanTouch = false
	bumper.CastShadow = false
	bumper.CollisionGroup = "CarBumper"
	bumper.CustomPhysicalProperties = PhysicalProperties.new(0.01, 0.05, 0, 100, 100) -- slides along, never bounces
	local bumperWeld = Instance.new("WeldConstraint")
	bumperWeld.Part0, bumperWeld.Part1 = primary, bumper
	bumperWeld.Parent = bumper
	bumper.Parent = model

	local attachment = Instance.new("Attachment")
	attachment.Name = "ParkBrakeAttachment"
	attachment.Parent = primary
	local brake = Instance.new("LinearVelocity")
	brake.Name = "ParkBrake"
	brake.Attachment0 = attachment
	brake.RelativeTo = Enum.ActuatorRelativeTo.World
	brake.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	brake.PrimaryTangentAxis, brake.SecondaryTangentAxis = Vector3.xAxis, Vector3.zAxis
	brake.PlaneVelocity = Vector2.zero
	brake.Enabled = false -- the 5 Hz update turns it on (and sizes it) when nobody drives the car
	brake.Parent = primary
end

local function seatOf(model: Instance): VehicleSeat?
	return model:FindFirstChildWhichIsA("VehicleSeat", true)
end

local function driverOf(seat: VehicleSeat?): Player?
	local occupant = seat and seat.Occupant
	return occupant and Players:GetPlayerFromCharacter(occupant.Parent)
end

-- 5 Hz: who simulates each car nobody drives, and whether its parking brake holds. A-Chassis gives a driver the
-- physics of their car when they sit and never takes it back; a walking player must never get it (they could push
-- the car around on their own screen).
local function updateParkedCars()
	local driven = {}
	for _, model in carsFolder:GetChildren() do
		local driver = driverOf(seatOf(model))
		if driver and model.PrimaryPart then
			table.insert(driven, { pos = model.PrimaryPart.Position, player = driver })
		end
	end
	for _, model in carsFolder:GetChildren() do
		local primary = model.PrimaryPart
		local brake = primary and primary:FindFirstChild("ParkBrake") :: LinearVelocity?
		local seat = seatOf(model)
		-- ChaseHold: ChaseService holds the car itself during a chase cutscene.
		if not primary or not brake or not seat or model:GetAttribute("Flipping") or model:GetAttribute("ChaseHold") then
			continue
		end
		if seat.Occupant then
			brake.Enabled = false
			continue
		end
		local owner, best = nil, Config.Vehicle.OwnerRange
		for _, d in driven do
			local dist = (d.pos - primary.Position).Magnitude
			if dist < best then
				owner, best = d.player, dist
			end
		end
		-- Sized here: A-Chassis sets the weight brick's density after the car spawns.
		-- With a driver near it holds lightly: off, the car rolled down a slope as soon as somebody drove by.
		brake.MaxForce = primary.AssemblyMass * (if owner then Config.Vehicle.ParkHoldAccel else Config.Vehicle.ParkBrakeAccel)
		brake.Enabled = true
		if primary:CanSetNetworkOwnership() and primary:GetNetworkOwner() ~= owner then
			primary:SetNetworkOwner(owner)
		end
	end
end

local function carOfSeat(seat: Instance?): Model?
	local node = seat
	while node and node.Parent ~= carsFolder do
		node = node.Parent
	end
	return node :: Model?
end

-- Lamps of the car you drive: only the driver, only their own car. Headlights (HeadlightController), Braking (CarLightsController).
local function setLamps(player: Player, attribute: string, on: unknown, interval: number)
	if typeof(on) ~= "boolean" or not RateLimit.Allow(player, "Set" .. attribute, interval) then
		return
	end
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	local model = seat and seat:IsA("VehicleSeat") and seat.Occupant == humanoid and carOfSeat(seat)
	if model then
		model:SetAttribute(attribute, on)
	end
end

-- Flip button (FlipController): the driver only, nearly stopped, tilted, not while someone breaks in, 5 s cooldown.
-- The server rolls the car upright (yaw kept) and lifts it, anchored for the half second so physics can't fight it.
local function onFlip(player: Player)
	local cfg = Config.Flip
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	local model = seat and seat:IsA("VehicleSeat") and seat.Occupant == humanoid and carOfSeat(seat)
	local primary = model and model.PrimaryPart
	if not model or not primary or model:GetAttribute("Flipping") then
		return
	end
	local now = os.clock()
	if model:GetAttribute("BeingStolen") then
		Remotes.Notify:FireClient(player, "Can't flip while someone breaks in.")
		return
	elseif now < (flipCooldown[player] or 0) then
		Remotes.Notify:FireClient(player, ("Flip again in %ds"):format(math.ceil(flipCooldown[player] - now)))
		return
	elseif primary.AssemblyLinearVelocity.Magnitude > cfg.MaxSpeed
		or primary.CFrame.UpVector.Y > math.cos(math.rad(cfg.TiltDeg)) then
		return -- not stopped or not tilted (the button only shows when it is; a late press is just ignored)
	end
	flipCooldown[player] = now + cfg.Cooldown
	model:SetAttribute("Flipping", true)
	local from = model:GetPivot()
	local look = from.LookVector * Vector3.new(1, 0, 1)
	if look.Magnitude < 0.1 then -- nose straight up or down: keep the heading the roof points to
		look = from.UpVector * Vector3.new(1, 0, 1)
	end
	if look.Magnitude < 0.1 then
		look = Vector3.zAxis
	end
	local to = CFrame.lookAt(from.Position, from.Position + look) + Vector3.new(0, cfg.Lift, 0)
	local vehicleSeat = seat :: VehicleSeat
	vehicleSeat.Anchored = true -- the body is welded to the seat; PivotTo carries the wheels along
	local start = os.clock()
	while model.Parent and os.clock() - start < cfg.Duration do
		local a = (os.clock() - start) / cfg.Duration
		model:PivotTo(from:Lerp(to, a * a * (3 - 2 * a))) -- smoothstep
		RunService.Heartbeat:Wait()
	end
	if model.Parent then
		model:PivotTo(to)
		for _, part in model:GetDescendants() do
			if part:IsA("BasePart") then
				part.AssemblyLinearVelocity, part.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
			end
		end
		vehicleSeat.Anchored = false
		local driver = driverOf(vehicleSeat)
		if driver and primary:CanSetNetworkOwnership() then
			primary:SetNetworkOwner(driver)
		end
		model:SetAttribute("Flipping", nil)
	end
end

-- Stolen/hot or in-chase cars belong to the chase, not to the owner's "active car" slot. A car someone is breaking
-- into (BeingStolen, set by StealService) is protected too, so leaving the game or spawning another car can't save it.
function VehicleService.IsProtected(model: Model): boolean
	return model:GetAttribute("State") == "Hot" or model:GetAttribute("InChase") == true
		or model:GetAttribute("BeingStolen") == true
end

-- Takes a car out of its player's active slot without removing it (it was just stolen).
function VehicleService.ReleaseActive(model: Model)
	for player, car in activeCars do
		if car == model then
			activeCars[player] = nil
		end
	end
end

-- Returns false (and does nothing) for a protected car.
function VehicleService.Despawn(model: Model?): boolean
	if not model or not model.Parent then
		return true
	end
	if VehicleService.IsProtected(model) then
		return false
	end
	for player, car in activeCars do
		if car == model then
			activeCars[player] = nil
		end
	end
	model:Destroy()
	return true
end

function VehicleService.GetActiveCar(player: Player): Model?
	return activeCars[player]
end

-- Same position/heading, lifted so the tyres rest on whatever is below (no float-then-drop on spawn).
local function onGround(model: Model, cframe: CFrame): CFrame
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	-- Cars on show too: a car put up for sale is placed while its show copy still stands there.
	local exclude = { carsFolder, workspace:FindFirstChild("Showrooms"), workspace:FindFirstChild("Listings") }
	for _, p in Players:GetPlayers() do
		table.insert(exclude, p.Character)
	end
	params.FilterDescendantsInstances = exclude
	local hit = workspace:Raycast(cframe.Position + Vector3.new(0, 10, 0), Vector3.new(0, -60, 0), params)
	if not hit then
		return cframe
	end
	local lowest = math.huge
	for _, wheel in model.Wheels:GetChildren() do
		if wheel:IsA("BasePart") then
			lowest = math.min(lowest, wheel.Position.Y - wheel.Size.Y / 2)
		end
	end
	local rideHeight = model.PrimaryPart.Position.Y - lowest -- seat to tyre bottom
	return cframe.Rotation + Vector3.new(cframe.X, hit.Position.Y + rideHeight, cframe.Z)
end

-- Moves a car (one nobody drives) to cframe, tyres on the ground, stopped. DealershipService clears a garage bay with it.
function VehicleService.MoveCar(model: Model, cframe: CFrame)
	model:PivotTo(onGround(model, cframe))
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.AssemblyLinearVelocity, p.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
		end
	end
end

-- Seats the humanoid in the car's driver seat. A-Chassis keeps the seat disabled for its first moments, so this
-- waits (up to 5 s) until it is ready. Does nothing if the seat is taken or the humanoid already sits in it.
function VehicleService.SeatDriver(model: Model, humanoid: Humanoid)
	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if not seat or humanoid.Health <= 0 then
		return
	end
	-- SeatPart can be left stale after an interrupted sit; only a seat this humanoid really occupies counts.
	local inSeat = humanoid.SeatPart and humanoid.SeatPart.Occupant == humanoid
	if seat.Occupant or inSeat then
		return
	end
	local waited = 0
	while seat.Disabled and waited < 5 and model.Parent do
		waited += task.wait()
	end
	if model.Parent and not seat.Disabled and not seat.Occupant and humanoid.Health > 0 then
		seat:Sit(humanoid)
	end
end

-- Builds a car model from CarCatalog (attributes, tune values, Drive prompt) and parents it to workspace.Cars.
-- ownerUserId nil = a world spawn nobody owns yet (its Drive prompt stays off until it gets an owner).
local function build(carId: string, cframe: CFrame, ownerUserId: number?, state: string, carUuid: string?): Model?
	local car = CarCatalog[carId]
	local models = ReplicatedStorage:FindFirstChild("CarModels")
	local template = car and models and models:FindFirstChild(car.ModelName)
	if not template then
		warn("[VehicleService] no model for car", carId)
		return nil
	end

	local model = template:Clone()
	CarLook.AddRims(model) -- before A-Chassis starts: it welds them to the wheels
	CarLook.Apply(model) -- no underglow until its owner puts one on
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic -- always streams in whole
	model:SetAttribute("CarId", carId)
	model:SetAttribute("OwnerUserId", ownerUserId)
	model:SetAttribute("Rarity", car.Rarity)
	model:SetAttribute("State", state)
	model:SetAttribute("InChase", false)
	model:SetAttribute("CarUuid", carUuid)
	-- Read by the patched A-Chassis Tune (tools/BuildCars.luau) and DriftController.
	for name, value in CarStats.TuneValues(car) do
		model:SetAttribute(name, value)
	end
	model:PivotTo(onGround(model, cframe))
	setupPhysics(model)
	-- A-Chassis Initialize disables the seat on start and enables it when ready. Disable it already, so a SeatDriver
	-- call right after spawning waits for that instead of seating the driver just before Initialize ejects them.
	local driveSeat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	if driveSeat then
		driveSeat.Disabled = true
	end
	model.Parent = carsFolder

	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true)
	local seatOffset = model:GetAttribute("SeatOffset")
	if seat and typeof(seatOffset) == "Vector3" then
		-- Mesh cars: the DriveSeat stays the car's centre, the driver sits on the modelled seat behind the wheel.
		seat.ChildAdded:Connect(function(child)
			if child.Name == "SeatWeld" and child:IsA("Weld") then
				child.C0 = CFrame.new(seatOffset) * child.C0
			end
		end)
	end
	if seat then
		-- Enter by prompt: the seat is enclosed by the body, so walking into it never seats you.
		-- Only the owner (OwnerUserId) can drive; others take cars through the steal flow. Clients hide the prompt on
		-- cars that aren't theirs (UnlockBarController).
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "DrivePrompt"
		prompt.ActionText = "Drive"
		prompt.ObjectText = car.Name
		prompt.MaxActivationDistance = Config.Vehicle.EnterRange
		prompt.RequiresLineOfSight = false
		local door = Instance.new("Attachment") -- driver's door (left side), so the prompt shows next to the car
		door.Name = "DriverDoor"
		door.Position = Vector3.new(-4.5, 1.5, 0)
		door.Parent = seat
		prompt.Parent = door
		prompt.Triggered:Connect(function(who)
			local humanoid = who.Character and who.Character:FindFirstChildOfClass("Humanoid")
			if who.UserId ~= model:GetAttribute("OwnerUserId") or not humanoid then
				return
			end
			VehicleService.SeatDriver(model, humanoid)
		end)
		local function refresh()
			prompt.Enabled = seat.Occupant == nil and model:GetAttribute("OwnerUserId") ~= nil
		end
		model:GetAttributeChangedSignal("OwnerUserId"):Connect(refresh)
		local lastDriver: Humanoid? = nil
		seat:GetPropertyChangedSignal("Occupant"):Connect(function()
			refresh()
			-- On exit, put the driver beside the car (left side), not inside the body.
			if not seat.Occupant and lastDriver and lastDriver.Parent and lastDriver.RootPart then
				local _, size = model:GetBoundingBox()
				local side = (seat.CFrame * CFrame.new(-(size.X / 2 + 3), 0, 0)).Position
				lastDriver.RootPart.CFrame = CFrame.new(side + Vector3.new(0, 3, 0)) -- upright even if the car is tilted
			end
			if lastDriver and lastDriver ~= seat.Occupant then
				groupCharacter(lastDriver.Parent, "Characters")
			end
			if seat.Occupant then
				groupCharacter(seat.Occupant.Parent, "CharactersSeated")
			end
			lastDriver = seat.Occupant
			local state = model:GetAttribute("State")
			if state ~= "Hot" and state ~= "WorldSpawn" then
				model:SetAttribute("State", seat.Occupant and "Driven" or "Parked")
			end
		end)
		refresh()
	end
	return model
end

-- Paints a car (ShopService colours, CarLook) and saves the look on the model as Look<Category> attributes,
-- so its owner's preview can put it back. look nil = the default look.
function VehicleService.ApplyLook(model: Model, look: { [string]: number? }?)
	for _, category in CarLook.Categories do
		model:SetAttribute("Look" .. category, look and look[category])
	end
	CarLook.Apply(model, look)
end

local showCars: { [string]: Model } = {} -- car id -> its slimmed copy, made once

-- A copy of the car with only what shows or is solid: about 30 of its 430-490 objects. Springs, hinges, scripts, values,
-- sounds and touch controls go; the wheels stay (onGround measures them).
local function slimCopy(carId: string, template: Model): Model
	local slim = showCars[carId]
	if slim then
		return slim:Clone()
	end
	slim = template:Clone()
	CarLook.AddRims(slim)
	local keep: { [Instance]: boolean } = {}
	for _, d in slim:GetDescendants() do
		if d:IsA("BasePart") and (d.Transparency < 1 or d.CanCollide or d == slim.PrimaryPart) then
			d.Anchored = true
			if d:IsA("Seat") or d:IsA("VehicleSeat") then
				d.Disabled = true
			end
			local node: Instance = d
			while node ~= slim do -- the folders and parts it sits in stay too
				keep[node] = true
				node = node.Parent :: Instance
			end
		end
	end
	for _, d in slim:GetDescendants() do
		local look = d:IsA("SurfaceAppearance") or d:IsA("DataModelMesh") or d:IsA("Decal") -- no headlight beams: 16 cars would light a showroom up white
		if not keep[d] and not (look and keep[d.Parent :: Instance]) then
			d:Destroy()
		end
	end
	showCars[carId] = slim
	return slim:Clone()
end

-- A listed car on a display spot (Phase 7). Not a car anyone can use: no A-Chassis scripts, every part anchored, every
-- seat disabled, attribute Listed. Returned unparented: the caller adds its board and prompt, then parents it to
-- workspace.Listings (never workspace.Cars, so stealing, crashes and the parked-car upkeep never see it).
-- look: the car record's Customization (shown on the display too).
function VehicleService.BuildDisplay(carId: string, cframe: CFrame, look: { [string]: number? }?): Model?
	local car = CarCatalog[carId]
	local models = ReplicatedStorage:FindFirstChild("CarModels")
	local template = car and models and models:FindFirstChild(car.ModelName)
	if not template then
		return nil
	end
	local model = slimCopy(carId, template)
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	model:SetAttribute("CarId", carId)
	model:SetAttribute("Rarity", car.Rarity)
	model:SetAttribute("Listed", true)
	model:PivotTo(onGround(model, cframe))
	VehicleService.ApplyLook(model, look)
	return model
end

-- Returns the player's current active car to the garage (unless it's Hot / in a chase, which stays in the world).
local function replaceActive(player: Player)
	local old = activeCars[player]
	if old then
		if VehicleService.IsProtected(old) then
			activeCars[player] = nil -- leave it in the world; the chase owns it now
		else
			VehicleService.Despawn(old)
		end
	end
end

-- Sends the player's active car back to the garage (one car out at a time; a car in a chase or being broken into
-- stays in the world) and tells them. Used when they steal or are handed another car.
function VehicleService.ReturnActive(player: Player)
	local old = activeCars[player]
	local car = old and CarCatalog[old:GetAttribute("CarId")]
	replaceActive(player)
	if old and not old.Parent and car then
		Remotes.Notify:FireClient(player, ("Your %s went back to your garage."):format(car.Name))
	end
end

-- carUuid: the player's saved car record this model represents (Cars[carUuid] in DataService).
function VehicleService.SpawnCar(player: Player, carId: string, cframe: CFrame, carUuid: string?): Model?
	if not CarCatalog[carId] then
		return nil
	end
	replaceActive(player)
	local model = build(carId, cframe, player.UserId, "Parked", carUuid)
	activeCars[player] = model
	local data = carUuid and DataService.GetData(player)
	local record = data and data.Cars[carUuid]
	if model and record then
		VehicleService.ApplyLook(model, record.Customization)
	end
	return model
end

-- A random world spawn (Phase 3): no owner, State "WorldSpawn". Not anchored: like every car nobody drives, the
-- server simulates it and its parking brake keeps walkers from pushing it away before it's won or stolen.
function VehicleService.SpawnWorldCar(carId: string, cframe: CFrame): Model?
	return build(carId, cframe, nil, "WorldSpawn", nil)
end

-- Hands a world spawn to a player. Won by bid (carUuid set): it becomes their active car (replace rule applies).
-- Stolen (hot = true): State "Hot", not their active car and not in their data until they deliver it.
-- Either way their previous active car goes back to the garage.
function VehicleService.ClaimWorldCar(model: Model, player: Player, carUuid: string?, hot: boolean?)
	if activeCars[player] ~= model then
		VehicleService.ReturnActive(player) -- a steal too: the car you left parked goes home
	end
	if not hot then
		activeCars[player] = model
	end
	model:SetAttribute("CarUuid", carUuid)
	-- A chase award hands the car over with the winner already seated (no Occupant change to update it later).
	local seat = model:FindFirstChildWhichIsA("VehicleSeat", true) :: VehicleSeat?
	model:SetAttribute("State", if hot then "Hot" elseif seat and seat.Occupant then "Driven" else "Parked")
	model:SetAttribute("OwnerUserId", player.UserId)
end

function VehicleService.Init()
	carsFolder = workspace:FindFirstChild("Cars") or Instance.new("Folder")
	carsFolder.Name = "Cars"
	carsFolder.Parent = workspace

	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(setCharacterGroup)
		if player.Character then
			setCharacterGroup(player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		VehicleService.Despawn(activeCars[player]) -- protected cars stay (chase rules decide, Phase 5)
		activeCars[player] = nil
		flipCooldown[player] = nil
	end)

	Remotes.FlipCar.OnServerEvent:Connect(onFlip)
	Remotes.SetHeadlights.OnServerEvent:Connect(function(player, on)
		setLamps(player, "Headlights", on, 0.15)
	end)
	Remotes.SetBraking.OnServerEvent:Connect(function(player, on)
		setLamps(player, "Braking", on, 0.1)
	end)
	task.spawn(function()
		while true do
			task.wait(0.2)
			updateParkedCars()
		end
	end)
end

return VehicleService
