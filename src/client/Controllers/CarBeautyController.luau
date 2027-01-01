-- What makes a car worth looking at, on this screen only (owner, 2026-12-30: "breathtaking to look at, and when driving";
-- Assets/Look/KEYWORDS.md: emissive bloom, real-time reflections). Roblox has no true reflections on paint, but glossy
-- paint does show lamps, so lamps are what this brings:
--   passing  at night lamps stand along your way, fixed in the world: their highlights slide over the body as you drive by
--   studio   at night two teal lamps stand behind the nearest car as you see it, a warm one on your side: light that grazes
--            the body towards the eye draws a bright edge even on black paint. They move with your view.
--   dark     at night black and very dark paint is drawn a little lighter, on the road only: pure black swallows every
--            lamp (owner, 1 Jan: "black cars aren't properly visible at night"). The colour itself, the shop and the day stay
--   beams    soft headlight shafts and a glow around lit headlamps, seen from the front
--   boost    flames and a warm light at the back of your own car during the drift boost
--   camera   sit still for IDLE s: the camera circles your car slowly, blurred background. Any input ends it at once
--            (setting "Showcase camera"), and the view swings back round the car to where it was, while you already drive
-- Nothing touches physics or handling and nothing goes over the network. Low effects switches all but the camera off.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local LookAssets = require(ReplicatedStorage.Shared.LookAssets)
local DriftController = require(script.Parent.DriftController)
local FreeCam = require(script.Parent.Parent.FreeCam)
local Menus = require(script.Parent.Parent.Menus)
local Settings = require(script.Parent.Parent.Settings)

local CarBeautyController = {}

local rgb = Color3.fromRGB
local FLAT = Vector3.new(1, 0, 1)
local WARM, TEAL = rgb(255, 214, 165), rgb(110, 205, 225)

-- [TUNE] studs, seconds, brightness. PASS_TIME keeps the lamps at least that long apart at any speed: never a flicker.
local PASS_GAP, PASS_TIME, PASS_SIDE, PASS_HEIGHT, PASS_RANGE, PASS_LIGHT = 42, 0.65, 7, 8.5, 24, 1.1
-- STUDIO_DRIVE: share of the studio light that stays at speed. STUDIO_DARK, STUDIO_KEY_DARK: how many times more rim and
-- key light a black car gets than a white one (white paint is bright from the night light alone; black shows only reflections).
-- driving-21: STUDIO_KEY_DARK 22 turned black paint warm grey-brown in the three-quarter view; 8 keeps it black.
local STUDIO_RANGE, STUDIO_KEY, STUDIO_RIM, STUDIO_SPEED, STUDIO_DRIVE, STUDIO_DARK, STUDIO_KEY_DARK = 45, 0.05, 0.2, 60, 0.45, 9, 8
local BEAM_CARS, BEAM_RANGE, BEAM_LENGTH, BEAM_CLEAR, GLOW_SIZE = 4, 200, 20, 0.86, 2.4
local IDLE, ORBIT_TIME, ORBIT_RADIUS, ORBIT_FOV = 8, 48, 17, 40
local EXHAUST = {} :: { [string]: Vector3 } -- CarId -> right-hand exhaust from the DriveSeat; else from the body's size
-- shortcut: measured from rear pictures for the three test cars only; the rest use the body-size guess until measured
EXHAUST.Kitsune = Vector3.new(1.16, 1.18, 7.6)
EXHAUST.KazeRS = Vector3.new(2.16, -0.07, 7.6)
EXHAUST.Shiden = Vector3.new(0.31, 0.95, 7.6)

local player = Players.LocalPlayer

local function lamp(name: string, range: number): (Attachment, PointLight)
	local at = Instance.new("Attachment")
	at.Name = name
	local light = Instance.new("PointLight")
	light.Range, light.Brightness, light.Shadows, light.Enabled = range, 0, false, false
	light.Parent = at
	at.Parent = workspace.Terrain
	return at, light
end

local function show(light: PointLight, brightness: number)
	light.Brightness = brightness
	light.Enabled = brightness > 0.02
