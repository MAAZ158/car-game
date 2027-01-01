-- Rain on this screen (owner, 2 Jan 2027; his keywords: Assets/Look/KEYWORDS_RAIN.md). The server only says whether it rains
-- (workspace attribute Raining, LightingService); how a car drives never changes. In this order: haze and clouds
-- (LookController.SetRain), rain, the road gets wet over WET_TIME; then the rain stops, the sky clears, the road dries.
--   rain     3 x 3 fields round the camera, each only where nothing is overhead: so it is dry in a tunnel and you still see
--            the rain outside; single drops close by; far curtains. One strength for everybody (server time), with gusts
--   road     all asphalt and pavement gets a wet material at once: MaterialService override with the MaterialVariants that
--            tools/MakeWetRoads.luau made. Three steps up to puddles
--   splash   splashes and ripples where a ray from above meets ground or roof
--   shine    streaks of light on the road, where a mirror would show each lamp (Roblox has no reflections of lamps)
--   spray    behind the rear wheels on a wet road; mist just above the ground
-- Low effects: thin rain and the wet road only. Below SLOW fps everything gets thinner by itself. Setting "Rain" off: nothing.
local CollectionService = game:GetService("CollectionService")
local MaterialService = game:GetService("MaterialService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")

local LookAssets = require(ReplicatedStorage.Shared.LookAssets)
local LookController = require(script.Parent.LookController)
local Settings = require(script.Parent.Parent.Settings)

local WeatherController = {}

local player = Players.LocalPlayer
local rgb = Color3.fromRGB
local FLAT = Vector3.new(1, 0, 1)
-- [TUNE] studs, seconds, particles per second
local RAIN_IN, RAIN_OUT, WET_TIME, DRY_TIME = 14, 12, 28, 75
local FIELD, FIELD_RATE, NEAR_RATE, FAR_RATE, FALL = 44, 85, 170, 16, 95 -- size of one of the 9 fields; falling speed
local SLANT, GUST = 6, 5 -- degrees the rain leans with the wind, and how much that swings
local SPLASHES, SPLASH_FROM, SPLASH_TO = 45, 7, 55 -- per second; distance from the camera
local SHINES, SHINE_RANGE, SHINE_CLEAR, SHINE_LIGHT = 14, 260, 0, 0.3 -- streaks at once; transparency of the brightest; its light
local SPRAY_RATE, SPRAY_FROM, SPRAY_FULL, SPRAY_CARS, SPRAY_RANGE = 75, 25, 130, 6, 180
local MIST_RATE, SLOW, SOUND = 3, 42, 0.45
local WET = { { at = 0.12, name = "Wet1" }, { at = 0.45, name = "Wet2" }, { at = 0.8, name = "Wet3" } }
local WET_NIGHT = 1 -- highest step at night
local WET_MATERIALS = { Enum.Material.Asphalt, Enum.Material.Pavement }

local amount, wet = 0, 0 -- how hard it rains, how wet the road is, 0..1
local quality, frame, dryFrame = 1, 1 / 60, 1 / 60
local root: Folder
local overhead, ground = RaycastParams.new(), RaycastParams.new()
overhead.FilterType, ground.FilterType = Enum.RaycastFilterType.Exclude, Enum.RaycastFilterType.Exclude

local function keys(...): NumberSequence
	local list = {}
	for _, k in { ... } do
		table.insert(list, NumberSequenceKeypoint.new(k[1], k[2], k[3] or 0))
	end
	return NumberSequence.new(list)
end

local function box(name: string, size: Vector3): Part
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency, p.Anchored = name, size, 1, true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.Parent = root
	return p
end

