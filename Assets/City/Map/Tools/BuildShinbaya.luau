--!nocheck
-- M4d to M4f: Shinbaya's buildings. Run in EDIT mode in CarGame_MapV2. Reads ServerStorage.MapV2Data.Shinbaya1..n (Data/shinbaya_buildings.json v2, cut into
-- pieces under 190,000 characters) and copies the finished models from ServerStorage.ShinKit, the street lamp from ServerStorage.MapKit.
-- A rerun replaces everything it made. No street or other building is changed; the only terrain it touches is the ground under the crossing's square.
-- ShinKit.<Name>: a Model scaled to studs, WorldPivot at the foot, front towards -Z. Names: Shin_SlimShops, Shin_NeonShops, Shin_NeonCorner,
-- Shin_NeonTower_V1, Shin_NeonTower_V2, Shin_ScreenBlock, Shin_GlassTower, Shin_Hotel, Shin_Office, Shin_DepartmentStore, Shin_SkyTower, Shin_Station,
-- Shin_LatticeTower, Shin_Banner_V1 to _V13. Body holds SurfaceAppearances "SheetA", "SheetB", "SheetC".
local RADIUS = math.huge -- everything this near to the crossing: 600 = the test block (M4d), 1200 = M4f step 1, math.huge = the whole district and the lattice tower
-- Left out because something real stands there (M4f), by rounded-down x and z
local SKIP = {
	["770 6"] = true, -- Shin_NeonCorner: the start marker of a race
	["1290 2477"] = true, -- Shin_NeonShops: the edge of a road junction, 4 deep into its front and 2.3 high
	["3491 826"] = true, -- street lamp: between the walls of an underpass
}
assert(game.PlaceId == 101347881120570, "BuildShinbaya: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, store = game:GetService("CollectionService"), game:GetService("ServerStorage")
local TAG = "MapV2Shinbaya"
local data, chunks = store:WaitForChild("MapV2Data"), {}
while data:FindFirstChild("Shinbaya" .. #chunks + 1) do
	table.insert(chunks, data["Shinbaya" .. #chunks + 1].Value)
end
local D = game:GetService("HttpService"):JSONDecode(table.concat(chunks))
local kit, mapKit = assert(store:FindFirstChild("ShinKit"), "BuildShinbaya: no ShinKit"), store:FindFirstChild("MapKit")
for _, old in CS:GetTagged(TAG) do
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Shinbaya"
CS:AddTag(root, TAG)
root.Parent = workspace.City

local terrain = workspace.Terrain
local made = { buildings = 0, signs = 0, lamps = 0, parts = 0 }
local missing, uneven, step = {}, {}, 0
local function part(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, parent: Instance)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material = name, true, false, size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = parent
	made.parts += 1
	return p
end
local function place(folder: Instance?, name: string, cf: CFrame, parent: Instance, scale: number?): Model?
	local src = folder and folder:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	if scale then
		m:ScaleTo(m:GetScale() * scale)
	end
	m:PivotTo(cf)
	m.Parent = parent
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanTouch = true, false
			made.parts += 1
		end
	end
	return m
end
local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end
local function glow(p: BasePart?, color: Color3, tag: string) -- LightingController lights it at night and dims it by day
	if p then
		p.Color = color
		p:SetAttribute("NeonColor", color)
		CS:AddTag(p, tag)
	end
end
-- The two towers change colour at night (game code TowerLightService, branch tower-lights): attributes first, then the tag, and never NeonSign or StreetLight
local function towerLight(m: Model, tower: string, colors: { [string]: Color3 })
	for zone, color in colors do
		local p = m:FindFirstChild("Neon_" .. zone)
		if p then
			p.Color = color
			p:SetAttribute("Tower", tower)
			p:SetAttribute("Zone", zone)
			CS:AddTag(p, "TowerLight")
		end
	end
end
local function near(x: number, z: number): boolean
	return not SKIP[math.floor(x) .. " " .. math.floor(z)] and math.sqrt((x - D.centre[1]) ^ 2 + (z - D.centre[2]) ^ 2) < RADIUS
end
local ray = RaycastParams.new()
ray.FilterType, ray.FilterDescendantsInstances, ray.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
-- Highest and lowest ground under a footprint, from the real terrain
local function ground(cf: CFrame, w: number, d: number, planned: number): (number, number)
	local hi, lo = -math.huge, math.huge
	for i = -1, 1, 0.5 do
		for k = -1, 1, 0.5 do
			local p = (cf * CFrame.new(i * w / 2, 0, k * d / 2)).Position
			local hit = workspace:Raycast(Vector3.new(p.X, planned + 60, p.Z), Vector3.new(0, -120, 0), ray)
			if hit then
				hi, lo = math.max(hi, hit.Position.Y), math.min(lo, hit.Position.Y)
			end
		end
	end
	if hi == -math.huge then
		return planned, planned - 1
	end
	return hi, lo
end

local STONE = Color3.fromRGB(96, 97, 104)
-- Lit windows, three warm tones mixed over the buildings (owner: never glaring white). Roblox's Neon washes light colours out, so they are dark here.
local WINDOWS = { Color3.fromRGB(178, 127, 88), Color3.fromRGB(161, 120, 84), Color3.fromRGB(185, 116, 75) }
for _, b in D.buildings do -- model, x, y, z, look x, look z, drop, version, pair, signs
	if near(b[2], b[4]) then
		local size = D.kit[b[1]]
		local w, d = size[1], size[2]
		local foot = Vector3.new(b[2], b[3], b[4])
		local look = Vector3.new(b[5], 0, b[6])
		local hi, lo = ground(CFrame.lookAt(foot, foot + look), w, d, b[3])
		if math.abs(hi - b[3]) > 1.5 then
			table.insert(uneven, ("%s (%d, %d) %.1f"):format(b[1], b[2], b[4], hi - b[3]))
		end
		foot = Vector3.new(b[2], hi + 0.1, b[4])
		local cf = CFrame.lookAt(foot, foot + look)
		local name = b[1]
		if name == "Shin_NeonTower" then
			name = "Shin_NeonTower_V" .. (b[8] % 2 + 1)
		end
		local m = place(kit, name, cf, root)
		if m then
			made.buildings += 1
			local keep = "Sheet" .. ({ "A", "B", "C" })[b[8] % 3 + 1]
			for _, s in m:GetDescendants() do
				if s:IsA("SurfaceAppearance") and s.Name:match("^Sheet%u$") and s.Name ~= keep then
					s:Destroy()
				end
			end
			if name == "Shin_SkyTower" then
				towerLight(m, "SkyTower", { A = Color3.fromRGB(0, 158, 153), B = Color3.fromRGB(140, 255, 242) })
			else
				local pair = D.pairs[b[9] + 1] -- counted from 0
				glow(m:FindFirstChild("Neon_A"), rgb(D.colours[pair[1] + 1]), "NeonSign")
				glow(m:FindFirstChild("Neon_B"), rgb(D.colours[pair[2] + 1]), "NeonSign")
			end
			local lit = m:FindFirstChild("Windows")
			if lit then
				glow(lit, WINDOWS[(b[8] + b[9]) % #WINDOWS + 1], "StreetLight")
			end
			local shops = m:FindFirstChild("Shops")
			if shops then
				glow(shops, shops.Color, "StreetLight")
			end
			-- Small hanging signs at the left edge of the front: they stick out 4.2 at most and begin 20 above the pavement
			for _, s in b[10] do -- banner, height of its middle, scale, board colour, letter colour
				local banner = kit:FindFirstChild("Shin_Banner_V" .. s[1])
				local whole = if banner then banner:GetExtentsSize() * s[3] else Vector3.new(4, 13, 1)
				-- its -X side (brackets) touches the wall, so its X axis is the way the building looks
				local at = cf * CFrame.new(-w / 2 + 1.2, s[2] - whole.Y / 2, -d / 2 - whole.X / 2) * CFrame.Angles(0, math.pi / 2, 0)
				local g = place(kit, "Shin_Banner_V" .. s[1], at, m, s[3])
				if g then
					made.signs += 1
					glow(g:FindFirstChild("Glow"), rgb(D.boards[s[4]]), "NeonSign")
					glow(g:FindFirstChild("Letters"), rgb(D.boards[s[5]]), "NeonSign")
				end
			end
			CS:AddTag(m, "ShinBuilding")
			if name ~= "Shin_Station" then
				local deep = hi - lo + 3
				part("Foundation", Vector3.new(w - 0.1, deep, d - 0.1), cf * CFrame.new(0, -deep / 2 - 0.02, 0), STONE, Enum.Material.Concrete, m)
			end
		end
		if name == "Shin_Station" then
			-- A level pad under the hall and 14 in front of both openings (60 wide), then ramps of 80: cars drive in and out at speed.
			-- The pads outside are flush with the hall floor and cover its sloped edge: at 207 that edge threw cars 5 studs up
			local floor, edge = 0.178, w / 2 - 0.75
			local deep = hi - lo + 3
			part("StationPad", Vector3.new(w, deep, d + 8), cf * CFrame.new(0, -deep / 2, 0), STONE, Enum.Material.Concrete, root)
			for _, s in { -1, 1 } do
				part("StationPad", Vector3.new(14.75, deep, 68), cf * CFrame.new(s * (edge + 7.375), floor - deep / 2, 0), STONE, Enum.Material.Concrete, root)
				local a = (cf * CFrame.new(s * (w / 2 + 14), floor, 0)).Position
				local e = (cf * CFrame.new(s * (w / 2 + 94), 0, 0)).Position
				local hit = workspace:Raycast(e + Vector3.new(0, 40, 0), Vector3.new(0, -80, 0), ray)
				e = Vector3.new(e.X, (if hit then hit.Position.Y else lo) - 0.1, e.Z)
				part("StationRamp", Vector3.new(68, 2, (e - a).Magnitude + 0.1), CFrame.lookAt((a + e) / 2, e) * CFrame.new(0, -1, 0), STONE, Enum.Material.Concrete, root)
				step = math.max(step, a.Y - e.Y)
			end
			for _, x in { -96, -32, 32, 96 } do -- four warm hall lights (owner's yes, 24 Dec)
				local p = part("HallLight", Vector3.one, cf * CFrame.new(x, 39, 0), Color3.new(1, 1, 1), Enum.Material.SmoothPlastic, root)
				p.Transparency, p.CanCollide, p.CastShadow = 1, false, false
				local l = Instance.new("PointLight")
				l.Color, l.Range, l.Brightness, l.Shadows, l.Parent = Color3.fromRGB(255, 214, 160), 60, 2, false, p
				CS:AddTag(p, "StreetLight")
			end
		end
		if made.buildings % 40 == 0 then
			task.wait()
		end
	end
end
local paved = RaycastParams.new() -- lamps stand on the pavement, up to 1.9 above the terrain
paved.FilterDescendantsInstances, paved.IgnoreWater = { root }, true
for _, l in D.lamps do -- x, y, z, where the arm points
	if near(l[1], l[3]) then
		local hit = workspace:Raycast(Vector3.new(l[1], l[2] + 6, l[3]), Vector3.new(0, -20, 0), paved)
		local p = Vector3.new(l[1], if hit then hit.Position.Y else l[2], l[3])
		if place(mapKit, "Streetlight_Single", CFrame.lookAt(p, p + Vector3.new(l[4], 0, l[5])), root) then
			made.lamps += 1
		end
	end
end
if RADIUS == math.huge then -- the lattice tower on its level plot; its feet stand 130 apart and cars pass between them
	local q = D.landmark
	local p = Vector3.new(q.x, 0, q.z)
	local flat = CFrame.lookAt(p, p + Vector3.new(q.fx, 0, q.fz))
	local hi, lo = ground(flat, q.size, q.size, 17)
	local cf = flat + Vector3.new(0, hi + 0.1, 0)
	part("TowerPlot", Vector3.new(q.size, hi - lo + 3, q.size), cf * CFrame.new(0, -(hi - lo + 3) / 2, 0), STONE, Enum.Material.Concrete, root)
	local m = place(kit, "Shin_LatticeTower", cf, root)
	if m then
		towerLight(m, "LatticeTower", { A = Color3.fromRGB(107, 26, 204), B = Color3.fromRGB(255, 40, 130), C = Color3.fromRGB(60, 230, 255) })
		glow(m:FindFirstChild("Windows"), WINDOWS[1], "StreetLight")
		glow(m:FindFirstChild("Beacon"), Color3.fromRGB(255, 40, 40), "NeonSign")
	end
end
-- Only walls, roofs and lamps cast shadows: glowing parts, signs and thin lines don't need any, and every shadow is drawn again
for _, p in root:GetDescendants() do
	if p:IsA("BasePart") and p.Name ~= "Body" and p.Name ~= "Trim" and p.Name ~= "Foundation" and p.Name ~= "StationPad" and p.Name:sub(1, 5) ~= "Foot_" and not (p.Parent and p.Parent.Name == "Streetlight_Single") then
		p.CastShadow = false
	end
end
-- The crossing's square: terrain exactly level with it showed through in spots
local Q = D.plaza -- x, top, z, size
terrain:FillBlock(CFrame.new(Q[1], Q[2] + 2.5, Q[3]), Vector3.new(Q[4] - 4, 11, Q[4] - 4), Enum.Material.Air)

local gone = {}
for n, c in missing do
	table.insert(gone, n .. " x" .. c)
end
return ("BuildShinbaya: %d buildings, %d signs, %d lamps, %d parts, station ramps drop %.1f at most, missing: %s, ground not as planned: %s"):format(
	made.buildings, made.signs, made.lamps, made.parts, step, if #gone > 0 then table.concat(gone, ", ") else "nothing", if #uneven > 0 then table.concat(uneven, "; ") else "nowhere")