end

-- Passing lamps ------------------------------------------------------------------------------------------------------
local passing: { { at: Attachment, light: PointLight, placed: boolean, reach: number } } = {}
local side = 1

local function updatePassing(primary: BasePart?, night: boolean)
	local velocity = if primary then primary.AssemblyLinearVelocity * FLAT else Vector3.zero
	local speed = velocity.Magnitude
	if not primary or not night or speed < 12 then
		for _, p in passing do
			p.placed = false
			show(p.light, 0)
		end
		return
	end
	local way = velocity.Unit
	local gap = math.max(PASS_GAP, speed * PASS_TIME)
	local fade = math.clamp((speed - 12) / 25, 0, 1)
	for i, p in passing do
		local along = (p.at.WorldPosition - primary.Position):Dot(way)
		local far = ((p.at.WorldPosition - primary.Position) * FLAT).Magnitude
		if not p.placed or along < -p.reach or far > gap * 2.5 then
			-- The next free place on the way: one gap beyond the other lamp, always out of its reach (dark while it moves)
			local other = passing[3 - i]
			local ahead = if other.placed then (other.at.WorldPosition - primary.Position):Dot(way) + gap else gap * 0.9
			ahead = math.max(ahead, gap * 0.9)
			side = -side
			p.placed, p.reach = true, gap * 0.85
			p.at.WorldPosition = primary.Position + way * ahead + Vector3.yAxis:Cross(way) * PASS_SIDE * side
				+ Vector3.new(0, PASS_HEIGHT, 0)
			p.light.Color = if side > 0 then WARM else TEAL
			far = ahead
		end
		local near = math.clamp(1 - math.max(0, far - PASS_SIDE) / (p.reach - PASS_SIDE), 0, 1)
		show(p.light, PASS_LIGHT * fade * near * near * (3 - 2 * near))
	end
end

-- Studio lamps -------------------------------------------------------------------------------------------------------
local keyAt: Attachment, keyLight: PointLight = nil :: any, nil :: any
local rims: { { at: Attachment, light: PointLight } } = {}
local studio, studioCar, studioView = 0, nil :: BasePart?, nil :: Vector3?

-- 1 for a white car, up to 1 + dark for a black one
local function paintGain(car: BasePart, dark: number): number
	local model = car:FindFirstAncestorOfClass("Model")
	local body = model and model:FindFirstChild("Body")
	local paint = body and body:FindFirstChild("Body_Paint")
	local c = if paint and paint:IsA("BasePart") then paint.Color else Color3.new(0.5, 0.5, 0.5)
	return 1 + dark * (1 - (0.3 * c.R + 0.59 * c.G + 0.11 * c.B))
end

local function updateStudio(nearest: BasePart?, night: boolean, dt: number, camera: Camera)
	local wanted = 0
	if nearest and nearest == studioCar and night then
		local speed = math.clamp((nearest.AssemblyLinearVelocity * FLAT).Magnitude / STUDIO_SPEED, 0, 1)
		wanted = 1 - (1 - STUDIO_DRIVE) * speed
	end
	studio += (wanted - studio) * math.min(1, dt * 3)
	if studio < 0.03 then
		studioCar, studioView = nearest, nil -- changes cars only while dark
	end
	local car = studioCar
	if not car or not car.Parent then
		studio, studioCar = 0, nil
		show(keyLight, 0)
		for _, r in rims do
			show(r.light, 0)
		end
		return
	end
	-- From the camera to the car, level; follows a turning view softly
	local view = (car.Position - camera.CFrame.Position) * FLAT
	view = if view.Magnitude > 1 then view.Unit else car.CFrame.LookVector
	local old = studioView or view
	local mixed = old:Lerp(view, math.min(1, dt * 5))
	view = if mixed.Magnitude > 0.1 then mixed.Unit else view
	studioView = view
	local across = view:Cross(Vector3.yAxis)
	local gain = paintGain(car, STUDIO_DARK) * studio
	for i, r in rims do
		-- close behind the car as the camera sees it, short range: the car hides most of their pool on the ground
		r.at.WorldPosition = car.Position + view * 5.5 + across * (if i == 1 then -4.5 else 4.5) + Vector3.new(0, 6.5, 0)
		show(r.light, STUDIO_RIM * gain)
	end
	-- above the camera's line: its reflection lights the front and side of dark paint; short range keeps it off the road
	keyAt.WorldPosition = car.Position - view * 7 + Vector3.new(0, 8, 0)
	show(keyLight, STUDIO_KEY * paintGain(car, STUDIO_KEY_DARK) * studio)
