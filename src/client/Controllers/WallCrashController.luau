-- Crashes into the world: walls, rails, buildings (owner, 2026-12-31; his keywords: Assets/Look/KEYWORDS_CRASH.md).
-- Car against car is CrashController's. A hit = the car lost speed within WINDOW s and something solid stands where it was
-- going. Every screen sees that for itself for all driven cars near it, so nothing goes over the network.
--   own car   bounces off a little and turns when hit off-centre (impulse at the point of contact), camera shake, short
--             blur, dents (CarDents)
--   any car   sparks along the way it slides, dust in the wall's colour, flying bits, a mark on the wall, sound
--   sliding   along a rail: sparks at the side that touches
-- Everything grows with the speed INTO the wall: a scrape stays a scrape. Setting "Crash camera shake" stops the shake,
-- "Speed effects" the blur, "Low effects" thins it all out.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local LookAssets = require(ReplicatedStorage.Shared.LookAssets)
local CarDents = require(script.Parent.Parent:WaitForChild("CarDents"))
local Settings = require(script.Parent.Parent.Settings)

local WallCrashController = {}
WallCrashController.Log = {} :: { string } -- test hook: the last hits

local rgb = Color3.fromRGB
local FLAT = Vector3.new(1, 0, 1)
local player = Players.LocalPlayer

-- [TUNE] studs, seconds, studs/s
local WINDOW, LOST, GENTLE, FULL, COOLDOWN = 0.07, 10, 14, 170, 0.35 -- FULL: speed into the wall for the strongest effects
local BOUNCE, BOUNCE_MOST, SPIN, SPIN_MOST = 0.16, 16, 0.016, 1.4
local RANGE, NEAREST = 220, 6
local SCRAPE_SPEED, SCRAPE_RATE = 28, 90
local SHAKE, SHAKE_TIME, BLUR_MOST, BLUR_TIME = 3.2, 0.55, 14, 0.28 -- degrees
local BITS, BIT_TIME, MARKS, MARK_TIME = 36, 5, 12, 40

type Sample = { t: number, v: Vector3 }
type Car = { history: { Sample }, last: number, box: BasePart, left: Attachment, right: Attachment, sparks: { ParticleEmitter } }
local cars: { [Model]: Car } = {}

local solid = RaycastParams.new()
solid.FilterType = Enum.RaycastFilterType.Exclude
solid.RespectCanCollide = true

local folder: Folder
local burst: Attachment
local emitters: { [string]: ParticleEmitter } = {}
local bits: { { part: Part, till: number } } = {}
local marks: { BasePart } = {}
local nextBit = 0
local crashSound: Sound? = nil

local function keys(...: { number }): NumberSequence
	local out = {}
	for _, k in { ... } do
		table.insert(out, NumberSequenceKeypoint.new(k[1], k[2], k[3] or 0))
	end
	return NumberSequence.new(out)
end

local function sparkEmitter(parent: Instance): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = if LookAssets.Spark ~= "" then LookAssets.Spark elseif LookAssets.Glow ~= "" then LookAssets.Glow
		else "rbxasset://textures/particles/sparkles_main.dds"
	e.Orientation = Enum.ParticleOrientation.VelocityParallel -- long streaks along the way they fly
	e.Squash = keys({ 0, 2.2 }, { 1, 1.2 })
	e.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 238, 190)), ColorSequenceKeypoint.new(0.35, rgb(255, 178, 70)),
		ColorSequenceKeypoint.new(1, rgb(200, 50, 15)) })
	e.LightEmission, e.LightInfluence, e.Brightness = 1, 0, 3
	e.Size = keys({ 0, 0.22, 0.08 }, { 1, 0 })
	e.Transparency = keys({ 0, 0 }, { 0.7, 0.1 }, { 1, 1 })
	e.Lifetime = NumberRange.new(0.25, 0.9)
	e.Acceleration, e.Drag = Vector3.new(0, -70, 0), 1.2
	e.EmissionDirection = Enum.NormalId.Front
	e.Rate, e.Enabled = 0, false
	e.Parent = parent
	return e
end

