--!nocheck
-- Shinbaya's street life: poles and wires, signals, railings, lanterns, boards, flags, bicycles, plants, crates, bins, signs, steam. Run in EDIT mode in CarGame_MapV2 after ImportClutterKit.
-- Reads ServerStorage.MapV2Data.ShinbayaClutter (Data/shinbaya_clutter.json as text). Only the poles of wires and signals collide; everything else is to look at, so no car gets caught.
-- A rerun replaces City.ShinbayaClutter. UNDO = true: gone, and the lamps as before.
local TRIAL = false -- true: only within 320 studs of Lane 39
local UNDO = false
local TRIAL_AT, TRIAL_R = Vector3.new(1420, 16, 780), 320
assert(game.PlaceId == 101347881120570, "BuildShinbayaClutter: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, HS, store = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("ServerStorage")
local city, V3, UP = workspace.City, Vector3.new, Vector3.new(0, 1, 0)
local old = city:FindFirstChild("ShinbayaClutter")
if old then
	old:Destroy()
end
for _, l in CS:GetTagged("TokyoWarm") do
	l.Color, l.Brightness = l:GetAttribute("OldColor"), l:GetAttribute("OldBrightness")
	l:SetAttribute("OldColor", nil)
	l:SetAttribute("OldBrightness", nil)
	CS:RemoveTag(l, "TokyoWarm")
end
if UNDO then
	return "BuildShinbayaClutter: gone, lamps as before"
end
local kit = assert(store:FindFirstChild("ClutterKit"), "BuildShinbayaClutter: no ClutterKit (ImportClutterKit)")
local D = HS:JSONDecode(assert(store.MapV2Data:FindFirstChild("ShinbayaClutter"), "BuildShinbayaClutter: MapV2Data.ShinbayaClutter is missing").Value)
local root = Instance.new("Folder")
root.Name, root.Parent = "ShinbayaClutter", city
local ray, box = RaycastParams.new(), OverlapParams.new()
ray.FilterType, ray.FilterDescendantsInstances, ray.RespectCanCollide, ray.IgnoreWater = Enum.RaycastFilterType.Exclude, { root }, true, true
box.FilterType, box.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { root, workspace.Terrain }
local FAR = { -- studs; [TUNE] first if the iPad needs less to draw
	Bikes = 170, Plants = 160, Crates = 170, Bags = 170, Bins = 180, Cabinet = 200, Board = 260, Flag = 240, Lantern = 280, Lanterns = 450, Railing = 260, Sign = 220,
	Pole_Shaft = 600, Pole_Top = 450, Wires = 420, House = 260, Signal_Shaft = 700, Signal_Arm = 700,
}
local GLOW = { Board = true, Lantern = true, Lanterns = true }
local count, out, poles = {}, {}, {}
local function add(list, k)
	list[k] = (list[k] or 0) + 1
end
local function inside(p)
	return not TRIAL or (p - TRIAL_AT).Magnitude < TRIAL_R
end
local function ground(x, y, z)
	local h = workspace:Raycast(V3(x, y + 6, z), V3(0, -11, 0), ray)
	return if h and h.Normal.Y > 0.9 then h.Position.Y else nil
end
local function copy(name, cf, far, parent, stretch)
	local src = kit:FindFirstChild(name) or error("BuildShinbayaClutter: no mesh " .. name)
	local p, m, k = src:Clone(), src:GetAttribute("Middle"), stretch or 1
	p.Size = V3(src.Size.X * k, src.Size.Y, src.Size.Z)
	p.CFrame = cf * CFrame.new(m.X * k, m.Y, m.Z)
	p:SetAttribute("Middle", nil)
	p:SetAttribute("FarAt", far)
	CS:AddTag(p, "FarHide")
	p.Parent = parent or root
	return p
end
-- Does something solid stand there, from 2 above the ground? Only what collides counts: the outlines of the fronts' Details reach far over the pavement
local function solidRoom(x, y, z, wide, high)
	for _, p in workspace:GetPartBoundsInBox(CFrame.new(x, y + 2 + high / 2, z), V3(wide, high, wide), box) do
		if p.CanCollide then
			return false
		end
	end
	return true
end
local function light(p, at) -- one of the travelling lights of TokyoNight may stand here
	p:SetAttribute("Shop", at)
	CS:AddTag(p, "TokyoShop")
end
-- Heights under the four corners of a thing: how much they differ (a doorstep, a slope)
local function uneven(name, at, front)
	local size, cf = kit[name].Size, CFrame.lookAlong(at, front)
	local low, high = math.huge, -math.huge
	for _, k in { -0.4, 0.4 } do
		for _, m in { -0.4, 0.4 } do
			local q = (cf * CFrame.new(size.X * k, 0, size.Z * m)).Position
			local h = ground(q.X, q.Y, q.Z)
			if not h then
				return math.huge
			end
			low, high = math.min(low, h), math.max(high, h)
		end
	end
	return high - low
end
local later = {}
for i, q in D.items do
	local name, x, y, z, front = q[1], q[2], q[3], q[4], V3(q[5], 0, q[6])
	if not inside(V3(x, y, z)) then
		continue
	end
	local kind = name:match("^%a+")
	if kind == "Wires" then
		table.insert(later, q)
		continue
	end
	local g = ground(x, y, z)
	if not g then
		add(out, kind .. ": no ground")
		continue
	end
	local at = V3(x, g, z)
	if kind == "House" then
		table.insert(later, q)
	elseif kind == "Steam" then
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency, p.Size, p.Position = "Steam", true, false, false, false, false, 1, V3(2, 0.2, 1), at
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Rate, e.Lifetime, e.Speed, e.SpreadAngle = "rbxasset://textures/particles/smoke_main.dds", 5, NumberRange.new(2.5, 4), NumberRange.new(2, 3.5), Vector2.new(12, 12)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 6) })
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.86), NumberSequenceKeypoint.new(1, 1) })
		e.Color, e.LightInfluence, e.Acceleration, e.Enabled, e.Parent = ColorSequence.new(Color3.fromRGB(200, 200, 205)), 1, V3(0.5, 0.4, 0), false, p
		CS:AddTag(p, "TokyoSteam")
		p.Parent = root
		add(count, kind)
	elseif kind == "Lanterns" then -- over the road, 5.4 m up; the front looks along the street
		local p = copy(name, CFrame.lookAlong(at + V3(0, 19.3, 0), front), FAR.Lanterns)
		CS:AddTag(p, "TokyoLit")
		light(p, at + V3(0, 15, 0))
		add(count, kind)
	elseif kind == "Pole" then
		if not solidRoom(x, g, z, 1.2, 34) then -- mostly a guard rail 0.3 too close: half a stud back, away from the road
			at -= front.Unit * 0.5
		end
		if solidRoom(at.X, g, at.Z, 1.2, 34) then
			local cf = CFrame.lookAlong(at, front)
			copy("Pole_Shaft", cf, FAR.Pole_Shaft)
			local top = copy("Pole_Top_" .. name:match("%d$"), cf, FAR.Pole_Top)
			if name == "Pole_3" then
				CS:AddTag(top, "TokyoLit")
				light(top, (cf * CFrame.new(0, 20, -4.5)).Position)
			end
			poles[x .. " " .. z] = at
			add(count, kind)
		else
			add(out, "Pole: something in the way")
		end
	elseif kind == "Signal" then
		if solidRoom(x, g, z, 1.2, 20) then
			local m = Instance.new("Model")
			m.Name = "Signal"
			local cf = CFrame.lookAlong(at, front)
			copy("Signal_Shaft", cf, FAR.Signal_Shaft, m)
			copy("Signal_Arm", cf, FAR.Signal_Arm, m)
			for _, lamp in { "Signal_Green", "Signal_Amber", "Signal_Red" } do
				local p = copy(lamp, cf, nil, m)
				CS:RemoveTag(p, "FarHide")
				p:FindFirstChildOfClass("SurfaceAppearance").EmissiveStrength = 1.6
				p.Transparency = if lamp == "Signal_Red" then 0 else 1
			end
			m:SetAttribute("Phase", q[7])
			m:SetAttribute("Start", q[8])
			m.WorldPivot = cf
			CS:AddTag(m, "TokyoSignal")
			m.Parent = root
			add(count, kind)
		else
			add(out, "Signal: something in the way")
		end
	elseif kind == "Lantern" then -- hangs on the wall
		local p = copy(name, CFrame.lookAlong(V3(x, math.max(g, y), z), front), FAR.Lantern)
		CS:AddTag(p, "TokyoLit")
		add(count, kind)
	elseif kind == "Railing" then -- 23 long: it follows the slope
		local side = CFrame.lookAlong(at, front).RightVector * 11
		local a, b = ground(x - side.X, g, z - side.Z), ground(x + side.X, g, z + side.Z)
		if not (a and b) or math.abs((a + b) / 2 - g) > 0.3 then
			add(out, "Railing: uneven ground")
		elseif solidRoom(x, g, z, 1, 1.5) then
			local right = (side + V3(0, (b - a) / 2, 0)).Unit
			copy(name, CFrame.fromMatrix(at, right, right:Cross(front.Unit)), FAR.Railing)
			add(count, kind)
		else
			add(out, "Railing: something in the way")
		end
	elseif solidRoom(x, g, z, 1, 1.5) then
		for _ = 1, 2 do -- off the doorstep, towards the road
			if uneven(name, at, front) > 0.5 then
				local q = at + front.Unit * 0.7
				at = V3(q.X, ground(q.X, g, q.Z) or g, q.Z)
			end
		end
		if uneven(name, at, front) > 0.5 then
			add(out, kind .. ": uneven ground")
			continue
		end
		local p = copy(name, CFrame.lookAlong(at, front), FAR[kind])
		if GLOW[kind] then
			CS:AddTag(p, "TokyoLit")
		end
		add(count, kind)
	else
		add(out, kind .. ": something in the way")
	end
	if i % 60 == 0 then
		task.wait()
	end
