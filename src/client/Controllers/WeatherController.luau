-- Rain on this screen (owner, 2 Jan 2027; his keywords: Assets/Look/KEYWORDS_RAIN.md). The server only says whether it rains
-- (workspace attribute Raining, LightingService); how a car drives never changes. In this order: haze and clouds
-- (LookController.SetRain), rain, the road gets wet over WET_TIME; then the rain stops, the sky clears, the road dries.
--   rain     3 x 3 fields round the camera, each only where nothing is overhead: so it is dry in a tunnel and you still see
--            the rain outside; single drops close by; far curtains. One strength for everybody (server time), with gusts
--   road     all asphalt and pavement gets a wet material at once: MaterialService override with the MaterialVariants that
--            tools/MakeWetRoads.luau made. One step only, in the haze at the start: every switch redraws all roads
--            (and the dark road parts a lighter grey, in portions: ROAD_WET)
--   splash   splashes and ripples where a ray from above meets ground or roof
--   shine    street lamps and neon signs reflected in the road. Roblox has no such reflections, so each is drawn where a wet
--            road shows it: under the lamp, towards you, as wide as the eye sees it at any distance (a streak that gets
--            wider towards you looks like paint: owner, 2 Jan), broken up by the ripples, with a faint glow round it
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
local LAMPS, SIGNS, SHINE_RANGE, SHINE_AHEAD = 10, 12, 260, 0.2 -- reflections at once: street lamps, neon signs; cos of the widest angle off your view
local SIGN_WIDE, SIGN_KEEP = 0.3, 1.35 -- widest reflection of a big sign or shopfront (radians); a sign that is shown counts this much more, or they'd jump about
local SHINE_ANGLE, SIGN_ANGLE, GLOW_WIDE = 0.07, 0.11, 4.2 -- width as the eye sees it (radians); the glow is so much wider
local SHINE_STRONG, GLOW_STRONG, SHINE_LIGHT, SHINE_TILE = 0.8, 0.17, 1.15, 16 -- opacity; light; studs per repeat of the ripples
local SPRAY_RATE, SPRAY_FROM, SPRAY_FULL, SPRAY_CARS, SPRAY_RANGE = 75, 25, 130, 6, 180
local MIST_RATE, SLOW, SOUND = 3, 42, 0.45
local WET_FROM, WET_UNTIL = 0.2, 0.08 -- the road turns wet above the first, dry below the second
local WET_MATERIALS = { Enum.Material.Asphalt, Enum.Material.Pavement }
-- The wet pictures are multiplied by the part's own colour; the roads are #1c1c20 (11 %), so wet they went black at night.
-- While wet they are this grey on this screen only, changed a portion per frame (all at once: ~350 ms for 30 000 parts)
local ROAD_DRY, ROAD_WET, ROAD_BATCH = Color3.fromHex("1c1c20"), Color3.fromHex("545456"), 2500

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
	e.LightInfluence, e.LightEmission, e.Brightness = 0.9, 0.12, 1.1 -- dark at night, lit up near a lamp or headlight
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
local wetStep = 0 -- 0 dry, 1 wet
local warned = false
local grains: { Part } = {}
local roads: { BasePart } = {}
local roadAt, roadWet = 1, false
local function setRoad(on: boolean)
	roadWet, roadAt = on, 1
	for _, material in WET_MATERIALS do
		local name = if on then "Wet" .. material.Name else ""
		if on and not MaterialService:GetMaterialVariant(material, name) then
			if not warned then
				warned = true
				warn("[WeatherController] no MaterialVariant", name, "- run tools/MakeWetRoads.luau in edit mode")
			end
			continue
		end
		MaterialService:SetBaseMaterialOverride(material, name)
	end
end
local function updateRoad()
	local step = if wet > WET_FROM then 1 elseif wet < WET_UNTIL then 0 else wetStep
	if step ~= wetStep then
		wetStep = step
		setRoad(step == 1)
	end
	if roadAt > #roads then
		return
	end
	local colour = if roadWet then ROAD_WET else ROAD_DRY
	for _ = 1, ROAD_BATCH do
		local road = roads[roadAt]
		if not road then
			break
		end
		if road.Parent then
			road.Color = colour
		end
		roadAt += 1
	end
	if roadAt > #roads then -- a whole pass done: forget the parts streamed away meanwhile
		local kept = {}
		for _, road in roads do
			if road.Parent then
				table.insert(kept, road)
			end
		end
		roads, roadAt = kept, #kept + 1
	end
end

local function isRoad(p: Instance): boolean
	return p:IsA("BasePart") and p.Material == Enum.Material.Asphalt and (p.Color == ROAD_DRY or p.Color == ROAD_WET)