local function buildEmitters()
	burst = Instance.new("Attachment")
	burst.Name = "WallCrash"
	burst.Parent = workspace.Terrain
	emitters.sparks = sparkEmitter(burst)
	local dust = Instance.new("ParticleEmitter")
	if LookAssets.TyreSmoke ~= "" then
		dust.Texture = LookAssets.TyreSmoke
		dust.FlipbookLayout, dust.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
	else
		dust.Texture = "rbxasset://textures/particles/smoke_main.dds"
	end
	dust.LightInfluence, dust.LightEmission = 1, 0
	dust.Size = keys({ 0, 1.5, 0.5 }, { 0.25, 5, 1.5 }, { 1, 11, 2.5 })
	dust.Transparency = keys({ 0, 0.55 }, { 0.15, 0.35 }, { 0.6, 0.7 }, { 1, 1 })
	dust.Lifetime = NumberRange.new(0.9, 2.2)
	dust.Speed, dust.SpreadAngle = NumberRange.new(6, 24), Vector2.new(65, 65)
	dust.Rotation, dust.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-40, 40)
	dust.Acceleration, dust.Drag = Vector3.new(0, -2.5, 0), 3.5
	dust.EmissionDirection = Enum.NormalId.Front
	dust.Rate, dust.Enabled = 0, false
	dust.Parent = burst
	emitters.dust = dust
end

-- Flying bits: a fixed set of small parts, used again and again. Group CarBumper meets only the world, never cars or people.
local function buildBits()
	for i = 1, BITS do
		local p = Instance.new("Part")
		p.Name = "CrashBit"
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CollisionGroup = "CarBumper"
		p.CustomPhysicalProperties = PhysicalProperties.new(2, 0.6, 0.35)
		p.Transparency = 1
		p.Parent = folder
		bits[i] = { part = p, till = 0 }
	end
end

local function throw(at: Vector3, out: Vector3, along: Vector3, strength: number, paint: Color3, wall: Color3, wallMaterial: Enum.Material, count: number)
	for _ = 1, count do
		nextBit = nextBit % BITS + 1
		local b = bits[nextBit]
		local p, kind = b.part, math.random()
		local s = 0.12 + math.random() * 0.4
		if kind < 0.35 then
			p.Color, p.Material, p.Size = wall, wallMaterial, Vector3.new(s, s * 0.8, s * 0.9)
		elseif kind < 0.6 then
			p.Color, p.Material, p.Size = paint, Enum.Material.SmoothPlastic, Vector3.new(s * 1.8, 0.06, s * 1.1)
		elseif kind < 0.85 then
			p.Color, p.Material, p.Size = rgb(22, 22, 24), Enum.Material.SmoothPlastic, Vector3.new(s * 1.6, 0.08, s * 0.7)
		else
			p.Color, p.Material, p.Size = rgb(200, 225, 230), Enum.Material.Glass, Vector3.new(s * 0.7, 0.05, s * 0.6)
		end
		p.Transparency = if p.Material == Enum.Material.Glass then 0.35 else 0
		p.CFrame = CFrame.new(at + out * 0.6) * CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)
		p.Anchored, p.CanCollide = false, true
		p.AssemblyLinearVelocity = out * (8 + 30 * strength * math.random()) + along * (0.25 + 0.45 * math.random())
			+ Vector3.new((math.random() - 0.5) * 18, 8 + 26 * math.random() * (0.4 + strength), (math.random() - 0.5) * 18)
		p.AssemblyAngularVelocity = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 50
		b.till = os.clock() + BIT_TIME * (0.6 + 0.4 * math.random())
	end
end

local function updateBits(now: number)
	for _, b in bits do
		if b.till > 0 and now > b.till - 0.5 then
			local p = b.part
			p.Transparency = math.max(p.Transparency, 1 - (b.till - now) / 0.5)
			if now >= b.till then
				b.till, p.Anchored, p.CanCollide, p.Transparency = 0, true, false, 1
			end
		end
	end
end

-- A flat picture with its own bumps and shine on a surface: the wall's scar, the car's scratch
local function picture(name: string, frame: CFrame, wide: number, high: number, color: string, normal: string, rough: string, metal: string): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = Vector3.new(wide, high, 0.05)
	p.CFrame = frame
	p.Transparency = 1
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Massless = false, false, false, false, true
	local d = Instance.new("Decal")
	d.Face = Enum.NormalId.Front
	d.Texture = color
	pcall(function()
		local x = d :: any
		x.NormalMap, x.RoughnessMap, x.MetalnessMap = normal, rough, metal
	end)
	d.Parent = p
	return p
end

local function wallMark(at: Vector3, normal: Vector3, along: Vector3, strength: number, wall: BasePart | Terrain)
	if LookAssets.ImpactColor == "" or wall:IsA("Terrain") or not wall.Anchored then
		return
	end
	local size = 2.5 + 5 * strength
	local slide = math.clamp(along.Magnitude / 60, 0, 1.5) -- a glancing hit drags the mark out
	local p = picture("WallMark", CFrame.lookAt(at + normal * 0.04, at + normal), size * (1 + slide), size * 0.8,
		LookAssets.ImpactColor, LookAssets.ImpactNormal, LookAssets.ImpactRough, "")
	p.Anchored = true
	p.Parent = folder
	table.insert(marks, p)
	if #marks > MARKS then
		table.remove(marks, 1):Destroy()
	end
	task.delay(MARK_TIME, function()
		local i = table.find(marks, p)
		if i then
			table.remove(marks, i)
			p:Destroy()
		end
	end)