end

-- Dark paint at night ------------------------------------------------------------------------------------------------
-- [TUNE] Paint darker than DARK_KNEE (brightness 0-1) is lifted, black the most, to DARK_FLOOR. Midnight becomes about
-- (30,30,35).
-- Owner, 1 Jan: 0.27 looked grey, not black. driving-21, beside Graphite: 0.18 grey, 0.14 charcoal with a blue hint,
-- 0.10 black on foot but bronze when seated under a bright warm lamp; 0.06 stays black there and the studio lamps still
-- show the door line, arches and vents.
local DARK_FLOOR, DARK_KNEE, DARK_GREY = 0.06, 0.35, 0.3
local PAINT = { "Body_Paint", "Door_FL", "Door_FR", "Door_RL", "Door_RR", "Tailgate" }
local lifted: { [BasePart]: { own: Color3, shown: Color3 } } = {}

local function lift(c: Color3): Color3
	local h, s, v = c:ToHSV()
	return if v >= DARK_KNEE then c else Color3.fromHSV(h, s * (DARK_GREY + (1 - DARK_GREY) * v / DARK_KNEE), DARK_FLOOR + (DARK_KNEE - DARK_FLOOR) * v / DARK_KNEE)
end

-- A colour that isn't the one shown here came from the server or the paint shop: that is the car's own colour then.
local function updateDark(cars: { Instance }, night: boolean)
	for part, l in lifted do
		if not night or not part:IsDescendantOf(workspace) then
			if part.Color == l.shown then
				part.Color = l.own
			end
			lifted[part] = nil
		end
	end
	if not night then
		return
	end
	for _, model in cars do
		local body = model:FindFirstChild("Body")
		for _, name in if body then PAINT else {} do
			local part = (body :: Instance):FindFirstChild(name)
			if not part or not part:IsA("BasePart") then
				continue
			end
			local l = lifted[part]
			if not l or part.Color ~= l.shown then
				local own = part.Color
				local c = lift(own)
				if c ~= own then
					part.Color = c
					lifted[part] = { own = own, shown = part.Color } -- as stored: colours are rounded
				else
					lifted[part] = nil
				end
			end
		end
	end
end

-- Headlight beams ----------------------------------------------------------------------------------------------------
type Head = { lamp: BasePart, spot: SpotLight, beam: Beam?, glow: ImageLabel?, made: { Instance } }
local heads: { [Model]: { Head } } = {}

