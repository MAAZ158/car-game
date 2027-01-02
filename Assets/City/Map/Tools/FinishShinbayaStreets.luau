--!nocheck
-- Shinbaya's streets: worn asphalt, paint, drains, edge lines, paved pavements with the yellow strip for the blind. Run in EDIT mode in CarGame_MapV2 after ImportStreetKit (and after
-- BuildJunctions / BuildShinbayaLanes, when those were run anew). Reads ServerStorage.MapV2Data.ShinbayaStreets (Data/shinbaya_streets.json as text).
-- The road itself isn't changed: the sheets lie 0.04 to 0.1 over it, don't collide, and the rain still finds its roads. A rerun replaces City.ShinbayaStreets. UNDO = true: all as before.
local TRIAL = false -- true: only within 320 studs of Lane 39
local UNDO = false
local TRIAL_AT, TRIAL_R = Vector3.new(1420, 16, 780), 320
assert(game.PlaceId == 101347881120570, "FinishShinbayaStreets: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local city, V3 = workspace.City, Vector3.new
local LINE, PAVE = Color3.fromRGB(152, 149, 141), Color3.new(0.78, 0.78, 0.78) -- [TUNE] PAVE times the picture
local ROOM = Color3.fromRGB(104, 92, 76) -- nearly grey: as neon at night every brown turns into loud orange
local CALM = { Shin_ScreenBlock = true, Shin_DepartmentStore = true } -- their orange windows stood out from everything
local old = city:FindFirstChild("ShinbayaStreets")
if old then
	old:Destroy()
end
for _, p in CS:GetTagged("TokyoPave") do
	p.MaterialVariant, p.Color = "", p:GetAttribute("WetColor")
	p:SetAttribute("WetColor", nil)
	p:SetAttribute("DryColor", nil)
	CS:RemoveTag(p, "TokyoPave")
end
for _, p in CS:GetTagged("TokyoCalm") do
	p:SetAttribute("NeonColor", p:GetAttribute("LoudColor"))
	p:SetAttribute("LoudColor", nil)
	CS:RemoveTag(p, "TokyoCalm")
end
if UNDO then
	return "FinishShinbayaStreets: everything as before"
end
local kit = assert(store:FindFirstChild("StreetKit"), "FinishShinbayaStreets: no StreetKit (ImportStreetKit)")
local D = HS:JSONDecode(assert(store.MapV2Data:FindFirstChild("ShinbayaStreets"), "FinishShinbayaStreets: MapV2Data.ShinbayaStreets is missing").Value)
local root = Instance.new("Folder")
root.Name = "ShinbayaStreets"
root.Parent = city
local paved = RaycastParams.new()
paved.FilterType, paved.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { city.Roads, city:FindFirstChild("ShinbayaLanes") }
local all = RaycastParams.new() -- at the junctions the road on top is a RoadStrip of City.Expressway; asked only from 4 above the ground, so never the deck up there
all.FilterType, all.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { city.Roads, city:FindFirstChild("ShinbayaLanes"), city:FindFirstChild("Expressway") }
local function inside(p)
	return not TRIAL or (p - TRIAL_AT).Magnitude < TRIAL_R
end
local function road(x, y, z)
	if not y then
		local ground = workspace:Raycast(V3(x, 90, z), V3(0, -120, 0), paved)
		if not ground then
			return nil
		end
		y = ground.Position.Y
	end
	local h = workspace:Raycast(V3(x, y + 4, z), V3(0, -9, 0), all)
	return if h and h.Material == Enum.Material.Asphalt then h.Position else nil
end
local count, skipped = {}, {}
local function add(list, k)
	list[k] = (list[k] or 0) + 1
end
local FAR = { Long = 420, Short = 320, Tomare = 480, Speed = 420, Arrow = 480, Dash = 420, Edge = 420, Grate = 200, Tactile = 300 }
local function finish(p, kind)
	p:SetAttribute("FarAt", FAR[kind])
	CS:AddTag(p, "FarHide")
	p.Parent = root
	add(count, kind)
end
local function sheet(name, cf, scale, stretch)
	local src = kit:FindFirstChild(name) or error("FinishShinbayaStreets: no sheet " .. name)
	local p = src:Clone()
	local m, k = src:GetAttribute("Middle"), stretch or scale
	p.Size = V3(src.Size.X * scale, src.Size.Y, src.Size.Z * k)
	p.CFrame = cf * CFrame.new(m.X * scale, 0, m.Z * k)
	return p
end
local function bar(name, a, b, width, lift) -- a flat line from a to b
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = name, true, false, false, false, false
	p.Size, p.Color, p.Material = V3(width, 0.05, (b - a).Magnitude), LINE, Enum.Material.SmoothPlastic
	p.CFrame = CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, lift, 0)
	return p
