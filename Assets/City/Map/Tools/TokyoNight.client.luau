--!nocheck
-- Shinbaya at night, on this screen only. (1) Rooms, shops and signs of the new fronts glow at night and are dim by day; they come on one after another at dusk. (2) A few lights travel
-- with the player and stand in the nearest shopfronts, so that warm light falls on pavement and cars; nothing is made while driving. (3) The air of the district: darker between the
-- lights, less colour over everything, a little haze in the distance. The game's own look (day, night, rain, the player's setting) stays the base, here it is only changed a little.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes, also while playing: On, Lights, Mood (0 to 1).
local CS, Run, RS, Lighting = game:GetService("CollectionService"), game:GetService("RunService"), game:GetService("ReplicatedStorage"), game:GetService("Lighting")
for name, value in { On = true, Lights = true, Mood = 1 } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local touch = game:GetService("UserInputService").TouchEnabled
local DAY, DUSK, PER_FRAME = 0.35, 24, 24 -- [TUNE] glow by day; seconds until all are on; most changes in one frame
local POOL, REACH, RATE = if touch then 6 else 12, 190, 0.3
local X0, Z0, X1, Z1, FADE = 600, -350, 2800, 2250, 300 -- the district
-- 1. glow
local night = workspace:GetAttribute("IsNight") == true
local lit, queue, pace = {}, {}, 0 -- pace: how many change in a second, so that DUSK holds with few and with many
local function goal()
	return if night then RS:GetAttribute("TokyoNight") or 0.9 else DAY
end
local function set(p)
	local s = p:FindFirstChildOfClass("SurfaceAppearance")
	if s then
		s.EmissiveStrength = goal()
	end
end
local function add(p)
	lit[p] = true
	set(p)
end
CS:GetInstanceAddedSignal("TokyoLit"):Connect(function(p)
	task.defer(add, p) -- its surface may arrive a moment later
end)
CS:GetInstanceRemovedSignal("TokyoLit"):Connect(function(p)
	lit[p] = nil
end)
for _, p in CS:GetTagged("TokyoLit") do
	add(p)