local function buildHeads(model: Model, primary: BasePart): { Head }?
	local body = model:FindFirstChild("Body")
	local out = {}
	for _, name in { "HeadlightL", "HeadlightR" } do
		local part = body and body:FindFirstChild(name)
		local spot = part and part:FindFirstChildWhichIsA("SpotLight")
		if not part or not spot then
			for _, h in out do
				for _, x in h.made do
					x:Destroy()
				end
			end
			return nil -- not streamed in yet
		end
		local at = primary.CFrame:PointToObjectSpace(part.Position)
		local head: Head = { lamp = part, spot = spot, made = {} }
		local from = Instance.new("Attachment")
		from.Name, from.Position = "BeamFrom", at + Vector3.new(0, 0, -0.3)
		from.Parent = primary
		table.insert(head.made, from)
		if LookAssets.LightShaft ~= "" then
			local to = Instance.new("Attachment")
			to.Name, to.Position = "BeamTo", at + Vector3.new(math.sign(at.X) * 0.8, -1.4, -BEAM_LENGTH)
			to.Parent = primary
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = from, to
			beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = LookAssets.LightShaft, Enum.TextureMode.Stretch, 1, 0
			beam.FaceCamera, beam.Segments = true, 1
			beam.Width0, beam.Width1 = 0.9, 7
			beam.LightEmission, beam.LightInfluence = 1, 0
			beam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, BEAM_CLEAR),
				NumberSequenceKeypoint.new(0.5, 1 - (1 - BEAM_CLEAR) * 0.4), NumberSequenceKeypoint.new(1, 1) })
			beam.Enabled = false
			beam.Parent = from
			head.beam = beam
			table.insert(head.made, to)
		end
		if LookAssets.Glow ~= "" then
			local gui = Instance.new("BillboardGui")
			gui.Size = UDim2.fromScale(GLOW_SIZE, GLOW_SIZE)
			gui.LightInfluence, gui.MaxDistance, gui.Brightness = 0, BEAM_RANGE, 1.2
			gui.Adornee = from
			local image = Instance.new("ImageLabel")
			image.Size, image.BackgroundTransparency, image.Image = UDim2.fromScale(1, 1), 1, LookAssets.Glow
			image.ImageTransparency = 1
			image.Parent = gui
			gui.Parent = from
			head.glow = image
		end
		table.insert(out, head)
	end
	return out
end

local function clearHeads(model: Model)
	for _, h in heads[model] or {} do
		for _, x in h.made do
			x:Destroy()
		end
	end
	heads[model] = nil
end

local function updateHeads(near: { { model: Model, primary: BasePart, d: number } }, camera: Camera)
	local used = {}
	for i = 1, math.min(#near, BEAM_CARS) do
		local n = near[i]
		if n.d > BEAM_RANGE then
			break
		end
		local list = heads[n.model]
		if list and not (list[1].lamp:IsDescendantOf(workspace) and list[1].made[1].Parent) then
			clearHeads(n.model)
			list = nil
		end
		if not list then
			list = buildHeads(n.model, n.primary)
			heads[n.model] = list
		end
		if not list then
			continue
		end
		used[n.model] = true
		for _, h in list do
			local on = h.spot.Enabled and workspace:GetAttribute("IsNight") == true -- switched on (LightingController), and dark enough to see it
			local color = h.spot.Color
			if h.beam then
				h.beam.Enabled = on
				h.beam.Color = ColorSequence.new(color)
			end
			if h.glow then
				local toCamera = camera.CFrame.Position - h.lamp.Position
				local facing = if toCamera.Magnitude > 0.1 then toCamera.Unit:Dot(n.primary.CFrame.LookVector) else 0
				h.glow.ImageTransparency = if on then 1 - 0.55 * math.clamp((facing - 0.15) / 0.6, 0, 1) else 1
				h.glow.ImageColor3 = color
			end
		end
	end
	for model in heads do
		if not used[model] then
			clearHeads(model)
		end
	end
end

-- Boost flames -------------------------------------------------------------------------------------------------------
type Boost = { model: Model, flames: { ParticleEmitter }, light: PointLight, made: { Instance } }
local boost: Boost? = nil

local function buildBoost(model: Model, primary: BasePart): Boost
	local paint = model:FindFirstChild("Body") and model.Body:FindFirstChild("Body_Paint")
	local back, wide = 8, 1.7
	if paint then
		local center = primary.CFrame:PointToObjectSpace(paint.Position)
		back = center.Z + math.max(paint.Size.X, paint.Size.Y, paint.Size.Z) / 2
	end
	local at = EXHAUST[model:GetAttribute("CarId") :: any] or Vector3.new(wide, -0.25, back - 0.1)
	local b: Boost = { model = model, flames = {}, light = nil :: any, made = {} }
	for _, x in { -1, 1 } do
		local a = Instance.new("Attachment")
		a.Name = "BoostFlame"
		a.CFrame = CFrame.lookAlong(at * Vector3.new(x, 1, 1), Vector3.zAxis, Vector3.yAxis)
		if LookAssets.Glow ~= "" then
			local e = Instance.new("ParticleEmitter")
			e.Texture = LookAssets.Glow
			e.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(150, 205, 255)),
				ColorSequenceKeypoint.new(0.3, rgb(255, 170, 80)), ColorSequenceKeypoint.new(1, rgb(255, 70, 25)) })
			e.EmissionDirection = Enum.NormalId.Front
			e.LightEmission, e.LightInfluence = 1, 0
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.75), NumberSequenceKeypoint.new(1, 0.1) })
			e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) })
			e.Lifetime, e.Speed = NumberRange.new(0.07, 0.14), NumberRange.new(16, 24)
			e.SpreadAngle, e.LockedToPart = Vector2.new(4, 4), true
			e.Rate, e.Enabled = 90, false
			e.Parent = a
			table.insert(b.flames, e)
		end
		a.Parent = primary
		table.insert(b.made, a)
	end
	local middle = Instance.new("Attachment")
	middle.Name, middle.Position = "BoostLight", Vector3.new(0, at.Y, at.Z + 0.8)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Shadows, light.Enabled = rgb(255, 150, 80), 13, false, false
	light.Parent = middle
	middle.Parent = primary
	b.light = light
	table.insert(b.made, middle)
	return b
