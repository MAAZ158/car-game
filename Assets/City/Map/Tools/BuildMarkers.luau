--!nocheck
-- Run in EDIT mode in CarGame_MapV2 after BuildRoads (M1b). Markers from ServerStorage.MapV2Data.Markers1..n (markers.json). Plots and car spawns copy tools/BuildCity.luau.
assert(game.PlaceId == 101347881120570, "wrong place")
local CS = game:GetService("CollectionService")
local H = game:GetService("HttpService")
local d = game.ServerStorage.MapV2Data
local t, i = {}, 1
while d:FindFirstChild("Markers" .. i) do table.insert(t, d["Markers" .. i].Value) i += 1 end
local M = H:JSONDecode(table.concat(t))

-- BuildCity constants
local ROAD_TOP = 0.2
local PLOT_W, PLOT_D = 110, 120
local C = { pad = Color3.fromRGB(92, 94, 100), pole = Color3.fromRGB(60, 60, 66) }
local NEON = {
	Color3.fromRGB(255, 120, 190), Color3.fromRGB(175, 125, 255), Color3.fromRGB(100, 215, 250),
	Color3.fromRGB(255, 205, 120), Color3.fromRGB(255, 150, 110), Color3.fromRGB(130, 240, 190),
	Color3.fromRGB(235, 100, 215), Color3.fromRGB(125, 170, 255),
}
local function newPart(parent, name, size, cf, color, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end
local function marker(parent, name, size, cf)
	local p = newPart(parent, name, size, cf, Color3.fromRGB(0, 255, 0))
	p.Transparency = 1
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	return p
end
local function neonPart(parent, name, size, cf, color, tag)
	local p = newPart(parent, name, size, cf, color:Lerp(Color3.new(0, 0, 0), 0.55))
	p:SetAttribute("NeonColor", color)
	p.CastShadow = false
	CS:AddTag(p, tag)
	return p
end
local V = function(a) return Vector3.new(a[1], a[2], a[3]) end

local city = workspace.City
local function fresh(parent, name)
	local f = parent:FindFirstChild(name)
	if f then f:Destroy() end
	f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end
local Plots, Spawns, Signs = fresh(city, "Plots"), fresh(city, "SpawnPoints"), fresh(city, "Signs")
local Mk = fresh(city, "Markers")
local Homes, Junc, Race = fresh(Mk, "HomeSpawns"), fresh(Mk, "Junctions"), fresh(Mk, "RaceStarts")

-- Plots: BuildCity's plot frame had ground (road top) at ROAD_TOP; here pos.Y is that ground.
for n, p in M.dealership_plots do
	local pos = V(p.pos)
	local cf = CFrame.lookAt(pos, pos + V(p.look)) * CFrame.new(0, -ROAD_TOP, 0)
	newPart(Plots, "PlotPad", Vector3.new(PLOT_W, 1, PLOT_D), cf * CFrame.new(0, ROAD_TOP + 0.05 - 0.5, 0), C.pad, Enum.Material.Concrete)
	local m = marker(Plots, "DealershipPlot", Vector3.new(PLOT_W, 1, PLOT_D), cf * CFrame.new(0, 1, 0))
	m:SetAttribute("PlotId", p.id)
	m:SetAttribute("District", p.district)
	CS:AddTag(m, "DealershipPlot")
	local front = cf * CFrame.new(0, 0, -PLOT_D / 2 + 4)
	for _, sx in { -18, 18 } do
		newPart(Plots, "SignPole", Vector3.new(1, 16, 1), front * CFrame.new(sx, 8, 0), C.pole, Enum.Material.Metal)
	end
	if p.id == "D07" then -- M3a: a paved driveway from the garage bay (x 19..41) to the road's edge; the other plots still have bare ground there
		local over = RaycastParams.new()
		over.FilterType = Enum.RaycastFilterType.Include
		over.FilterDescendantsInstances = { city.Roads }
		local out = 0
		while out < 20 and not workspace:Raycast((cf * CFrame.new(30, 5, -PLOT_D / 2 - out)).Position, Vector3.new(0, -10, 0), over) do
			out += 0.5
		end
		newPart(Plots, "Driveway", Vector3.new(22, 1, out + 1), cf * CFrame.new(30, ROAD_TOP + 0.03 - 0.5, -PLOT_D / 2 - out / 2), C.pad, Enum.Material.Concrete)
	end
	neonPart(Signs, "DealerSign", Vector3.new(40, 6, 1), front * CFrame.new(0, 18, 0), NEON[n % #NEON + 1], "NeonSign")
end

-- Car spawns: BuildCity put the marker at road top + 1.5.
for _, c in M.car_spawn_points do
	local pos = V(c.pos) + Vector3.new(0, 1.5, 0)
	local m = marker(Spawns, "CarSpawnPoint", Vector3.new(8, 1, 16), CFrame.lookAt(pos, pos + V(c.look)))
	m:SetAttribute("District", c.district)
	m:SetAttribute("RoadKind", c.road_kind)
	CS:AddTag(m, "CarSpawnPoint")
end

-- Home spawns (placeholders; player spawn code is unchanged)
for _, s in M.spawns do
	local p = newPart(Homes, "HomeSpawn", Vector3.new(6, 1, 6), CFrame.new(V(s.pos) + Vector3.new(0, 0.5, 0)), Color3.fromRGB(255, 220, 0), Enum.Material.Neon)
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 0.3
	p:SetAttribute("Area", s.area)
	p:SetAttribute("Home", s.home)
	CS:AddTag(p, "HomeSpawn")
end

-- Junction labels
local nj = 0
for id, j in M.junctions do
	nj += 1
	local p = newPart(Junc, id, Vector3.new(2, 2, 2), CFrame.new(V(j) + Vector3.new(0, 2, 0)), Color3.new(1, 1, 1))
	p.Transparency = 1
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	local g = Instance.new("BillboardGui")
	g.Size = UDim2.fromOffset(120, 36)
	g.StudsOffset = Vector3.new(0, 20, 0)
	g.MaxDistance = 1500
	g.AlwaysOnTop = true
	local l = Instance.new("TextLabel")
	l.Size = UDim2.fromScale(1, 1)
	l.BackgroundColor3 = Color3.new(0, 0, 0)
	l.BackgroundTransparency = 0.3
	l.TextColor3 = Color3.new(1, 1, 1)
	l.Font = Enum.Font.GothamBold
	l.TextScaled = true
	l.Text = id
	l.Parent = g
	g.Parent = p
end

-- Race starts: face along the nearest road point's direction.
local rt, ri = {}, 1
while d:FindFirstChild("Part" .. ri) do table.insert(rt, d["Part" .. ri].Value) ri += 1 end
local roads = H:JSONDecode(table.concat(rt)).roads
local nr = 0
for route, s in M.race_starts do
	nr += 1
	local pos = V(s)
	local best, dir = math.huge, Vector3.new(0, 0, -1)
	for _, r in roads do
		for k = 1, #r.points - 1 do
			local a = V(r.points[k])
			local dist = (a - pos).Magnitude
			if dist < best then
				best = dist
				local b = V(r.points[k + 1])
				dir = (b - a) * Vector3.new(1, 0, 1)
			end
		end
	end
	local cf = CFrame.lookAt(pos, pos + dir) * CFrame.new(0, 0.05 - 0.5 + 0.06, 0)
	local pad = newPart(Race, "RaceStart", Vector3.new(40, 1, 16), cf, Color3.new(1, 1, 1))
	pad.CanCollide = false
	pad.CanQuery = false
	pad.CanTouch = false
	pad:SetAttribute("Route", route)
	local stripe = newPart(pad, "Stripe", Vector3.new(40, 1.02, 2), cf, Color3.new(0, 0, 0))
	stripe.CanCollide = false
	stripe.CanQuery = false
	stripe.CanTouch = false
end

return ("Plots %d (DealershipPlot %d), SpawnPoints %d, HomeSpawns %d, Junctions %d, RaceStarts %d, Signs %d"):format(
	#Plots:GetChildren(), #CS:GetTagged("DealershipPlot"), #Spawns:GetChildren(), #Homes:GetChildren(), nj, nr, #Signs:GetChildren())
