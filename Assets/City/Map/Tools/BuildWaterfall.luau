--!strict
-- Ryusei Falls (map M1e 2c), greybox. Run in EDIT mode in CarGame_MapV2 AFTER BuildMarkers (it rebuilds
-- workspace.City.Markers, which would delete this). Reads markers.json → waterfall from ServerStorage.MapV2Data.
-- Builds workspace.City.Markers.Waterfall (tag MapV2Water): two overlapping water sheets from `top` to `bottom`
-- facing south with a scrolling texture, a mist emitter and a looping sound at the bottom. Terrain is not touched.
-- M1i: the mountain stream above it (waterfall.spring / .stream): bubbles and a trickle at the spring, a falling sheet
-- with mist where the bed drops more than CASCADE_DROP between two points, a thin scrolling strip everywhere else.
local HttpService = game:GetService("HttpService")
local CollectionService = game:GetService("CollectionService")

assert(game.PlaceId ~= 118121598057756, "live place: map v2 tools run only in CarGame_MapV2")
local d = game.ServerStorage.MapV2Data
local t, i = {}, 1
while d:FindFirstChild("Markers" .. i) do
	table.insert(t, (d :: any)["Markers" .. i].Value)
	i += 1
end
local wf = HttpService:JSONDecode(table.concat(t)).waterfall
assert(wf and wf.top and wf.bottom and wf.width, "markers.json has no waterfall")

local TEXTURE = "rbxassetid://1610017834" -- Creator Store decal 1610017853 "Waterfall Texture" (vertical streaks)
local SOUND = "rbxassetid://936533805" -- Creator Store audio "o_ambience_waterfall1" (10 s loop, free)

local STREAM_SOUND = "rbxassetid://9119647236" -- "Stream Small River 1 (SFX)", Pro Sound Effects (27 s, free)
local CASCADE_DROP, STREAM_WIDTH = 6, 14

for _, o in CollectionService:GetTagged("MapV2Water") do
	o:Destroy()
end
local markers = workspace:WaitForChild("City"):FindFirstChild("Markers") or Instance.new("Folder")
markers.Name = "Markers"
markers.Parent = workspace.City
local folder = Instance.new("Folder")
folder.Name = "Waterfall"
CollectionService:AddTag(folder, "MapV2Water")

local top = Vector3.new(wf.top[1], wf.top[2], wf.top[3])
local bottom = Vector3.new(wf.bottom[1], wf.bottom[2], wf.bottom[3])
local down = (bottom - top).Unit
local right = Vector3.xAxis -- falls face south (+Z), so the sheet spans east-west
local up = -down
-- Back face (+Z of this frame) = right × up points south and a little up: the side people look at.
local function waterPart(name: string, size: Vector3, cf: CFrame, transparency: number, studsV: number, speed: number, texTransparency: number?)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Glass
	p.Color = Color3.fromRGB(150, 205, 235)
	p.Transparency = transparency
	p.Size = size
	p.CFrame = cf
	local tx = Instance.new("Texture")
	tx.Face = Enum.NormalId.Back
	tx.Texture = TEXTURE
	tx.StudsPerTileU, tx.StudsPerTileV = 16, studsV
	tx.Transparency = texTransparency or 0.2
	tx:SetAttribute("Speed", speed) -- studs per second, read by ScrollFalls
	tx.Parent = p
	p.Parent = folder
	return p
end
local function sheet(name: string, offset: number, widthScale: number, studsV: number, speed: number)
	local mid = (top + bottom) / 2 + right:Cross(up).Unit * offset
	waterPart(name, Vector3.new(wf.width * widthScale, (bottom - top).Magnitude + 4, 1), CFrame.fromMatrix(mid, right, up), 0.35, studsV, speed)
end
sheet("FallsBack", 0, 1, 32, 18)
sheet("FallsFront", 1.2, 0.85, 24, 24)

-- An invisible part at the water that carries an emitter (and a sound).
local function emitterPart(name: string, size: Vector3, pos: Vector3): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = size
	p.CFrame = CFrame.new(pos)
	p.Parent = folder
	return p