end

local function updateBoost(model: Model?, primary: BasePart?)
	local state = model and DriftController._State()
	local on = state ~= nil and state.boostLeft > 0
	if boost and (boost.model ~= model or not boost.light:IsDescendantOf(workspace)) then
		for _, x in boost.made do
			x:Destroy()
		end
		boost = nil
	end
	if on and not boost and model and primary then
		boost = buildBoost(model, primary)
	end
	if boost then
		for _, e in boost.flames do
			e.Enabled = on
		end
		boost.light.Enabled = on
		-- Two slow waves, no random jumps: warm and alive, never a flicker
		boost.light.Brightness = 1.6 + 0.2 * math.sin(os.clock() * 9) + 0.15 * math.sin(os.clock() * 5.3)
	end
end

-- Showcase camera ----------------------------------------------------------------------------------------------------
local lastInput = 0
local showing: { since: number, angle: number, home: CFrame }? = nil
-- The way back (owner, 31 Dec: no jump). The normal camera already runs underneath: `native` is its own view, given back to
-- it before its scripts run (beforeCamera), and what you see swings from the last showcase view to it.
type Back = { since: number, time: number, from: CFrame, fov: number, native: CFrame, nativeFov: number, primary: BasePart }
local back: Back? = nil
local BACK_TIME, BACK_TURN, BLUR = 0.8, 0.8, 0.45 -- s, extra s for half a circle, blur strength
local blur: DepthOfFieldEffect
local ray = RaycastParams.new()
ray.FilterType = Enum.RaycastFilterType.Exclude

local function flatAngle(v: Vector3): number
	return math.atan2(v.X, v.Z)
end

local function endShow(primary: BasePart?)
	if not showing then
		return
	end
	local home = showing.home
	showing = nil
	local camera = workspace.CurrentCamera
	if not camera or camera.CameraType ~= Enum.CameraType.Scriptable then
		blur.Enabled = false
		return
	end
	local from, fov = camera.CFrame, camera.FieldOfView
	camera.CameraType = Enum.CameraType.Custom
	camera.FieldOfView = Settings.Get("FieldOfView")
	if not primary then -- out of the car
		blur.Enabled = false
		return
	end
	camera.CFrame = primary.CFrame * home
	local a = primary.CFrame:PointToObjectSpace(from.Position)
	local turn = math.abs((flatAngle(home.Position) - flatAngle(a) + math.pi) % (2 * math.pi) - math.pi)
	back = { since = os.clock(), time = BACK_TIME + BACK_TURN * turn / math.pi, from = primary.CFrame:ToObjectSpace(from), fov = fov,
		native = camera.CFrame, nativeFov = camera.FieldOfView, primary = primary }
end

local function beforeCamera()
	local camera = workspace.CurrentCamera
	if back and camera and camera.CameraType == Enum.CameraType.Custom then
		camera.CFrame, camera.FieldOfView = back.native, back.nativeFov
	end