end
-- Flat enough? Fifteen points of the road under it must lie in one plane
local function bed(x, y, z, dir, w, l)
	local right, pts, mid = V3(-dir.Z, 0, dir.X), {}, Vector3.zero
	for i = -1, 1 do
		for k = -2, 2 do
			local q = V3(x, 0, z) + right * (i * w / 2) + dir * (k * l / 4)
			local h = road(q.X, y, q.Z)
			if not h then
				return nil, "no road"
			end
			table.insert(pts, h)
			mid += h / 15
		end
	end
	local up = ((pts[15] - pts[1]):Cross(pts[5] - pts[11])).Unit
	up = if up.Y < 0 then -up else up
	local most = 0
	for _, p in pts do
		most = math.max(most, math.abs((p - mid):Dot(up)))
	end
	if most > 0.08 then
		return nil, "not flat"
	end
	return CFrame.lookAlong(mid + up * (0.04 + most), (dir - up * dir:Dot(up)).Unit, up)
end
local PAINT = { Tomare = V3(4.6, 0, 12.6), Speed30 = V3(5, 0, 10), Speed40 = V3(5, 0, 10), Arrow = V3(2.8, 0, 11.2) }
for i, q in D.items do
	local name, x, y, z, dir, s = q[1], q[2], q[3], q[4], V3(q[5], 0, q[6]).Unit, q[7]
	if typeof(y) ~= "number" then -- null: a lane, its height isn't in the data
		y = nil
	end
	if not inside(V3(x, y or 16, z)) then
		continue
	end
	local kind = name:match("^%a+")
	if kind == "Dash" then
		local a, b = road(x - dir.X * 7.5, y, z - dir.Z * 7.5), road(x + dir.X * 7.5, y, z + dir.Z * 7.5)
		if a and b then
			finish(bar("Dash", a, b, 0.5, 0.035), "Dash")
		else
			add(skipped, "Dash: no road")
		end
	else
		local long = kind == "Long"
		local w, l = 22 * s, (if long then 44 else 20) * s
		if PAINT[name] then
			w, l = PAINT[name].X * s, PAINT[name].Z * s
		end
		local cf, why = bed(x, y, z, dir, w, l)
		if cf then
			finish(sheet(name, cf, s), kind)
		elseif long then -- two short ones bend better than a long one
			for _, k in { -0.27, 0.27 } do
				local c2, w2 = bed(x + dir.X * l * k, y, z + dir.Z * l * k, dir, w, 20 * s)
				if c2 then
					finish(sheet("Short_" .. ((i + (if k > 0 then 1 else 0)) % 6 + 1), c2, s), "Short")
				else
					add(skipped, "Long: " .. w2)
				end
			end
		else
			add(skipped, kind .. ": " .. why)
		end
	end
	if i % 60 == 0 then
		task.wait()
	end
