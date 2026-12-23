--!nocheck
-- M6a: the Kaiko Suspension Bridge model on the map. Run in EDIT mode in CarGame_MapV2, and again after every BuildRoads run.
-- Needs ServerStorage.MapKit.Kaiko_Bridge: the finished model (prop Kaiko_Bridge on branch props), scaled to studs, WorldPivot at its foot in the
-- middle of the bridge (seabed), front (Blender -Y, the lower south end) towards -Z.
-- The map's own deck slabs stay for driving and for the mini map, but turn invisible; the model's road is only seen, so nothing flickers.
assert(game.PlaceId == 101347881120570, "BuildKaikoBridge: wrong place, only CarGame_MapV2 (101347881120570)")
local CS = game:GetService("CollectionService")
local TAG = "MapV2KaikoBridge"
local kit = game:GetService("ServerStorage"):FindFirstChild("MapKit")
local src = assert(kit and kit:FindFirstChild("Kaiko_Bridge"), "MapKit.Kaiko_Bridge is missing")
for _, p in CS:GetTagged(TAG) do
	p:Destroy()
end
local CENTRE = Vector3.new(4433.3, -30, 1425) -- the model's foot, 30 under the water (surface at 0, see RaiseSea.luau)
local SOUTH, NORTH, TOWERS = 2691.7, 158.3, { 2058.4, 791.7 }

-- The old towers, abutments and side walls go; BuildRoads no longer makes them.
local removed, hidden = 0, 0
for _, p in workspace.City:GetDescendants() do
	if p:IsA("BasePart") and p:GetAttribute("RoadId") == "kaiko_bridge" then
		if p.Name == "Tower" or p.Name == "Abutment" or p.Name == "DeckWall" then
			p:Destroy()
			removed += 1
		else
			p.Transparency, p.CastShadow = 1, false
			hidden += 1
		end
	end
end

local root = Instance.new("Folder")
root.Name = "KaikoBridge"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local m = src:Clone()
m:PivotTo(CFrame.new(CENTRE) * CFrame.Angles(0, math.pi, 0)) -- the model's front, its south end, towards +Z
m.Parent = root
for _, p in m:GetDescendants() do
	if p:IsA("BasePart") then
		p.Anchored, p.CanTouch = true, false
		if p.Name:match("^Road") then
			p.CanCollide, p.CanQuery = false, false
		elseif p.Name:match("^Lights") or p.Name:match("^Beacons") then
			p.CanCollide = false
		end
	end
end
assert(m.Road_S.Position.Z > CENTRE.Z and m.Road_N.Position.Z < CENTRE.Z, "the bridge stands the wrong way round")

-- The highway meets the bridge at a slight angle, so past the model the hidden slabs would leave a hole in one corner of each end.
for _, e in { { SOUTH, 8.1, 1 }, { NORTH, 14.2, -1 } } do -- end, road top there, outwards
	local p = Instance.new("Part")
	p.Name, p.Size, p.Color, p.Material = "BridgeEnd", Vector3.new(80, 2, 8), Color3.fromRGB(28, 28, 32), Enum.Material.Asphalt
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Position = Vector3.new(CENTRE.X, e[2] - 1.05, e[1] + 4 * e[3]) -- 0.05 to 0.2 under the highway
	p.Parent = root
end

-- Bars between the shore cables and the deck, like the ones in the middle of the bridge (owner, 23 Dec): 13 per cable, 52 in all.
-- They sit at the model's own joints (every 42.2 studs). The cable is straight, from the tower top (226 high, X 39) to its anchor block at the shore.
local PANEL = (SOUTH - NORTH) / 60
local SHORES = { -- road top at joints 2 to 14, counted from the shore; road top at joint 1; the shore; the tower; direction
	{ { 11.46, 13.13, 14.72, 16.40, 17.98, 19.56, 21.13, 22.62, 24.10, 25.58, 26.96, 28.32, 29.63 }, 9.78, SOUTH, TOWERS[1], -1 },
	{ { 17.13, 18.55, 20.02, 21.48, 22.88, 24.22, 25.63, 26.95, 28.17, 29.39, 30.60, 31.79, 32.85 }, 15.68, NORTH, TOWERS[2], 1 },
}
local bars = 0
for _, q in SHORES do
	local anchorZ, anchorY = q[3] + q[5] * 36, q[2] + 5
	for i, road in q[1] do
		local z = q[3] + q[5] * PANEL * (i + 1)
		local t = (z - q[4]) / (anchorZ - q[4]) -- 0 at the tower, 1 at the anchor
		local cable = 226 + (anchorY - 226) * t
		for _, s in { -1, 1 } do
			local a, b = Vector3.new(CENTRE.X + s * 47, road - 0.5, z), Vector3.new(CENTRE.X + s * (39 + 8 * t), cable, z)
			local p = Instance.new("Part")
			p.Name, p.Size, p.Color, p.Material = "SideBar", Vector3.new(1.5, 1.5, (b - a).Magnitude), Color3.fromRGB(184, 186, 187), Enum.Material.SmoothPlastic
			p.Anchored, p.CanTouch = true, false
			p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			p.CFrame = CFrame.lookAt((a + b) / 2, b, Vector3.zAxis)
			p.Parent = root
			bars += 1
		end
	end
end

-- Real lights: every second pair over the road and the two lower ones at each tower side (38 of the 74 in the model's notes).
local lights = 0
local function light(x: number, y: number, z: number)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Transparency = "BridgeLight", Vector3.one, 1
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Position = Vector3.new(x, y, z)
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromRGB(255, 209, 140), 60, 1.2, false
	l.Parent = p
	CS:AddTag(p, "StreetLight") -- LightingController switches it with the night
	p.Parent = root
	lights += 1
end
local ray = RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { root }
for n = 2, 58, 4 do
	local z = SOUTH - (SOUTH - NORTH) / 60 * n
	local hit = workspace:Raycast(Vector3.new(CENTRE.X, 80, z), Vector3.new(0, -100, 0), ray)
	for _, x in { -30, 30 } do
		light(CENTRE.X + x, (if hit then hit.Position.Y else 30) + 17, z)
	end
end
for _, t in TOWERS do
	for _, s in { -16, 16 } do
		light(CENTRE.X, 78, t + s)
		light(CENTRE.X, 125, t + s)
	end
end
return ("BuildKaikoBridge: %d old parts removed, %d deck parts hidden, %d side bars, %d lights"):format(removed, hidden, bars, lights)