end

-- Camera -------------------------------------------------------------------------------------------------------------
-- One shake for everything: a kick away from the wall, then a smooth tremble that dies out (no random jumps). The camera
-- scripts read the camera's own CFrame, so the shake is taken off again before they run.
local shakeAt, shakePower, shakeKick, shakeSeed = 0, 0, Vector3.zero, 0
local shaken: { applied: CFrame, clean: CFrame }? = nil
local blur: BlurEffect
local blurAt, blurPower = 0, 0

local function beforeCamera()
	local camera = workspace.CurrentCamera
	if shaken and camera and camera.CFrame == shaken.applied then
		camera.CFrame = shaken.clean
	end
	shaken = nil
end

local function afterCamera()
	local camera, now = workspace.CurrentCamera, os.clock()
	local t = (now - shakeAt) / SHAKE_TIME
	if camera and t < 1 and shakePower > 0 then
		local fade = (1 - t) ^ 2 * shakePower
		local f = (now - shakeAt) * 17
		local kick = camera.CFrame:VectorToObjectSpace(shakeKick) * math.exp(-t * 6) * shakePower
		local clean = camera.CFrame
		camera.CFrame = clean * CFrame.new(kick * 0.7)
			* CFrame.Angles(math.rad(SHAKE * fade * math.noise(f, shakeSeed, 1.3) * 1.6), math.rad(SHAKE * fade * math.noise(f, shakeSeed, 7.7) * 1.4),
				math.rad(SHAKE * fade * math.noise(f, shakeSeed, 4.1) * 1.8))
		shaken = { applied = camera.CFrame, clean = clean }
	end
	local b = (now - blurAt) / BLUR_TIME
	blur.Enabled = b < 1 and blurPower > 0
	blur.Size = if b < 1 then BLUR_MOST * blurPower * (1 - b) ^ 2 else 0
end

-- A hit --------------------------------------------------------------------------------------------------------------
-- Bounce and turn of your own car. The engine already took away the speed into the wall; its bumper box never bounces.
local function respond(car: Model, at: Vector3, normal: Vector3, into: number)
	local primary = car.PrimaryPart :: BasePart
	local out = (normal * FLAT).Unit
	local want = math.min(BOUNCE * into, BOUNCE_MOST)
	local now = primary.AssemblyLinearVelocity:Dot(out)
	if now < want then
		for _, part in car:GetDescendants() do -- body and wheels alike, so the car moves as one
			if part:IsA("BasePart") and part.AssemblyRootPart == part and not part.Anchored then
				part.AssemblyLinearVelocity += out * (want - now)
			end
		end
	end
	local lever = ((at - primary.Position) * FLAT):Cross(out).Y / 8 -- -1..1: how far off-centre
	primary.AssemblyAngularVelocity += Vector3.new(0, math.clamp(lever * into * SPIN, -SPIN_MOST, SPIN_MOST), 0)
end