end
-- Along the kerbs: pavers, edge lines, drains, and on the wide streets the yellow strip
local n = 0
for _, p in city.JunctionProps:GetDescendants() do
	if p.Name ~= "Pavement" or p:GetAttribute("RoadId") ~= "Shinbaya_Streets" or not inside(p.Position) then
		continue
	end
	p:SetAttribute("WetColor", p.Color)
	p:SetAttribute("DryColor", PAVE)
	p.MaterialVariant, p.Color = "TokyoPavers", PAVE
	CS:AddTag(p, "TokyoPave")
	n += 1
	local half, top = p.Size.X / 2, p.CFrame * CFrame.new(0, p.Size.Y / 2, 0)
	local len, side = p.Size.Z, 0
	for _, k in { -1, 1 } do -- where is the road?
		local at = (top * CFrame.new(k * (half + 3), 0, 0)).Position
		local h = road(at.X, at.Y, at.Z)
		if h and h.Y < top.Y and h.Y > top.Y - 1 then
			side = k
		end
	end
	if side ~= 0 and len > 2 then
		local ends = {}
		for _, k in { -1, 1 } do
			local at = (top * CFrame.new(side * (half + 1 + 1.7), 0, k * (len / 2 - 0.05))).Position
			ends[#ends + 1] = road(at.X, at.Y, at.Z)
		end
		local even = #ends == 2
		for _, k in if even then { 0.25, 0.5, 0.75 } else {} do -- no line over a dip or through a bump
			local at = ends[1]:Lerp(ends[2], k)
			local h = road(at.X, at.Y, at.Z)
			even = even and h ~= nil and math.abs(h.Y - at.Y) < 0.06
		end
		if even then
			finish(bar("EdgeLine", ends[1], ends[2], 0.5, 0.03), "Edge")
		else
			add(skipped, "Edge: not flat or no road")
		end
		if len > 24 and n % 2 == 0 then
			local at = (top * CFrame.new(side * (half + 1 + 0.75), 0, 0)).Position
			local h = road(at.X, at.Y, at.Z)
			if h then
				finish(sheet("Grate", CFrame.lookAlong(h + V3(0, 0.05, 0), top.LookVector, top.UpVector), 1), "Grate")
			end
		end
		local far = (top * CFrame.new(side * (half + 1 + 34), 0, 0)).Position
		if len > 5 and road(far.X, far.Y, far.Z) then -- still road 34 from the kerb: a wide street
			local pieces = if len > 90 then 2 else 1
			local one = len / pieces
			local unit = if one < 11.3 then 8 elseif one < 22.6 then 16 elseif one < 45 then 32 else 64
			for k = 1, pieces do
				finish(sheet("Tactile_" .. unit, top * CFrame.new(side * 0.6, 0.03, -len / 2 + one * (k - 0.5)), 1, one / unit), "Tactile")
			end
		end
	end
	if n % 60 == 0 then
		task.wait()
	end
end
local calm = 0
for _, m in CS:GetTagged("ShinBuilding") do
	for _, p in if CALM[m.Name] and inside(m:GetPivot().Position) then m:GetDescendants() else {} do
		local c = p:IsA("BasePart") and p:GetAttribute("NeonColor")
		if c then
			p:SetAttribute("LoudColor", c)
			local g = c:Lerp(Color3.fromRGB(150, 116, 80), 0.6)
			p:SetAttribute("NeonColor", if p.Name:match("^Neon") then Color3.new(g.R * 0.72, g.G * 0.72, g.B * 0.72) else ROOM)
			CS:AddTag(p, "TokyoCalm")
			calm += 1
		end
	end
end
local function list(t)
	local o = {}
	for k, v in t do
		table.insert(o, k .. " " .. v)
	end
	table.sort(o)
	return table.concat(o, ", ")
end
local msg = ("FinishShinbayaStreets%s: %s; pavement pieces %d; calmer windows %d; left out: %s"):format(if TRIAL then " (trial)" else "", list(count), n, calm, list(skipped))
print(msg)
return msg