end
workspace:GetAttributeChangedSignal("IsNight"):Connect(function()
	night = workspace:GetAttribute("IsNight") == true
	table.clear(queue)
	for p in lit do
		table.insert(queue, p)
	end
	pace = math.max(#queue, 200) / DUSK
	for i = #queue, 2, -1 do -- any order
		local k = math.random(i)
		queue[i], queue[k] = queue[k], queue[i]
	end
end)
local due = 0
-- 2. lights in the shops
local shops, holder = {}, Instance.new("Folder")
local function shop(m)
	local at = m:GetAttribute("Shop")
	if at then
		shops[m] = at
	end
end
CS:GetInstanceAddedSignal("TokyoShop"):Connect(shop)
CS:GetInstanceRemovedSignal("TokyoShop"):Connect(function(m)
	shops[m] = nil
end)
for _, m in CS:GetTagged("TokyoShop") do
	shop(m)
end
local TONES = { Color3.fromRGB(255, 190, 118), Color3.fromRGB(255, 206, 148), Color3.fromRGB(255, 222, 184), Color3.fromRGB(255, 190, 118), Color3.fromRGB(226, 232, 240) } -- mostly warm
holder.Name = "TokyoLights"
local lamps = {}
for i = 1, POOL do
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency, p.Size = true, false, false, false, false, 1, Vector3.one
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Shadows, l.Enabled, l.Parent = 30, 0, false, false, p
	p.Parent = holder
	lamps[i] = { part = p, light = l, now = 0 }
end
holder.Parent = workspace
local function choose(camera, inside)
	local near = {}
	if inside and night and script:GetAttribute("Lights") then
		local eye, look = camera.Position, camera.LookVector
		for _, at in shops do
			local d = at - eye
			local far = d.Magnitude
			if far < REACH and (far < 50 or d:Dot(look) > 0) then
				table.insert(near, { at, far })
			end
		end
		table.sort(near, function(a, b)
			return a[2] < b[2]
		end)
	end
	local want = {}
	for i = 1, math.min(POOL, #near) do
		want[near[i][1]] = true
	end
	for _, q in lamps do
		q.stay = q.at ~= nil and want[q.at] == true
		if q.stay then
			want[q.at] = nil
		end
	end
	for _, q in lamps do
		if not q.stay and q.now <= 0.01 then
			local at = next(want)
			if at then
				want[at] = nil
				q.at, q.stay = at, true
				q.part.Position = at
				q.light.Color = TONES[(math.floor(at.X) * 7 + math.floor(at.Z)) % #TONES + 1]
			end
		end
	end
end
-- Pavers: the rain swaps the ground material Pavement for a wet one, but a part with a variant of its own doesn't follow. So while the wet one is set, the pavers give theirs back.
local MS = game:GetService("MaterialService")
local pavers, paveQueue, wet, paveClock = {}, {}, false, 0
local function pave(p)
	p.MaterialVariant = if wet then "" else "TokyoPavers"
	p.Color = (if wet then p:GetAttribute("WetColor") else p:GetAttribute("DryColor")) or p.Color
end
CS:GetInstanceAddedSignal("TokyoPave"):Connect(function(p)
	pavers[p] = true
	if wet then
		pave(p)
	end
end)
CS:GetInstanceRemovedSignal("TokyoPave"):Connect(function(p)
	pavers[p] = nil
end)
for _, p in CS:GetTagged("TokyoPave") do
	pavers[p] = true
end
local function stepPave(dt)
	paveClock += dt
	if paveClock > 0.5 then
		paveClock = 0
		-- without an override Roblox answers "Pavement", not "": only a variant that exists counts
		local now = MS:GetMaterialVariant(Enum.Material.Pavement, MS:GetBaseMaterialOverride(Enum.Material.Pavement)) ~= nil
		if now ~= wet then
			wet = now
			table.clear(paveQueue)
			for p in pavers do
				table.insert(paveQueue, p)
			end
		end
	end
	for _ = 1, math.min(80, #paveQueue) do
		local p = table.remove(paveQueue)
		if pavers[p] then
			pave(p)
		end
	end
end
-- Traffic signals: all from the same clock, so every player sees the same. 40 s: one street green 15, amber 3, all red 2, then the other
local signals, signalClock = {}, 0
CS:GetInstanceAddedSignal("TokyoSignal"):Connect(function(m)
	signals[m] = ""
end)
CS:GetInstanceRemovedSignal("TokyoSignal"):Connect(function(m)
	signals[m] = nil
end)
for _, m in CS:GetTagged("TokyoSignal") do
	signals[m] = ""
end
local function stepSignals(dt)
	signalClock += dt
	if signalClock < 0.25 then
		return
	end
	signalClock = 0
	local time = workspace:GetServerTimeNow()
	for m, was in signals do
		local t = (time + (m:GetAttribute("Start") or 0) + 20 * (m:GetAttribute("Phase") or 0)) % 40
		local now = if t < 15 then "Signal_Green" elseif t < 18 then "Signal_Amber" else "Signal_Red"
		if now ~= was then
			local all = true
			for _, name in { "Signal_Green", "Signal_Amber", "Signal_Red" } do
				local p = m:FindFirstChild(name)
				if p then
					p.Transparency = if name == now then 0 else 1
				else
					all = false -- not streamed in yet
				end
			end
			if all then
				signals[m] = now
			end
		end
	end
end
-- Steam from the drains, only near the camera
local steamClock = 0
local function stepSteam(dt)
	steamClock += dt
	if steamClock > 0.7 then
		steamClock = 0
		local eye = workspace.CurrentCamera.CFrame.Position
		for _, p in CS:GetTagged("TokyoSteam") do
			local e = p:FindFirstChildOfClass("ParticleEmitter")
			if e then
				e.Enabled = (p.Position - eye).Magnitude < 170
			end
		end
	end
end
-- 3. air: a factor on what the game shows, so day, night, rain and the player's choice stay
local air = Lighting:FindFirstChildOfClass("Atmosphere") or Lighting:WaitForChild("Atmosphere")
local base, mine = {}, {}
local function scale(c, r, g, b)
	return Color3.new(math.clamp(c.R * r, 0, 1), math.clamp(c.G * g, 0, 1), math.clamp(c.B * b, 0, 1))
end
local LOOK = {
	{ Lighting, "Ambient", function(c) return scale(c, 0.95, 0.90, 1.00) end },
	{ Lighting, "OutdoorAmbient", function(c) return scale(c, 0.88, 0.86, 1.02) end },
	{ air, "Haze", function(x) return x + 0.7 end },
	{ air, "Density", function(x) return math.min(x + 0.03, 0.42) end },
}
for _, q in LOOK do
	q.key = q[1].ClassName .. q[2]
	base[q.key] = q[1][q[2]]
end
local grade = Instance.new("ColorCorrectionEffect")
grade.Name, grade.Enabled, grade.Parent = "TokyoGrade", false, Lighting
local now, was, clock = 0, false, 0
Run:BindToRenderStep("TokyoNight", Enum.RenderPriority.Camera.Value + 6, function(dt)
	stepPave(dt)
	stepSignals(dt)
	stepSteam(dt)
	if #queue > 0 then
		due = math.min(due + dt * pace, PER_FRAME)
		while due >= 1 and #queue > 0 do
			due -= 1
			local p = table.remove(queue)
			if lit[p] then
				set(p)
			end
		end
	end
	local camera = workspace.CurrentCamera.CFrame
	local x, z = camera.X, camera.Z
	local dx, dz = math.max(X0 - x, x - X1, 0), math.max(Z0 - z, z - Z1, 0)
	local w = math.clamp(1 - math.sqrt(dx * dx + dz * dz) / FADE, 0, 1)
	local on = script:GetAttribute("On")
	clock += dt
	if clock > RATE then
		clock = 0
		choose(camera, on and w > 0)
	end
	for _, q in lamps do
		local k = math.clamp((if q.stay then 1 else 0) - q.now, -dt * 2.5, dt * 2.5)
		if k ~= 0 then
			q.now += k
			q.light.Brightness = 1.15 * q.now -- [TUNE]
			q.light.Enabled = q.now > 0.01
		end
	end
	local target = if on and night then w * script:GetAttribute("Mood") else 0
	now += math.clamp(target - now, -dt * 0.5, dt * 0.5)
	if now <= 0.002 and not was then
		return
	end
	local m = if now <= 0.002 then 0 else now
	was = m > 0
	for _, q in LOOK do
		local v = q[1][q[2]]
		if v ~= mine[q.key] then -- someone else set it: the new base
			base[q.key] = v
		end
		local b = base[q.key]
		local g = q[3](b)
		local s = if m == 0 then b elseif typeof(b) == "number" then b + (g - b) * m else b:Lerp(g, m)
		if s ~= v then
			q[1][q[2]] = s
		end
		mine[q.key] = if m == 0 then nil else q[1][q[2]]
	end
	grade.Enabled = was
	grade.Saturation, grade.Contrast, grade.TintColor = -0.10 * m, 0.05 * m, Color3.new(1, 1, 1):Lerp(Color3.fromRGB(255, 250, 244), m)
end)