end
-- Finds the road parts in small portions after the start (the whole city at once: ~200 ms), and the ones streamed in later
local function findRoads()
	local city = workspace:WaitForChild("City", 60)
	if not city then
		return
	end
	city.DescendantAdded:Connect(function(p)
		if isRoad(p) then
			table.insert(roads, p :: BasePart);
			(p :: BasePart).Color = if roadWet then ROAD_WET else ROAD_DRY
		end
	end)
	local stack, seen = { city }, 0
	while #stack > 0 do
		for _, child in (table.remove(stack) :: Instance):GetChildren() do
			if isRoad(child) then
				table.insert(roads, child :: BasePart);
				(child :: BasePart).Color = if roadWet then ROAD_WET else ROAD_DRY
			end
			table.insert(stack, child)
			seen += 1
			if seen % 3000 == 0 then
				task.wait()
			end
		end
	end
end

-- The wet pictures are loaded while the game starts, or the first shower would stall the screen
local function loadRoad()
	local list = {}
	for _, material in WET_MATERIALS do
		local v = MaterialService:GetMaterialVariant(material, "Wet" .. material.Name)
		if v then
			table.insert(list, v :: any)
			for _, map in { "ColorMap", "NormalMap", "RoughnessMap" } do
				local ok, id = pcall(function()
					return (v :: any)[map]
				end)
				if ok and typeof(id) == "string" and id ~= "" then
					table.insert(list, id)
				end
			end
			-- a grain of it always near the camera keeps the pictures in memory
			local grain = Instance.new("Part")
			grain.Name, grain.Size, grain.Anchored = "WetSample", Vector3.one * 0.05, true
			grain.CanCollide, grain.CanQuery, grain.CanTouch, grain.CastShadow = false, false, false, false
			grain.Material, grain.MaterialVariant = material, v.Name
			grain.Parent = workspace
			table.insert(grains, grain)
		end
	end
	task.spawn(function()
		game:GetService("ContentProvider"):PreloadAsync(list)
	end)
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
type Source = { key: Instance, pos: Vector3, size: number, color: Color3, sign: boolean, d: number, score: number, side: number }
type Shine = { a: Attachment, b: Attachment, core: Beam, glow: Beam, sign: boolean, lamp: Instance?, pos: Vector3, size: number, color: Color3, road: number,
	seen: boolean, level: number, leaving: boolean }
local shines: { Shine } = {}
local lamps: { Instance } = {}
local found: { Source } = {}
local lampAt, shineAt = 0, 0
local WARM = rgb(255, 214, 160)

local function shineBeam(parent: BasePart, a: Attachment, b: Attachment, texture: string, wrap: boolean): Beam
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a, b
	beam.Texture, beam.TextureSpeed = texture, 0
	beam.TextureMode, beam.TextureLength = if wrap then Enum.TextureMode.Wrap else Enum.TextureMode.Stretch, if wrap then SHINE_TILE else 1
	beam.FaceCamera, beam.Segments, beam.Brightness = true, 12, SHINE_LIGHT -- one segment would only read the (clear) ends
	beam.LightEmission, beam.LightInfluence = 1, 0
	beam.Enabled = false
	beam.Parent = parent
	return beam
end

local function buildShines()
	local holder = box("RainShine", Vector3.one)
	holder.CFrame = CFrame.identity
	for i = 1, LAMPS + SIGNS do
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = holder, holder
		local own = LookAssets.RainShine ~= ""
		shines[i] = { a = a, b = b, core = shineBeam(holder, a, b, if own then LookAssets.RainShine else LookAssets.LightShaft, own),
			glow = shineBeam(holder, a, b, LookAssets.LightShaft, false), sign = i > LAMPS,
			color = WARM, pos = Vector3.zero, size = 1, road = 0, seen = false, level = 0, leaving = false }
	end
end

-- The colour it throws on the road: clear, never a harsh white
local function shineColor(lamp: BasePart): Color3
	local light = lamp:FindFirstChildWhichIsA("Light")
	local neon = lamp:GetAttribute("NeonColor")
	local c: Color3 = if typeof(neon) == "Color3" then neon elseif light then light.Color else lamp.Color
	local h, sat = c:ToHSV()
	return if sat < 0.2 then WARM else Color3.fromHSV(h, math.min(1, sat * 1.15), 1)
end

