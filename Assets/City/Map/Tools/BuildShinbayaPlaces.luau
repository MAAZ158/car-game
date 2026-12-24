--!nocheck
-- N2: what stands in the lanes and courtyards of Shinbaya: parking garage, store, two courts, night market, garden, drift yard, car park, lamps,
-- vending machines, things on walls. Run in EDIT mode in CarGame_MapV2 after BuildShinbayaLanes. Reads ServerStorage.MapV2Data.ShinbayaPlaces
-- (Data/shinbaya_places.json as text) and copies models from ServerStorage.CityKit (names as in the data; scaled to studs, pivot at the foot, front -Z).
-- Heights are measured on the real ground. Where something already stands (a pillar, a lamp) the piece is left out and listed. A rerun replaces everything.
assert(game.PlaceId == 101347881120570, "BuildShinbayaPlaces: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local D = H:JSONDecode(store:WaitForChild("MapV2Data"):WaitForChild("ShinbayaPlaces").Value)
local kits = { assert(store:FindFirstChild("CityKit"), "BuildShinbayaPlaces: no CityKit"), store:FindFirstChild("KiriKit"), store:FindFirstChild("MapKit") }
local terrain, TAG, M = workspace.Terrain, "MapV2ShinbayaPlaces", Enum.Material
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "ShinbayaPlaces"
CS:AddTag(root, TAG)
root.Parent = workspace.City
local city, lanes = CS:GetTagged("MapV2Shinbaya"), CS:GetTagged("MapV2ShinbayaLanes")
assert(#lanes > 0, "BuildShinbayaPlaces: run BuildShinbayaLanes first")
local WARM = Color3.fromRGB(200, 120, 70)
local made, missing, blocked = { models = 0, parts = 0, walls = 0, lamps = 0 }, {}, {}

local onlyTerrain, solid, facade, others = RaycastParams.new(), RaycastParams.new(), RaycastParams.new(), OverlapParams.new()
onlyTerrain.FilterType, onlyTerrain.FilterDescendantsInstances, onlyTerrain.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local skip = { terrain, root }
for _, c in city do
	table.insert(skip, c)
end
solid.FilterType, solid.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, skip
facade.FilterType, facade.FilterDescendantsInstances = Enum.RaycastFilterType.Include, city
local ignore = table.clone(skip)
for _, l in lanes do
	table.insert(ignore, l)
end
others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, ignore
local function ground(x: number, z: number): number
	local t = workspace:Raycast(Vector3.new(x, 70, z), Vector3.new(0, -140, 0), onlyTerrain)
	local y = if t then t.Position.Y else 15
	local s = workspace:Raycast(Vector3.new(x, y + 3, z), Vector3.new(0, -6, 0), solid)
	if s and s.Normal.Y > 0.9 and s.Instance.CanCollide then
		y = math.max(y, s.Position.Y)
	end
	return y
end
local function part(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, more: { [string]: any }?)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material, p.CastShadow = name, true, false, size, cf, color, mat, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		p[k] = v
	end
	p.Parent = root
	made.parts += 1
	return p
end
local LIT = { Kiri_ParkingLamp = 1, Kiri_Lamp_Festival = 2, Phone_Booth = 1, Cart_Sushi = 1, Cart_Soba = 1, Cart_Oden = 1, Cart_Sweets = 1, Cart_IceCream = 1, Cart_HotDog = 1 } -- keep the real light of every n-th
local NEON = { Shin_ConvenienceStore = { Neon_A = Color3.fromRGB(24, 170, 190), Neon_B = Color3.fromRGB(220, 60, 130) } } -- never plain white
local seen = {}
-- Neon parts go on at night like the rest of the city: signs and lines as NeonSign, lamps and windows as StreetLight
local function wire(m: Model)
	seen[m.Name] = (seen[m.Name] or 0) + 1
	local lit = LIT[m.Name] and seen[m.Name] % LIT[m.Name] == 0
	for _, p in m:GetDescendants() do
		if p:IsA("Light") then
			if not lit then
				p:Destroy()
			end
		elseif p:IsA("BasePart") then
			p.Anchored, p.CanTouch, p.CastShadow = true, false, p.CanCollide
			if p.Material == M.Neon and not CS:HasTag(p, "NeonSign") and not CS:HasTag(p, "StreetLight") then
				local tint = NEON[m.Name] and NEON[m.Name][p.Name]
				if tint then
					p.Color = tint
				elseif p.Color.R > 0.85 and p.Color.G > 0.7 then -- soft warm instead of near white
					p.Color = WARM
				end
				p:SetAttribute("NeonColor", p.Color)
				CS:AddTag(p, if p.Name:sub(1, 4) == "Neon" or p.Name == "Sign" or p.Name == "Mark" then "NeonSign" else "StreetLight")
			end
		end
	end
end
local function place(name: string, cf: CFrame): Model?
	local src
	for _, k in kits do
		src = src or k:FindFirstChild(name)
	end
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	m:PivotTo(cf)
	wire(m)
	m.Parent = root
	made.models += 1
	return m
end
local function lamp(cf: CFrame, range: number, bright: number) -- an invisible part that carries a light and is switched with the street lamps
	local p = part("LightSpot", Vector3.new(0.4, 0.4, 0.4), cf, WARM, M.SmoothPlastic, { Transparency = 1, CanCollide = false, CanQuery = false })
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromRGB(255, 196, 128), range, bright, false
	l.Parent = p
	p:SetAttribute("NeonColor", WARM)
	CS:AddTag(p, "StreetLight")
	made.lamps += 1
end

-- A ramp from height y0 at a to the ground at b, never steeper than 11 %; listed if something stands on it
local function ramp(name: string, a: Vector3, b: Vector3, width: number, y0: number, color: Color3, mat: Enum.Material)
	a, b = Vector3.new(a.X, 0, a.Z), Vector3.new(b.X, 0, b.Z)
	local dir = (b - a).Unit
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local n = math.max(2, math.ceil((b - a).Magnitude / 10))
	local step, y = (b - a).Magnitude / n, {}
	for k = 0, n do
		local c, h = a:Lerp(b, k / n), -math.huge
		for _, o in { -0.48, -0.25, 0, 0.25, 0.48 } do
			h = math.max(h, ground(c.X + side.X * o * width, c.Z + side.Z * o * width))
		end
		y[k] = h + 0.12
	end
	y[0] = math.max(y[0], y0)
	for k = 1, n do
		y[k] = math.max(y[k], y[k - 1] - 0.11 * step)
	end
	for k = n - 1, 1, -1 do
		y[k] = math.max(y[k], y[k + 1] - 0.11 * step)
	end
	for k = 1, n do
		local p, q = a:Lerp(b, (k - 1) / n) + Vector3.new(0, y[k - 1], 0), a:Lerp(b, k / n) + Vector3.new(0, y[k], 0)
		local cf = CFrame.lookAt((p + q) / 2, q)
		local hit = workspace:GetPartBoundsInBox(cf * CFrame.new(0, 6, 0), Vector3.new(width - 2, 8, step), others)
		if #hit > 0 then
			table.insert(blocked, ("%s at (%d, %d): %s"):format(name, p.X, p.Z, hit[1]:GetFullName()))
		end
		part(name, Vector3.new(width, 3, (q - p).Magnitude + 0.1), cf * CFrame.new(0, -1.5, 0), color, mat)
	end
	return y[n] - ground(b.X, b.Z)
end
local garageLevel

local BIG = { Shin_ParkingGarage = Vector3.new(150, 44, 100), Shin_ConvenienceStore = Vector3.new(56, 17, 40), Shin_BasketballCourt = Vector3.new(104, 20, 60) }
for _, i in D.items do
	local name, x, z, look = i[1], i[2], i[3], Vector3.new(i[4], 0, i[5])
	local big, side = BIG[name], Vector3.new(-look.Z, 0, look.X)
	local size = big or Vector3.new(3, 5, 3)
	local top, low = -math.huge, math.huge
	for _, a in if big then { -0.5, -0.25, 0, 0.25, 0.5 } else { 0 } do
		for _, b in if big then { -0.5, -0.25, 0, 0.25, 0.5 } else { 0 } do
			local g = ground(x + side.X * a * size.X + look.X * b * size.Z, z + side.Z * a * size.X + look.Z * b * size.Z)
			top, low = math.max(top, g), math.min(low, g)
		end
	end
	local at = Vector3.new(x, top + (if big then 0.1 else 0), z)
	local cf = CFrame.lookAt(at, at + look)
	local hit = workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1.5 + size.Y / 2, 0), size * 0.95, others)
	if #hit > 0 then
		table.insert(blocked, ("%s at (%d, %d): %s"):format(name, x, z, hit[1]:GetFullName()))
		if not big then
			continue
		end
	end
	if big then -- level ground: a plain foot under the whole footprint
		part("Foot", Vector3.new(size.X + 1, top - low + 2, size.Z + 1), cf * CFrame.new(0, -(top - low + 2) / 2 - 0.02, 0), Color3.fromRGB(92, 92, 96), M.Concrete)
	end
	place(name, cf)
	if name == "Shin_ParkingGarage" then
		garageLevel = at.Y
	elseif big then -- up to the open side without a step
		local edge = at + look * (size.Z / 2)
		local fall = at.Y - ground(edge.X + look.X * 12, edge.Z + look.Z * 12)
		local run = math.clamp(fall / 0.1, 6, 24)
		ramp("Apron", edge, edge + look * run, size.X, at.Y, Color3.fromRGB(92, 92, 96), M.Concrete)
	end
	if name == "Shin_BasketballCourt" then -- the fence stops players; two warm lamps
		local wall = { Transparency = 1, CanQuery = false }
		part("Fence", Vector3.new(102.8, 12.7, 0.5), cf * CFrame.new(0, 6.3, 29.4), WARM, M.SmoothPlastic, wall)
		for _, s in { -1, 1 } do
			part("Fence", Vector3.new(0.5, 12.7, 56.5), cf * CFrame.new(51.4 * s, 6.3, 1.2), WARM, M.SmoothPlastic, wall)
			lamp(cf * CFrame.new(44 * s, 18, 20), 46, 0.8)
		end
	elseif name == "Shin_ParkingGarage" then
		for _, floor in { 0.2, 13.3, 26.3 } do
			for _, s in { -40, 40 } do
				lamp(cf * CFrame.new(s, floor + 10, 0), 50, 0.7)
			end
		end
	elseif name == "Shin_ConvenienceStore" then
		lamp(cf * CFrame.new(0, 11, 4), 34, 0.8)
	end
	if made.models % 60 == 0 then
		task.wait()
	end