end
-- Wires last: they hang between the poles that really stand. In the mesh the wire runs to the left (-X) when the front looks at the road
for _, q in later do
	local a = poles[q[2] .. " " .. q[4]]
	if q[1] == "House" then
		if a then
			local to = V3(q[5], 0, q[6]).Unit
			copy("Wires_House", CFrame.fromMatrix(a, -to, UP), FAR.House)
			add(count, "House")
		end
		continue
	end
	local b = poles[q[7] .. " " .. q[9]]
	if not (a and b) then
		add(out, "Wires: a pole is missing")
		continue
	end
	local to = (b - a).Unit
	local right = -to
	local up = (UP - to * UP:Dot(to)).Unit
	copy("Wires", CFrame.fromMatrix(a, right, up), FAR.Wires, nil, (b - a).Magnitude / (24 / 0.28))
	add(count, "Wires")
end
-- The lamps of the district: warmer and a little weaker, so that the shops do the lighting
local warm = 0
for _, c in CS:GetTagged("MapV2Shinbaya") do
	for _, l in c:GetDescendants() do
		if l:IsA("Light") and l:FindFirstAncestor("Streetlight_Single") and inside(l:FindFirstAncestorWhichIsA("BasePart").Position) then
			l:SetAttribute("OldColor", l.Color)
			l:SetAttribute("OldBrightness", l.Brightness)
			l.Color, l.Brightness = Color3.fromRGB(255, 200, 142), l.Brightness * 0.75
			CS:AddTag(l, "TokyoWarm")
			warm += 1
		end
	end
end
local function list(t)
	local o = {}
	for k, v in t do
		table.insert(o, k .. " " .. v)
	end
	table.sort(o)
	return if #o > 0 then table.concat(o, ", ") else "nothing"
end
local msg = ("BuildShinbayaClutter%s: %s; lamps made warmer %d; left out: %s"):format(if TRIAL then " (trial)" else "", list(count), warm, list(out))
print(msg)
return msg