end
local function emit(parent: Part, name: string, rate: number, sizes: { number }, life: NumberRange, speed: NumberRange, spread: Vector2)
	local e = Instance.new("ParticleEmitter")
	e.Name = name
	e.Color = ColorSequence.new(Color3.new(1, 1, 1))
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1) })
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, sizes[1]), NumberSequenceKeypoint.new(1, sizes[2]) })
	e.Rate = rate
	e.Lifetime = life
	e.Speed = speed
	e.SpreadAngle = spread
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = parent
end
local function loopSound(parent: Part, name: string, id: string, volume: number, minDist: number, maxDist: number)
	local sound = Instance.new("Sound")
	sound.Name = name
	sound.SoundId = id
	sound.Looped, sound.Playing = true, true
	sound.Volume = volume
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance, sound.RollOffMaxDistance = minDist, maxDist
	sound.Parent = parent
end
local base = emitterPart("FallsBase", Vector3.new(wf.width, 2, 8), bottom + Vector3.new(0, 1, 4))
emit(base, "Mist", 6, { 6, 14 }, NumberRange.new(2, 3), NumberRange.new(4, 8), Vector2.new(60, 30))
loopSound(base, "FallsSound", SOUND, 0.8, 20, 300)

-- M1i: spring and stream. The bed heights are data; the water surface is read from the terrain (the import
-- leaves it 0-10 below the bed; bed + 4 if no water is hit).
local waterRay = RaycastParams.new()
waterRay.FilterType = Enum.RaycastFilterType.Include
waterRay.FilterDescendantsInstances = { workspace.Terrain }
waterRay.IgnoreWater = false
local function surface(p: { number }): Vector3
	local hit = workspace:Raycast(Vector3.new(p[1], p[2] + 30, p[3]), Vector3.new(0, -60, 0), waterRay)
	local y = if hit and hit.Material == Enum.Material.Water then hit.Position.Y else p[2] + 4
	return Vector3.new(p[1], y, p[3])
end
local cascades, strips = 0, 0
if wf.spring and wf.stream then
	local spring = emitterPart("Spring", Vector3.new(10, 1, 10), surface(wf.spring))
	emit(spring, "Bubbles", 12, { 1, 2.5 }, NumberRange.new(0.5, 1), NumberRange.new(1, 2.5), Vector2.new(25, 25))
	loopSound(spring, "SpringSound", STREAM_SOUND, 0.3, 10, 120)
	for k = 2, #wf.stream do
		local a, b = surface(wf.stream[k - 1]), surface(wf.stream[k])
		local cascade = wf.stream[k - 1][2] - wf.stream[k][2] > CASCADE_DROP
		local upDir = (a - b).Unit
		local flow = Vector3.new(b.X - a.X, 0, b.Z - a.Z).Unit
		local side = Vector3.new(flow.Z, 0, -flow.X) -- side × upDir points up, so the textured Back face is on top
		local n = side:Cross(upDir)
		local thick = if cascade then 1 else 0.2
		local cf = CFrame.fromMatrix((a + b) / 2 + n * 0.8, side, upDir)
		local size = Vector3.new(STREAM_WIDTH, (a - b).Magnitude + 1, thick)
		if cascade then
			cascades += 1
			waterPart("Cascade", size, cf, 0.35, 24, 20)
			emit(emitterPart("CascadeBase", Vector3.new(STREAM_WIDTH - 2, 1, 3), b), "Mist", 2, { 2, 5 }, NumberRange.new(1, 2), NumberRange.new(2, 4), Vector2.new(50, 30))
		else
			strips += 1
			waterPart("StreamFlow", size, cf, 0.9, 24, 8, 0.6)
		end
	end
end

-- Small script, run on each client (M1i: the stream has ~30 textures; scrolled on the server, every step would replicate).
local scroll = Instance.new("Script")
scroll.Name = "ScrollFalls"
scroll.RunContext = Enum.RunContext.Client
scroll.Source = [[
while true do
	local dt = task.wait(0.05)
	-- OffsetStudsV grows: the pattern moves down the Back face. Listed every step, so late-streamed parts scroll too.
	for _, t in script.Parent:GetDescendants() do
		if t:IsA("Texture") then
			t.OffsetStudsV = (t.OffsetStudsV + dt * t:GetAttribute("Speed")) % t.StudsPerTileV
		end
	end
end
]]
scroll.Parent = folder

folder.Parent = markers
local msg = string.format("BuildWaterfall: %s, %d wide, drop %.0f, 2 sheets + mist + sound; stream: %d cascades, %d flow strips, spring %s", wf.name or "falls", wf.width, top.Y - bottom.Y,
	cascades, strips, if wf.spring then "yes" else "no")
print(msg)
return msg