-- One light that the road can show: a street lamp, a neon sign or the shopfront of a house (tag TokyoShop, attribute Shop)
local function sourceOf(inst: Instance, eye: Vector3, look: Vector3): Source?
	local pos: Vector3, size, area, color, sign = nil :: any, 1, 1, WARM, true
	local sat = 0.35
	if inst:IsA("BasePart") then
		pos = inst.Position
		size = math.max(inst.Size.X, inst.Size.Z)
		sign = inst:FindFirstChildWhichIsA("Light") == nil
		if size > (if sign then 90 else 45) then
			return nil
		end
		if sign then
			local neon = inst:GetAttribute("NeonColor")
			if typeof(neon) ~= "Color3" then
				return nil
			end
			local _, vivid, value = neon:ToHSV()
			if value < 0.3 then
				return nil -- dark letters throw nothing
			end
			sat = vivid
			area = math.max(inst.Size.X * inst.Size.Y, inst.Size.Z * inst.Size.Y, inst.Size.X * inst.Size.Z)
		end
		color = shineColor(inst)
	else
		local at = inst:GetAttribute("Shop")
		if typeof(at) ~= "Vector3" then
			return nil
		end
		pos, size, area = at, 12, 110
	end
	local way = (pos - eye) * FLAT
	local d = (pos - eye).Magnitude
	local flat = way.Magnitude
	-- only what lies ahead: the nearest signs are often behind you, and then none was left for the street in front
	if d > SHINE_RANGE or flat < 1 or (d > 12 and way.Unit:Dot(look) < SHINE_AHEAD) then
		return nil
	end
	local side = math.atan2(look.X * way.Z - look.Z * way.X, look:Dot(way))
	local score = if sign then math.sqrt(math.clamp(area, 4, 600)) * (0.6 + 1.2 * sat) / (d + 15) else 1 / d
	return { key = inst, pos = pos, size = size, color = color, sign = sign, d = d, score = score, side = side }
end

-- Lamps: the nearest. Signs: the strongest in each of as many directions as there are places, so that colour lies over the
-- whole road and not all in one spot; places left over go to the next strongest that aren't right beside one already taken.
local function pick(list: { Source }, shown: { [Instance]: boolean }): { [Instance]: Source }
	local chosen: { [Instance]: Source } = {}
	for _, f in list do
		if shown[f.key] then
			f.score *= SIGN_KEEP
		end
	end
	table.sort(list, function(x, y)
		return x.score > y.score
	end)
	local lampsLeft, signsLeft = LAMPS, SIGNS
	local taken: { [number]: boolean } = {}
	for _, f in list do
		if not f.sign then
			if lampsLeft > 0 then
				lampsLeft -= 1
				chosen[f.key] = f
			end
		elseif signsLeft > 0 then
			local direction = math.floor((f.side + 1.2) / 2.4 * SIGNS)
			if not taken[direction] then
				taken[direction] = true
				signsLeft -= 1
				chosen[f.key] = f
			end
		end
	end
	for _, f in list do
		if signsLeft <= 0 then
			break
		end
		if f.sign and not chosen[f.key] then
			local free = true
			for _, c in chosen do
				if c.sign and (c.pos - f.pos).Magnitude < 14 then
					free = false
					break
				end
			end
			if free then
				signsLeft -= 1
				chosen[f.key] = f
			end
		end
	end
	return chosen
end

-- Goes through the lamps and signs in small portions
local function findLamps(eye: Vector3, look: Vector3)
	for _ = 1, 120 do
		lampAt += 1
		if lampAt > #lamps then
			local shown: { [Instance]: boolean } = {}
			for _, s in shines do
				if s.lamp and not s.leaving then
					shown[s.lamp] = true
				end
			end
			local chosen = pick(found, shown)
			for _, s in shines do
				if s.lamp then
					s.leaving = chosen[s.lamp] == nil -- fades out first
					chosen[s.lamp] = nil
				end
			end
			for key, f in chosen do
				for _, s in shines do
					if s.sign == f.sign and (not s.lamp or (s.leaving and s.level < 0.02)) then
						s.lamp, s.pos, s.size, s.color = key, f.pos, f.size, f.color
						s.seen, s.level, s.leaving = false, 0, false
						break
					end
				end
			end
			table.clear(lamps)
			for _, tag in { "StreetLight", "NeonSign", "TokyoShop" } do
				for _, lamp in CollectionService:GetTagged(tag) do
					table.insert(lamps, lamp)
				end
			end
			lampAt, found = 0, {}
			return
		end
		local lamp = lamps[lampAt]
		local f = lamp.Parent and sourceOf(lamp, eye, look)
		if f then
			table.insert(found, f)
		end
	end
end

local WET_GROUND = { [Enum.Material.Asphalt] = true, [Enum.Material.Pavement] = true, [Enum.Material.Concrete] = true }

