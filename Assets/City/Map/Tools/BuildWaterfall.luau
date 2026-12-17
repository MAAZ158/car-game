--!strict
-- Ryusei Falls (map M1e 2c), greybox. Run in EDIT mode in CarGame_MapV2 AFTER BuildMarkers (it rebuilds
-- workspace.City.Markers, which would delete this). Reads markers.json → waterfall from ServerStorage.MapV2Data.
-- Builds workspace.City.Markers.Waterfall (tag MapV2Water): two overlapping water sheets from `top` to `bottom`
-- facing south with a scrolling texture, a mist emitter and a looping sound at the bottom. Terrain is not touched.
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
local function sheet(name: string, offset: number, widthScale: number, studsV: number)
	local mid = (top + bottom) / 2 + right:Cross(up).Unit * offset
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CastShadow = true, false, false, false
	p.Material = Enum.Material.Glass
	p.Color = Color3.fromRGB(150, 205, 235)
	p.Transparency = 0.35
	p.Size = Vector3.new(wf.width * widthScale, (bottom - top).Magnitude + 4, 1)
	p.CFrame = CFrame.fromMatrix(mid, right, up)
	local tx = Instance.new("Texture")
	tx.Face = Enum.NormalId.Back
	tx.Texture = TEXTURE
	tx.StudsPerTileU, tx.StudsPerTileV = 16, studsV
	tx.Transparency = 0.2
	tx.Parent = p
	p.Parent = folder
	return p
end
sheet("FallsBack", 0, 1, 32)
sheet("FallsFront", 1.2, 0.85, 24)

local base = Instance.new("Part")
base.Name = "FallsBase"
base.Anchored, base.CanCollide, base.CanQuery, base.CanTouch = true, false, false, false
base.Transparency = 1
base.Size = Vector3.new(wf.width, 2, 8)
base.CFrame = CFrame.new(bottom + Vector3.new(0, 1, 4))
local mist = Instance.new("ParticleEmitter")
mist.Name = "Mist"
mist.Color = ColorSequence.new(Color3.new(1, 1, 1))
mist.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1) })
mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 6), NumberSequenceKeypoint.new(1, 14) })
mist.Rate = 6
mist.Lifetime = NumberRange.new(2, 3)
mist.Speed = NumberRange.new(4, 8)
mist.SpreadAngle = Vector2.new(60, 30)
mist.EmissionDirection = Enum.NormalId.Top
mist.Parent = base
local sound = Instance.new("Sound")
sound.Name = "FallsSound"
sound.SoundId = SOUND
sound.Looped, sound.Playing = true, true
sound.Volume = 0.8
sound.RollOffMode = Enum.RollOffMode.InverseTapered
sound.RollOffMinDistance, sound.RollOffMaxDistance = 20, 300
sound.Parent = base
base.Parent = folder

-- Small server script: scroll both textures downward (OffsetStudsV grows → pattern moves down the Back face).
local scroll = Instance.new("Script")
scroll.Name = "ScrollFalls"
scroll.Source = [[
local tex = {}
for _, d in script.Parent:GetDescendants() do
	if d:IsA("Texture") then table.insert(tex, d) end
end
while true do
	local dt = task.wait(0.05)
	for k, t in tex do
		t.OffsetStudsV = (t.OffsetStudsV + dt * (k == 1 and 18 or 24)) % t.StudsPerTileV
	end
end
]]
scroll.Parent = folder

folder.Parent = markers
local msg = string.format("BuildWaterfall: %s, %d wide, drop %.0f, 2 sheets + mist + sound", wf.name or "falls", wf.width, top.Y - bottom.Y)
print(msg)
return msg