local function hit(model: Model, car: Car, mine: boolean, before: Vector3, wall: RaycastResult, into: number)
	local low = Settings.Get("LowEffects") == true
	local strength = math.clamp((into - GENTLE) / (FULL - GENTLE), 0, 1) ^ 0.75
	local normal, at = wall.Normal, wall.Position
	local along = before - normal * before:Dot(normal)
	local body = model:FindFirstChild("Body")
	local paintPart = body and body:FindFirstChild("Body_Paint")
	local paint = if paintPart and paintPart:IsA("BasePart") then paintPart.Color else rgb(120, 120, 125)
	local other = wall.Instance
	local wallColor = if other:IsA("Terrain") then rgb(105, 92, 74) else (other :: BasePart).Color
	local share = if low then 0.35 else 1

	-- Sparks fly on the way the car slides, away from the wall; head-on they spray out sideways
	local way = (if along.Magnitude > 12 then along.Unit * 1.4 else Vector3.zero) + normal + Vector3.new(0, 0.35, 0)
	burst.WorldCFrame = CFrame.lookAt(at + normal * 0.3, at + normal * 0.3 + way)
	local hard = wall.Material ~= Enum.Material.Grass and wall.Material ~= Enum.Material.Ground and wall.Material ~= Enum.Material.Sand
		and wall.Material ~= Enum.Material.Wood and wall.Material ~= Enum.Material.Mud
	if hard then
		local e = emitters.sparks
		local spread = if along.Magnitude > 12 then 28 else 70
		e.SpreadAngle = Vector2.new(spread, spread * 0.7)
		e.Speed = NumberRange.new(18 + 20 * strength, 40 + 90 * strength)
		e:Emit(math.floor((12 + 110 * strength) * share))
	end
	local d = emitters.dust
	d.Color = ColorSequence.new(wallColor:Lerp(rgb(170, 165, 155), 0.55), wallColor:Lerp(rgb(150, 147, 140), 0.75))
	d:Emit(math.floor((3 + 20 * strength) * share))
	if strength > 0.12 then
		throw(at, normal, along, strength, paint, wallColor, if other:IsA("Terrain") then Enum.Material.Slate else (other :: BasePart).Material,
			math.floor((2 + 16 * strength) * share))
	end
	if not low then
		wallMark(at, normal, along, strength, other :: any)
	end
	if crashSound then
		local s = crashSound:Clone()
		s.Volume = math.clamp(0.25 + strength, 0.25, 1.1)
		s.PlaybackSpeed = 1.15 - 0.35 * strength + (math.random() - 0.5) * 0.08 -- a hard hit sounds heavier
		s.Parent = burst
		s:Play()
		task.delay(4, s.Destroy, s)
	end

	if mine then
		respond(model, at, normal, into)
		local primary = model.PrimaryPart :: BasePart
		if strength > 0.06 then
			local inward = primary.CFrame:VectorToObjectSpace(-normal)
			local spot = primary.CFrame:PointToObjectSpace(at)
			CarDents.Hit(model, spot, -(-inward).Unit, strength)
			if not low and LookAssets.ScratchColor ~= "" then
				local p, n = CarDents.Surface(model, spot)
				if p and n then
					local size = 0.9 + 1.2 * strength
					local world = primary.CFrame
					local mark = picture("Scratch", CFrame.lookAt(world * (p + n * 0.03), world * (p + n)), size * 1.5, size,
						LookAssets.ScratchColor, LookAssets.ScratchNormal, LookAssets.PaintRough, LookAssets.Metal)
					local weld = Instance.new("WeldConstraint")
					weld.Part0, weld.Part1 = primary, mark
					weld.Parent = mark
					mark.Parent = folder
					CarDents.Mark(mark)
				end
			end
		end
		if Settings.Get("CrashShake") then
			shakeAt, shakePower, shakeKick, shakeSeed = os.clock(), 0.15 + 0.85 * strength, normal, math.random() * 100
		end
		if Settings.Get("MotionEffects") and not low and strength > 0.2 then
			blurAt, blurPower = os.clock(), strength
		end
	end
	table.insert(WallCrashController.Log, ("%.2f %s%s into %.0f along %.0f strength %.2f %s"):format(os.clock(), model.Name,
		if mine then " (mine)" else "", into, along.Magnitude, strength, other.Name))
	if #WallCrashController.Log > 20 then
		table.remove(WallCrashController.Log, 1)
	end
end

-- What stands in the way it was going: a box as wide as the car, from its middle outwards
local function wallAhead(car: Car, direction: Vector3): RaycastResult?
	local size = car.box.Size
	local from = CFrame.lookAt(car.box.Position, car.box.Position + direction)
	local reach = math.abs(car.box.CFrame.LookVector:Dot(direction)) * size.Z / 2 + math.abs(car.box.CFrame.RightVector:Dot(direction)) * size.X / 2
	for _, wide in { 1, size.X * 0.45, size.X * 0.9 } do -- the middle first, so the point of the hit is right
		local r = workspace:Blockcast(from, Vector3.new(wide, size.Y * 0.7, 0.4), direction * (reach + 2.2), solid)
		if r and math.abs(r.Normal.Y) < 0.6 then
			return r
		end
	end
	return nil
end

local function forget(model: Model)
	local c = cars[model]
	if c then
		c.left:Destroy()
		c.right:Destroy()
		cars[model] = nil
	end
end

local function remember(model: Model): Car?
	local primary, box = model.PrimaryPart, model:FindFirstChild("CarBumper")
	if not primary or not box or not box:IsA("BasePart") then
		return nil
	end
	local left, right = Instance.new("Attachment"), Instance.new("Attachment")
	left.Name, right.Name = "ScrapeL", "ScrapeR"
	left.Parent, right.Parent = primary, primary
	local c: Car = { history = {}, last = 0, box = box, left = left, right = right, sparks = { sparkEmitter(left), sparkEmitter(right) } }
	for _, e in c.sparks do
		e.SpreadAngle = Vector2.new(22, 16)
		e.Speed = NumberRange.new(20, 60)
		e.Enabled = true
	end
	cars[model] = c
	return c