end

-- Round the car, not through it: angle, distance and height each go from the last showcase view to the normal one.
local function updateBack(model: Model?, primary: BasePart?, camera: Camera)
	local b = back
	if not b then
		return
	end
	local t = (os.clock() - b.since) / b.time
	if t >= 1 or primary ~= b.primary or not model or camera.CameraType ~= Enum.CameraType.Custom then
		back = nil
		blur.Enabled, blur.FarIntensity = false, BLUR
		return
	end
	b.native, b.nativeFov = camera.CFrame, camera.FieldOfView
	local e = t * t * t * (t * (6 * t - 15) + 10)
	local center = Vector3.new(0, 1, 0)
	local a, z = b.from.Position - center, b.primary.CFrame:PointToObjectSpace(b.native.Position) - center
	local from = flatAngle(a)
	local angle = from + ((flatAngle(z) - from + math.pi) % (2 * math.pi) - math.pi) * e
	local r0, r1 = (a * FLAT).Magnitude, (z * FLAT).Magnitude
	local r = math.max(r0 + (r1 - r0) * e, math.min(r0, r1))
	local at = center + Vector3.new(math.sin(angle) * r, a.Y + (z.Y - a.Y) * e, math.cos(angle) * r)
	local world, middle = b.primary.CFrame:PointToWorldSpace(at), b.primary.CFrame:PointToWorldSpace(center)
	ray.FilterDescendantsInstances = { model, player.Character :: any }
	local hit = workspace:Raycast(middle, world - middle, ray)
	if hit and e < 0.9 then
		world = middle + (world - middle).Unit * math.max(6, hit.Distance - 0.8)
	end
	local look = CFrame.lookAt(world, middle)
	camera.CFrame = look:Lerp(CFrame.new(world) * b.native.Rotation, e)
	camera.FieldOfView = b.fov + (b.nativeFov - b.fov) * e
	blur.FarIntensity = BLUR * (1 - e)
end