local function updateShines(camera: Camera, on: boolean, dt: number, now: number)
	local eye = camera.CFrame.Position
	if on then
		local look = camera.CFrame.LookVector * FLAT
		findLamps(eye, if look.Magnitude > 0.01 then look.Unit else Vector3.zAxis)
	end
	shineAt = shineAt % #shines + 2 -- two per frame
	for i, s in shines do
		local lamp = s.lamp
		if not lamp or not lamp.Parent then
			s.lamp, s.level, s.core.Enabled, s.glow.Enabled = nil, 0, false, false
			continue
		end
		local way = (s.pos - eye) * FLAT
		local d = way.Magnitude
		if (i == shineAt or i == shineAt - 1) and on then -- can it be seen, and how high is the road where it would mirror
			local high, c = s.pos.Y - s.road, eye.Y - s.road
			local part = if high > 1 and c > 0.3 then c / (c + high) else 0.3
			local hit = workspace:Raycast(eye + way * part + Vector3.new(0, 4, 0), Vector3.new(0, -50, 0), ground)
			-- the expressway and its ramps are concrete "Deck" parts
			local road = hit and hit.Normal.Y > 0.9 and (WET_GROUND[hit.Material] == true or hit.Instance.Name == "Deck")
			if hit then
				s.road = hit.Position.Y
			end
			local blocked = workspace:Raycast(eye, (s.pos - eye) * 0.97, ground)
			local own = math.max(8, s.size / 2 + 6) -- its own pole, shade or wall doesn't count
			s.seen = road == true and s.pos.Y > s.road + 3 and eye.Y > s.road + 0.5
				and (blocked == nil or (blocked.Position - s.pos).Magnitude < own)
		end
		local goal = if on and s.seen and not s.leaving then wet * math.clamp(1.3 - d / SHINE_RANGE * 1.3, 0, 1) else 0
		s.level += (goal - s.level) * math.min(1, dt * 4)
		local shown = s.level > 0.02 and d > 3
		s.core.Enabled, s.glow.Enabled = shown, shown
		if shown then
			local c, high = math.max(eye.Y - s.road, 0.5), math.max(s.pos.Y - s.road, 1)
			-- brightest where a mirror would show the lamp; the rough wet road draws it out towards you and towards the lamp
			local mirror = c / (c + high)
			local from, to = math.max(mirror * 0.45, 0.02), math.min(0.93, mirror + (1 - mirror) * 0.6)
			local m = math.clamp((mirror - from) / (to - from), 0.1, 0.8)
			-- lifted a little more with distance: flat on the road the far part loses against the road's depth
			local base = eye * FLAT + Vector3.new(0, s.road + 0.2, 0)
			s.a.WorldPosition = base + way * from + Vector3.new(0, d * from * 0.014, 0)
			s.b.WorldPosition = base + way * to + Vector3.new(0, d * to * 0.014, 0)
			local seenAs = if s.sign then math.clamp(s.size / d * 0.8, SIGN_ANGLE, SIGN_WIDE) else SHINE_ANGLE
			local angle = seenAs * (1 + 0.1 * math.noise(now * 3, i * 7.3) * (1 + amount)) -- drops disturb it
			local w0, w1 = math.clamp(d * from * angle, 0.5, if s.sign then 24 else 14), math.clamp(d * to * angle, 0.5, if s.sign then 24 else 14)
			local thin = if s.sign then (SIGN_ANGLE / seenAs) ^ 0.4 else 1 -- the same light over more road
			s.core.Width0, s.core.Width1 = w0, w1
			s.glow.Width0, s.glow.Width1 = w0 * GLOW_WIDE, w1 * GLOW_WIDE
			local color = ColorSequence.new(s.color)
			s.core.Color, s.glow.Color = color, color
			local function profile(strong: number): NumberSequence
				local v = strong * s.level * thin
				return keys({ 0, 1 }, { m * 0.5, 1 - v * 0.42 }, { m, 1 - v }, { m + (1 - m) * 0.4, 1 - v * 0.45 }, { 1, 1 })
			end
			s.core.Transparency, s.glow.Transparency = profile(SHINE_STRONG), profile(GLOW_STRONG)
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
	for i, g in grains do
		g.CFrame = camera.CFrame * CFrame.new(i * 0.2, -6, -9) -- just below the picture
	end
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
	loadRoad()
	task.spawn(findRoads)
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

WeatherController._Pick = pick -- tests

function WeatherController._State() -- tests
	return { amount = amount, wet = wet, step = wetStep, quality = quality, cloudy = LookController.Cloudy() }
end

return WeatherController