end

local function scrape(car: Car, velocity: Vector3, low: boolean)
	local box, speed = car.box, velocity.Magnitude
	for i, at in { car.left, car.right } do
		local rate = 0
		if speed > SCRAPE_SPEED then
			local side = box.CFrame.RightVector * (if i == 1 then -1 else 1)
			for _, z in { -0.42, 0.42 } do
				local from = box.Position + box.CFrame.LookVector * -z * box.Size.Z
				local r = workspace:Raycast(from, side * (box.Size.X / 2 + 0.45), solid)
				if r and math.abs(r.Normal.Y) < 0.6 and math.abs(velocity.Unit:Dot(r.Normal)) < 0.35 then
					at.WorldCFrame = CFrame.lookAt(r.Position + r.Normal * 0.1, r.Position + r.Normal * 1.1 - velocity.Unit * 1.5 + Vector3.new(0, 0.5, 0))
					rate = SCRAPE_RATE * math.clamp(speed / 120, 0.3, 1.5) * (if low then 0.35 else 1)
					break
				end
			end
		end
		car.sparks[i].Rate = rate
	end
end

local function step(dt: number)
	local now = os.clock()
	updateBits(now)
	local all, camera = workspace:FindFirstChild("Cars"), workspace.CurrentCamera
	if not all or not camera then
		return
	end
	solid.FilterDescendantsInstances = { all, folder }
	local near = {}
	for _, model in all:GetChildren() do
		local primary = model:IsA("Model") and model.PrimaryPart
		local seat = primary and model:FindFirstChildWhichIsA("VehicleSeat", true)
		local driver = seat and seat.Occupant
		if primary and driver then
			local mine = driver.Parent == player.Character
			local d = if mine then 0 else (primary.Position - camera.CFrame.Position).Magnitude
			if d < RANGE then
				table.insert(near, { model = model, primary = primary, d = d, mine = mine })
			end
		end
	end
	table.sort(near, function(a, b)
		return a.d < b.d
	end)
	local low = Settings.Get("LowEffects") == true
	local used = {}
	for i = 1, math.min(#near, if low then 2 else NEAREST) do
		local n = near[i]
		local car = cars[n.model]
		if car and not car.box.Parent then
			forget(n.model)
			car = nil :: any
		end
		car = car or remember(n.model) :: any
		if not car then
			continue
		end
		used[n.model] = true
		if n.mine then
			CarDents.Use(n.model, low)
		end
		local velocity = n.primary.AssemblyLinearVelocity
		local h = car.history
		while h[1] and now - h[1].t > WINDOW + dt do
			table.remove(h, 1)
		end
		-- The sample from which it lost most: a stop can take several frames
		local before, lost = nil, LOST
		for _, s in h do
			local gone = ((s.v - velocity) * FLAT).Magnitude
			if gone > lost and s.v.Magnitude > GENTLE then
				before, lost = s.v, gone
			end
		end
		table.insert(h, { t = now, v = velocity })
		if before and now - car.last > COOLDOWN then
			local wall = wallAhead(car, ((before - velocity) * FLAT).Unit) or wallAhead(car, (before * FLAT).Unit)
			local into = if wall then -(before * FLAT):Dot(wall.Normal) else 0
			if wall and into > GENTLE then
				car.last = now
				table.clear(h)
				hit(n.model, car, n.mine, before * FLAT, wall, into)
			end
		end
		scrape(car, velocity * FLAT, low)
	end
	for model in cars do
		if not used[model] then
			forget(model)
		end
	end
end

function WallCrashController.Start()
	folder = Instance.new("Folder")
	folder.Name = "CrashEffects"
	folder.Parent = workspace
	buildEmitters()
	buildBits()
	blur = Instance.new("BlurEffect")
	blur.Name, blur.Size, blur.Enabled = "CrashBlur", 0, false
	blur.Parent = Lighting
	if Config.Sounds.Crash ~= "" then
		local s = Instance.new("Sound")
		s.Name, s.SoundId, s.RollOffMaxDistance = "WallCrashSound", Config.Sounds.Crash, 400
		s.Parent = game:GetService("SoundService") -- loads there, and follows the effects volume
		crashSound = s
	end
	RunService.PostSimulation:Connect(step)
	RunService:BindToRenderStep("WallCrashBefore", Enum.RenderPriority.Camera.Value - 2, beforeCamera)
	RunService:BindToRenderStep("WallCrash", Enum.RenderPriority.Camera.Value + 5, afterCamera)
end

return WallCrashController