end
-- Drive from the garage's entrance to the street
if D.drive then
	ramp("Drive", Vector3.new(D.drive[1], 0, D.drive[2]), Vector3.new(D.drive[3], 0, D.drive[4]), 48, garageLevel, Color3.fromRGB(47, 48, 54), M.Asphalt)
end
-- Car park lines
for _, l in D.lines do
	local a, b = Vector3.new(l[1], 0, l[2]), Vector3.new(l[3], 0, l[4])
	a += Vector3.new(0, ground(a.X, a.Z) + 0.03, 0)
	b += Vector3.new(0, ground(b.X, b.Z) + 0.03, 0)
	part("ParkingLine", Vector3.new(0.4, 0.06, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), Color3.fromRGB(214, 212, 204), M.SmoothPlastic, { CanCollide = false, CanQuery = false })
end
-- Things on walls: look for the wall from the middle of the lane
for _, w in D.walls do
	local dir, kind = Vector3.new(w[3], 0, w[4]), w[5]
	local y0 = ground(w[1], w[2])
	local name, height, off = "Shin_WallSet_V" .. kind, ({ 13, 3, 4.5 })[kind], ({ 0.95, 0.4, 0.06 })[kind]
	local hit = workspace:Raycast(Vector3.new(w[1], y0 + height, w[2]), dir * 28, facade)
	if hit and math.abs(hit.Normal.Y) < 0.1 and hit.Normal:Dot(-dir) > 0.9 then
		for k = 0, if kind == 2 then 2 else 0 do
			local at = Vector3.new(hit.Position.X, y0 + (if kind == 2 then k * 14.28 else height), hit.Position.Z) + hit.Normal * off
			place(name, CFrame.lookAt(at, at + hit.Normal))
		end
		made.walls += 1
	end
end
-- Roofs: only where the roof really is flat and at the height the building should have
local roofed = 0
for _, r in D.roofs do
	local y0, look = ground(r[1], r[2]), Vector3.new(r[3], 0, r[4])
	local flat, top = true, nil
	for _, o in { 0, -4, 4 } do
		local hit = workspace:Raycast(Vector3.new(r[1] - r[4] * o, y0 + r[6] + 60, r[2] + r[3] * o), Vector3.new(0, -90, 0), facade)
		if not hit or hit.Normal.Y < 0.99 or (top and math.abs(hit.Position.Y - top) > 0.2) then
			flat = false
			break
		end
		top = hit.Position.Y
	end
	if flat then
		local at = Vector3.new(r[1], top, r[2])
		if place(r[5], CFrame.lookAt(at, at + look)) then
			roofed += 1
		end
	end
end
local gone = {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
return ("BuildShinbayaPlaces: %d models, %d plain parts, %d lights, %d wall spots, %d roofs; missing: %s\nblocked %d:\n%s"):format(made.models, made.parts, made.lamps, made.walls, roofed, if #gone > 0 then table.concat(gone, ", ") else "nothing", #blocked, table.concat(blocked, "\n"))