-- One frame of the circle round a car, blurred background (also the free cam's cinematic view, key C)
local function orbit(camera: Camera, model: Model, primary: BasePart, s: { since: number, angle: number })
	local t = os.clock() - s.since
	local angle = s.angle + t / ORBIT_TIME * math.pi * 2
	local center = primary.Position + Vector3.new(0, 1, 0)
	local offset = primary.CFrame:VectorToWorldSpace(Vector3.new(math.sin(angle), 0, math.cos(angle))) * ORBIT_RADIUS
		+ Vector3.new(0, 2.6 - 1.6 * math.cos(t / ORBIT_TIME * math.pi * 4), 0)
	ray.FilterDescendantsInstances = { model, player.Character :: any }
	local hit = workspace:Raycast(center, offset, ray)
	local distance = if hit then math.max(9, hit.Distance - 0.8) else offset.Magnitude
	local goal = CFrame.lookAt(center + offset.Unit * distance, center)
	local ease = math.clamp(t / 2.5, 0, 1)
	camera.CFrame = camera.CFrame:Lerp(goal, 0.02 + 0.98 * ease * ease * ease)
	camera.FieldOfView += (ORBIT_FOV - camera.FieldOfView) * 0.03
	camera.Focus = CFrame.new(center)
	blur.Enabled = not Settings.Get("LowEffects")
	blur.FocusDistance, blur.FarIntensity = distance, BLUR * ease
end

local function updateCamera(model: Model?, primary: BasePart?, camera: Camera)
	local still = primary ~= nil and primary.AssemblyLinearVelocity.Magnitude < 1.5
	local free = still and model ~= nil and model:GetAttribute("ChaseId") == nil and Menus.Current() == nil and Settings.Get("ShowcaseCamera") and os.clock() - lastInput > IDLE
	if showing and camera.CameraType ~= Enum.CameraType.Scriptable then
		showing = nil -- another view took over: leave it alone
		blur.Enabled = false
		return
	end
	if not free or not model or not primary then
		endShow(primary)
		if not still then
			lastInput = os.clock() -- counts from the moment the car stands
		end
		return
	end
	if not showing then
		if back or camera.CameraType ~= Enum.CameraType.Custom then
			return -- a cutscene or a menu view has it
		end
		local from = primary.CFrame:PointToObjectSpace(camera.CFrame.Position)
		showing = { since = os.clock(), angle = math.atan2(from.X, from.Z), home = primary.CFrame:ToObjectSpace(camera.CFrame) }
		camera.CameraType = Enum.CameraType.Scriptable
	end
	orbit(camera, model, primary, showing :: any)
end

-- --------------------------------------------------------------------------------------------------------------------
local sinceDark = 1
local function update(dt: number)
	local folder, camera = workspace:FindFirstChild("Cars"), workspace.CurrentCamera
	if not folder or not camera then
		return
	end
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	local mine: Model?, minePrimary: BasePart? = nil, nil
	local near = {}
	for _, model in folder:GetChildren() do
		local primary = model:IsA("Model") and model.PrimaryPart
		if not primary then
			continue
		end
		if seat and seat:IsA("VehicleSeat") and seat:IsDescendantOf(model) then
			mine, minePrimary = model, primary
		end
		table.insert(near, { model = model, primary = primary,
			d = if mine == model then 0 else (primary.Position - camera.CFrame.Position).Magnitude })
	end
	table.sort(near, function(a, b)
		return a.d < b.d
	end)
	local low = Settings.Get("LowEffects") == true
	local night = workspace:GetAttribute("IsNight") == true and not low
	sinceDark += dt
	if sinceDark > 0.25 then
		sinceDark = 0
		updateDark(folder:GetChildren(), workspace:GetAttribute("IsNight") == true) -- with low effects too: it costs nothing
	end
	updatePassing(minePrimary, night)
	updateStudio(if near[1] and near[1].d < STUDIO_RANGE then near[1].primary else nil, night, dt, camera)
	updateHeads(if low then {} else near, camera)
	updateBoost(if low then nil else mine, minePrimary)
	updateCamera(mine, minePrimary, camera)
	updateBack(mine, minePrimary, camera)
end

function CarBeautyController.Start()
	for i = 1, 2 do
		local at, light = lamp("PassingLamp" .. i, PASS_RANGE)
		passing[i] = { at = at, light = light, placed = false, reach = PASS_GAP }
	end
	keyAt, keyLight = lamp("StudioKey", 11)
	keyLight.Color = WARM
	for i = 1, 2 do
		local at, light = lamp("StudioRim" .. i, 9.5)
		light.Color = TEAL
		rims[i] = { at = at, light = light }
	end
	blur = Instance.new("DepthOfFieldEffect")
	blur.Name = "ShowcaseBlur"
	blur.InFocusRadius, blur.NearIntensity, blur.FarIntensity, blur.Enabled = 14, 0, 0.45, false
	blur.Parent = Lighting
	FreeCam.Showcase = function(camera, model, s)
		if model and model.PrimaryPart and s then
			orbit(camera, model, model.PrimaryPart, s)
		else
			blur.Enabled = false
		end
	end

	local function touched(input: InputObject)
		local kind = input.UserInputType
		if kind == Enum.UserInputType.MouseMovement and input.Delta.Magnitude < 2 then
			return
		elseif kind.Name:match("^Gamepad") and input.Position.Magnitude < 0.25 and input.KeyCode.Name:match("Thumbstick") then
			return -- a stick that isn't quite centred
		elseif kind == Enum.UserInputType.Gyro or kind == Enum.UserInputType.Accelerometer then
			return
		end
		lastInput = os.clock()
	end
	UserInputService.InputBegan:Connect(touched)
	UserInputService.InputChanged:Connect(touched)
	lastInput = os.clock()
	RunService:BindToRenderStep("CarBeautyBefore", Enum.RenderPriority.Camera.Value - 1, beforeCamera)
	RunService:BindToRenderStep("CarBeauty", Enum.RenderPriority.Camera.Value + 3, update)
end

return CarBeautyController