local function rainEmitter(parent: BasePart, texture: string, size: number, clear: number, life: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = texture
	e.EmissionDirection = Enum.NormalId.Bottom
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Rotation = NumberRange.new(90) -- VelocityParallel lays the picture's width along the fall: the streaks are drawn upright
	e.Speed = NumberRange.new(FALL * 0.88, FALL * 1.12)
	e.Lifetime = NumberRange.new(life * 0.9, life)
	e.Size = keys({ 0, size, size * 0.25 }, { 1, size, size * 0.25 })
	e.Transparency = keys({ 0, 1 }, { 0.12, clear, 0.1 }, { 0.9, clear, 0.1 }, { 1, 1 })
	e.Color = ColorSequence.new(rgb(214, 224, 236))
	e.LightInfluence, e.LightEmission, e.Brightness = 0.9, 0.12, 1.5 -- dark at night, lit up near a lamp or headlight
	e.SpreadAngle = Vector2.new(1.5, 1.5)
	e.Rate = 0
	e.Parent = parent
	return e
end

-- Rain ---------------------------------------------------------------------------------------------------------------
local fields: { { part: Part, rain: ParticleEmitter, x: number, z: number, free: boolean } } = {}
local near: ParticleEmitter, nearBox: Part
local far: { { part: Part, rain: ParticleEmitter, angle: number } } = {}
local mist: ParticleEmitter, mistBox: Part
local nextField, open = 0, false

local function buildRain()
	for x = -1, 1 do
		for z = -1, 1 do
			local part = box("RainField", Vector3.new(FIELD, 1, FIELD))
			table.insert(fields, { part = part, rain = rainEmitter(part, LookAssets.RainGroup, 5.5, 0.6, 0.46), x = x, z = z, free = false })
		end
	end
	nearBox = box("RainNear", Vector3.new(22, 1, 22)) -- starts ~5 studs ahead: closer streaks fill the screen as white sticks
	near = rainEmitter(nearBox, if LookAssets.RainDrop ~= "" then LookAssets.RainDrop else LookAssets.RainGroup, 1.7, 0.65, 0.24)
	for i = 1, 6 do
		local part = box("RainFar", Vector3.new(150, 1, 40))
		table.insert(far, { part = part, rain = rainEmitter(part, LookAssets.RainGroup, 30, 0.78, 0.85), angle = i / 6 * math.pi * 2 })
	end
	mistBox = box("RainMist", Vector3.new(150, 1, 150))
	mist = Instance.new("ParticleEmitter")
	mist.Texture = LookAssets.TyreSmoke
	mist.FlipbookLayout, mist.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
	mist.Size, mist.Transparency = keys({ 0, 12, 3 }, { 1, 22, 4 }), keys({ 0, 1 }, { 0.3, 0.93 }, { 0.7, 0.94 }, { 1, 1 })
	mist.Color = ColorSequence.new(rgb(200, 208, 220))
	mist.Lifetime, mist.Speed, mist.Rotation = NumberRange.new(4, 6), NumberRange.new(0.5, 2), NumberRange.new(0, 360)
	mist.EmissionDirection, mist.SpreadAngle = Enum.NormalId.Top, Vector2.new(80, 80)
	mist.LightInfluence, mist.LightEmission, mist.Rate = 1, 0, 0
	mist.Parent = mistBox
end

local function updateRain(camera: Camera, lead: Vector3, low: boolean, now: number)
	local eye = camera.CFrame.Position
	-- one ray per frame: the fields in turn, the camera itself as the tenth
	nextField = nextField % 10 + 1
	local f = fields[nextField]
	local from = if f then Vector3.new(f.part.Position.X, eye.Y, f.part.Position.Z) else eye
	local clear = workspace:Raycast(from, Vector3.new(0, 140, 0), overhead) == nil
	if f then
		f.free = clear
	else
		open = clear
	end
	local strength = amount * (0.8 + 0.4 * math.noise(now / 17, 5.5)) * quality * (if low then 0.4 else 1)
	local lean = math.rad(SLANT + GUST * math.noise(now / 6, 9.1) * 2)
	local wind = workspace.GlobalWind * FLAT
	local axis = if wind.Magnitude > 0.1 then Vector3.yAxis:Cross(wind.Unit) else Vector3.xAxis
	local tilt = CFrame.fromAxisAngle(axis, -lean) -- the top leans into the wind: drops move with it
	for _, c in fields do
		c.part.CFrame = CFrame.new(eye + lead * 0.35 + Vector3.new(c.x * FIELD, 23, c.z * FIELD)) * tilt
		c.rain.Rate = if c.free then FIELD_RATE * strength else 0
	end
	nearBox.CFrame = CFrame.new(eye + lead * 0.2 + camera.CFrame.LookVector * FLAT * 16 + Vector3.new(0, 11, 0)) * tilt
	near.Rate = if open and not low then NEAR_RATE * strength else 0
	for _, c in far do
		local out = Vector3.new(math.cos(c.angle), 0, math.sin(c.angle))
		c.part.CFrame = CFrame.lookAlong(eye + lead * 0.6 + out * 150 + Vector3.new(0, 48, 0), out) * CFrame.Angles(0, 0, 0)
		c.rain.Rate = if open and not low and camera.CFrame.LookVector:Dot(out) > -0.2 then FAR_RATE * strength else 0
	end
	mistBox.CFrame = CFrame.new(eye + lead * 1.5 - Vector3.new(0, 6, 0))
	mist.Rate = if open and not low then MIST_RATE * strength else 0
end

-- Wet road -------------------------------------------------------------------------------------------------------------
local wetStep = 0
local warned = false
local function updateRoad()
	local step = 0
	for i, w in WET do
		-- a step back only a little lower, or it would flicker between two
		if wet > w.at - (if i <= wetStep then 0.06 else 0) then
			step = i
		end
	end
	if workspace:GetAttribute("IsNight") == true then
		step = math.min(step, WET_NIGHT) -- the smooth steps mirror only the dark night sky: the road turns black
	end
	if step == wetStep then
		return
	end
	wetStep = step
	for _, material in WET_MATERIALS do
		local name = if step > 0 then WET[step].name .. material.Name else ""
		if name ~= "" and not MaterialService:GetMaterialVariant(material, name) then
			if not warned then
				warned = true
				warn("[WeatherController] no MaterialVariant", name, "- run tools/MakeWetRoads.luau in edit mode")
			end
			continue
		end
		MaterialService:SetBaseMaterialOverride(material, name)
	end
end

-- Splashes -------------------------------------------------------------------------------------------------------------
local splashes: { { at: Attachment, crown: ParticleEmitter, ring: ParticleEmitter } } = {}
local splashNext, splashDue = 1, 0
local RINGS = { [Enum.Material.Asphalt] = true, [Enum.Material.Pavement] = true, [Enum.Material.Water] = true, [Enum.Material.Concrete] = true }

local function buildSplashes()
	local holder = box("RainSplashes", Vector3.one)
	holder.CFrame = CFrame.identity
	for i = 1, 40 do
		local at = Instance.new("Attachment")
		at.Parent = holder
		local crown = Instance.new("ParticleEmitter")
		crown.Texture = LookAssets.RainSplash
		crown.FlipbookLayout, crown.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
		crown.Lifetime, crown.Speed = NumberRange.new(0.28, 0.4), NumberRange.new(0, 0)
		crown.Size, crown.Transparency = keys({ 0, 1.1, 0.4 }, { 1, 1.5, 0.5 }), keys({ 0, 0.25 }, { 0.7, 0.45 }, { 1, 1 })
		crown.LightInfluence, crown.LightEmission, crown.Brightness = 0.9, 0.1, 1.4
		crown.Rate, crown.Parent = 0, at
		local ring = Instance.new("ParticleEmitter")
		ring.Texture = LookAssets.RainRing
		ring.Orientation, ring.EmissionDirection = Enum.ParticleOrientation.VelocityPerpendicular, Enum.NormalId.Top -- lies flat
		ring.Lifetime, ring.Speed, ring.SpreadAngle = NumberRange.new(0.6, 0.9), NumberRange.new(0.02, 0.02), Vector2.zero
		ring.Size, ring.Transparency = keys({ 0, 0.1 }, { 1, 0.8, 0.25 }), keys({ 0, 0.55 }, { 0.5, 0.78 }, { 1, 1 })
		ring.LightInfluence, ring.LightEmission, ring.Brightness = 0.9, 0.1, 1.4
		ring.Rate, ring.Parent = 0, at
		splashes[i] = { at = at, crown = crown, ring = ring }
	end
end

local function updateSplashes(camera: Camera, lead: Vector3, dt: number)
	splashDue = math.min(splashDue + SPLASHES * amount * quality * dt, 5)
	local eye, look = camera.CFrame.Position, camera.CFrame.LookVector
	local front = math.atan2(look.Z, look.X)
	while splashDue >= 1 do
		splashDue -= 1
		local angle = front + (math.random() - 0.5) * 1.9
		local far = SPLASH_FROM + (SPLASH_TO - SPLASH_FROM) * math.random() ^ 1.4
		local hit = workspace:Raycast(eye + lead * 0.3 + Vector3.new(math.cos(angle) * far, 60, math.sin(angle) * far), Vector3.new(0, -110, 0), ground)
		if hit and hit.Normal.Y > 0.8 then
			local s = splashes[splashNext]
			splashNext = splashNext % #splashes + 1
			s.at.WorldPosition = hit.Position + Vector3.new(0, 0.06, 0)
			s.crown:Emit(1)
			if RINGS[hit.Material] then
				s.ring:Emit(1)
			end
		end
	end
end

-- Light on the road ------------------------------------------------------------------------------------------------------
type Shine = { a: Attachment, b: Attachment, beam: Beam, lamp: BasePart?, color: Color3, road: number, seen: boolean, level: number }
local shines: { Shine } = {}
local lamps: { BasePart } = {}
local found: { { lamp: BasePart, d: number } } = {}
local nearest: { [BasePart]: boolean } = {}
local lampAt, shineAt = 0, 0

local function buildShines()
	local holder = box("RainShine", Vector3.one)
	holder.CFrame = CFrame.identity
	for i = 1, SHINES do
		local a, b, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		a.Parent, b.Parent = holder, holder
		beam.Attachment0, beam.Attachment1 = a, b
		-- plain and faint: a soft picture shrinks to a puff or a dot along such a long, flat streak
		beam.Texture, beam.TextureMode, beam.TextureLength, beam.TextureSpeed = "", Enum.TextureMode.Stretch, 1, 0
		beam.FaceCamera, beam.Segments, beam.Brightness = true, 10, SHINE_LIGHT -- one segment would only read the transparency at both (clear) ends
		beam.LightEmission, beam.LightInfluence = 1, 0
		beam.Enabled = false
		beam.Parent = holder
		shines[i] = { a = a, b = b, beam = beam, color = Color3.new(1, 1, 1), road = 0, seen = false, level = 0 }
	end
end

-- Goes through the street lamps in small portions and keeps the nearest
local function findLamps(eye: Vector3)
	for _ = 1, 60 do
		lampAt += 1
		local lamp = lamps[lampAt]
		if lampAt > #lamps then
			table.sort(found, function(x, y)
				return x.d < y.d
			end)
			nearest = {}
			for i = 1, math.min(SHINES, #found) do
				nearest[found[i].lamp] = true
			end
			for _, s in shines do
				if s.lamp and nearest[s.lamp] then
					nearest[s.lamp] = nil -- keeps its streak
				elseif s.lamp and s.level < 0.02 then
					s.lamp = nil
				elseif s.lamp then
					s.seen = false -- fades out first
				end
			end
			for _, s in shines do
				local lampNew = next(nearest)
				if not s.lamp and lampNew then
					local light = lampNew:FindFirstChildWhichIsA("Light", true)
					s.lamp, s.seen, s.level = lampNew, false, 0
					s.color = if light then light.Color else lampNew:GetAttribute("NeonColor") or lampNew.Color
					nearest[lampNew] = nil
				end
			end
			lamps, lampAt, found = CollectionService:GetTagged("StreetLight") :: any, 0, {}
			return
		end
		if lamp:IsA("BasePart") and lamp.Parent and math.max(lamp.Size.X, lamp.Size.Z) < 30 and lamp:FindFirstChildWhichIsA("Light") then
			local d = (lamp.Position - eye).Magnitude
			if d < SHINE_RANGE then
				table.insert(found, { lamp = lamp, d = d })
			end
		end
	end
end

local function updateShines(camera: Camera, on: boolean, dt: number, now: number)
	local eye = camera.CFrame.Position
	if on then
		findLamps(eye)
	end
	shineAt = shineAt % SHINES + 1
	for i, s in shines do
		local lamp = s.lamp
		if not lamp or not lamp.Parent then
			s.lamp, s.level, s.beam.Enabled = nil, 0, false
			continue
		end
		local way = (lamp.Position - eye) * FLAT
		local d = way.Magnitude
		if i == shineAt and on then -- one lamp per frame: can it be seen, and how high is the road where it would mirror
			local high, c = lamp.Position.Y - s.road, eye.Y - s.road
			local part = if high > 1 and c > 0.3 then c / (c + high) else 0.3
			local hit = workspace:Raycast(eye + way * part + Vector3.new(0, 4, 0), Vector3.new(0, -50, 0), ground)
			local road = hit and hit.Normal.Y > 0.9 and (hit.Material == Enum.Material.Asphalt or hit.Material == Enum.Material.Pavement)
			if hit then
				s.road = hit.Position.Y
			end
			local toLamp = lamp.Position - eye
			local blocked = workspace:Raycast(eye, toLamp * 0.97, ground)
			s.seen = road == true and lamp.Position.Y > s.road + 3 and eye.Y > s.road + 0.5
				and (blocked == nil or (blocked.Position - lamp.Position).Magnitude < 8) -- its own pole or shade doesn't count
		end
		local goal = if on and s.seen then wet * math.clamp(1.3 - d / SHINE_RANGE * 1.3, 0, 1) else 0
		s.level += (goal - s.level) * math.min(1, dt * 4)
		s.beam.Enabled = s.level > 0.02 and d > 3
		if s.beam.Enabled then
			local c, high = math.max(eye.Y - s.road, 0.5), math.max(lamp.Position.Y - s.road, 1)
			-- a wet road smears the mirror image of a lamp into a long streak: from the mirror point out to below the lamp
			local near = c / (c + high)
			-- lifted a little more with distance: flat on the road the far part loses against the road's depth
			local base = eye * FLAT + Vector3.new(0, s.road + 0.3, 0)
			local from, to = math.max(near - 0.04, 0.02), 0.93
			s.a.WorldPosition = base + way * from + Vector3.new(0, d * from * 0.014, 0)
			s.b.WorldPosition = base + way * to + Vector3.new(0, d * to * 0.014, 0)
			local trouble = 1 + 0.16 * math.noise(now * 5, i * 7.3) * (1 + amount) -- drops disturb it
			s.beam.Width0, s.beam.Width1 = (1.2 + d * 0.005) * trouble, (2 + d * 0.012) * trouble
			s.beam.Color = ColorSequence.new(s.color)
			local clear = 1 - (1 - SHINE_CLEAR) * s.level
			s.beam.Transparency = keys({ 0, 1 }, { 0.08, clear }, { 0.55, clear + (1 - clear) * 0.35 }, { 1, 1 })
		end
	end
end

-- Spray ------------------------------------------------------------------------------------------------------------------
local sprays: { [Model]: { at: Attachment, spray: ParticleEmitter } } = {}
local function updateSpray(camera: Camera, low: boolean)
	local folder = workspace:FindFirstChild("Cars")
	local list = {}
	if folder and wet > 0.2 then
		for _, model in folder:GetChildren() do
			local primary = model:IsA("Model") and model.PrimaryPart
			if primary then
				local speed = (primary.AssemblyLinearVelocity * FLAT).Magnitude
				local d = (primary.Position - camera.CFrame.Position).Magnitude
				if speed > SPRAY_FROM and d < SPRAY_RANGE then
					table.insert(list, { model = model, primary = primary, speed = speed, d = d })
				end
			end
		end
		table.sort(list, function(a, b)
			return a.d < b.d
		end)
	end
	local used = {}
	for i = 1, math.min(#list, if low then 1 else SPRAY_CARS) do
		local c = list[i]
		local s = sprays[c.model]
		if not s then
			local at = Instance.new("Attachment")
			at.Name = "RainSpray"
			at.Position = Vector3.new(0, -0.9, 5.4) -- behind the rear axle, just above the road
			local e = Instance.new("ParticleEmitter")
			e.Texture = LookAssets.TyreSmoke
			e.FlipbookLayout, e.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
			e.Color = ColorSequence.new(rgb(206, 214, 226))
			e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Back, Vector2.new(14, 38)
			e.Size = keys({ 0, 1.2, 0.4 }, { 0.4, 4, 1 }, { 1, 7, 1.5 })
			e.Transparency = keys({ 0, 0.85 }, { 0.15, 0.72 }, { 0.5, 0.86 }, { 1, 1 })
			e.Lifetime, e.Speed = NumberRange.new(0.5, 1), NumberRange.new(4, 10)
			e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-60, 60)
			e.Acceleration, e.Drag, e.VelocityInheritance = Vector3.new(0, 2, 0), 2, 0.35
			e.LightInfluence, e.LightEmission, e.Rate = 1, 0, 0 -- red behind the brake lamps, white in headlights
			e.Parent = at
			at.Parent = c.primary
			s = { at = at, spray = e }
			sprays[c.model] = s
		end
		used[c.model] = true
		local fast = math.clamp((c.speed - SPRAY_FROM) / (SPRAY_FULL - SPRAY_FROM), 0.1, 1)
		s.spray.Rate = if c.primary.CFrame.UpVector.Y > 0.6 then SPRAY_RATE * wet * fast * quality * (if low then 0.3 else 1) else 0
	end
	for model, s in sprays do
		if not model.Parent then
			sprays[model] = nil
		elseif not used[model] then
			s.spray.Rate = 0
		end
	end
end

-- Sound ------------------------------------------------------------------------------------------------------------------
local sound: Sound? = nil
local muffle: EqualizerSoundEffect
local function buildSound()
	local s = Instance.new("Sound")
	s.Name, s.SoundId, s.Looped, s.Volume = "Rain", LookAssets.RainSound, true, 0
	muffle = Instance.new("EqualizerSoundEffect")
	muffle.HighGain, muffle.MidGain, muffle.LowGain = 0, 0, 0
	muffle.Parent = s
	s.Parent = SoundService
	sound = s
end
local function updateSound(dt: number)
	if sound then
		sound.Volume = SOUND * amount * Settings.Get("EffectsVolume") * (if open then 1 else 0.55)
		muffle.HighGain += ((if open then 0 else -22) - muffle.HighGain) * math.min(1, dt * 4)
		if sound.Playing ~= (sound.Volume > 0.01) then
			sound.Playing = sound.Volume > 0.01
		end
	end
end

local function wanted(): boolean
	return workspace:GetAttribute("Raining") == true and Settings.Get("RainEffects") == true
end

local function update(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	frame += (dt - frame) * 0.03
	if amount == 0 and wet == 0 then
		dryFrame = frame -- what this screen manages without rain: only what the rain costs on top of it thins the rain
	end
	quality = math.clamp(quality + (if frame > math.max(1 / SLOW, dryFrame * 1.1) then -0.1 else 0.03) * dt, 0.35, 1)
	local rain = wanted() and LookController.Cloudy() -- first the clouds
	amount = math.clamp(amount + (if rain then dt / RAIN_IN else -dt / RAIN_OUT), 0, 1)
	wet = math.clamp(wet + (if amount > 0.3 then dt * amount / WET_TIME elseif amount == 0 then -dt / DRY_TIME else 0), 0, 1)
	if Settings.Get("RainEffects") ~= true then
		amount, wet = 0, 0
	end
	updateRoad()
	local low = Settings.Get("LowEffects") == true
	local night = workspace:GetAttribute("IsNight") == true
	local now = workspace:GetServerTimeNow() % 86400
	local character = player.Character
	local body = character and character.PrimaryPart
	local lead = if body then body.AssemblyLinearVelocity * FLAT else Vector3.zero
	updateSound(dt)
	if amount == 0 and wet == 0 then
		if root.Parent then
			updateRain(camera, lead, low, now) -- sets every rate to 0
			updateShines(camera, false, 1, now)
			updateSpray(camera, low)
			root.Parent = nil
		end
		return
	end
	root.Parent = workspace
	local cars = workspace:FindFirstChild("Cars") :: any
	overhead.FilterDescendantsInstances = { cars, character :: any }
	ground.FilterDescendantsInstances = { cars, character :: any }
	updateRain(camera, lead, low, now)
	if amount > 0.1 and not low and LookAssets.RainSplash ~= "" then
		updateSplashes(camera, lead, dt)
	end
	updateShines(camera, night and not low, dt, now)
	updateSpray(camera, low)
end

function WeatherController.Start()
	if LookAssets.RainGroup == "" then
		return
	end
	root = Instance.new("Folder")
	root.Name = "Rain"
	buildRain()
	buildSplashes()
	buildShines()
	if LookAssets.RainSound ~= "" then
		buildSound()
	end
	task.wait(1) -- the other controllers have started
	if wanted() then -- joined in the middle of a shower
		LookController.SetRain(true, true)
		amount, wet = 1, 1
	end
	RunService:BindToRenderStep("Weather", Enum.RenderPriority.Camera.Value + 3, update)
	while true do
		task.wait(0.5)
		if wanted() ~= LookController.Cloudy() and (wanted() or amount == 0) then
			LookController.SetRain(wanted())
		end
	end
end

function WeatherController._State() -- tests
	return { amount = amount, wet = wet, step = wetStep, quality = quality, cloudy = LookController.Cloudy() }
end

return WeatherController
