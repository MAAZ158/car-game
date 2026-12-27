T='/home/claude/car-game/Assets/City/Map/Tools/';s=open(T+'BuildNishiGround.luau').read()
def cut(a,b): i=s.index(a);return s[i:s.index(b,i)]
head='''--!nocheck
-- Kita, step 1: the hill, streets, stairs, the tunnel, yards, ponds. Run in EDIT mode in CarGame_MapV2. Reads two texts in ServerStorage.MapV2Data:
-- KitaGround (Data/kita_ground.json) and KitaHeights (Data/kita_heights.txt). Everything lies on ONE height surface worked out beforehand
-- (Tools/kita/ground.py). The terrain itself is raised here with WriteVoxels, only inside the blocks: streets that exist, their pavements and the dealership plot
-- stay as they are, and the last 16 studs beside them blend from the measured ground. Ends at existing streets are measured, the last 60 studs follow.
-- A rerun replaces City.Kita.Ground; the untouched terrain is kept in ServerStorage.Kita_Terrain_before and pasted back first. BuildKita has to run again afterwards.
assert(game.PlaceId == 101347881120570, "BuildKitaGround: wrong place, only CarGame_MapV2 (101347881120570)")
'''
a=cut('local CS, HS, store','local made, missing').replace('NishiGround','KitaGround').replace('"NishiKit", "MidKit"','"KitaKit", "MidKit"').replace('MapV2Nishi','MapV2Kita').replace('"Nishi"','"Kita"').replace('BuildNishi','BuildKita')
i=a.index('local CONCRETE');a=a[:i]+'''local CONCRETE, ASPHALT, LANE, EDGE, BANK, COBBLE = rgb(100, 94, 87), rgb(62, 62, 66), rgb(88, 83, 78), rgb(132, 127, 118), rgb(94, 114, 66), rgb(118, 110, 100)
local STONE, STEP, GRAVEL, PATH, WOOD, WATER, LINE = rgb(112, 107, 99), rgb(146, 138, 125), rgb(158, 148, 130), rgb(150, 132, 102), rgb(92, 58, 42), rgb(44, 84, 92), rgb(206, 204, 196)
local BRICK, WARM = rgb(120, 72, 56), rgb(255, 176, 96)
'''
b=cut('local made, missing','-- Untouched ground').replace('V3(x, 70, z), V3(0, -140, 0)','V3(x, 130, z), V3(0, -200, 0)').replace('else 18','else 30')
c=cut('-- Untouched ground','-- 1. The whole district').replace('Nishi_','Kita_').replace('-4, b[2] / 4)','-4, b[2] / 4)').replace('b[3] / 4 - 1, 16,','b[3] / 4 - 1, 27,')
d=cut('-- 2. Streets: points','local function clear(').replace('openKerb(V3(-1847, 28, 1219), V3(0, 0, -1), V3(1, 0, 0), 26) -- the car wash\'s way in from the north\n','').replace('-- 2. Streets','-- 1. Streets',1).replace('4 / 8 room for a pavement there, 16 line','16 line, 32 / 64 low wall at the right / left edge')
surf=r'''
-- 2. The surface. Heights on a grid of 8 (two letters each), D.ok = runs of columns that may change
local text = store.MapV2Data:WaitForChild("KitaHeights").Value
local X0, Z0, GN, GM, LOW, SPAN = table.unpack(D.grid)
assert(#text == GN * GM * 2, ("KitaHeights: %d letters, expected %d"):format(#text, GN * GM * 2))
local code = {}
for i = 1, 64 do
	code[("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"):byte(i)] = i - 1
end
local function node(i, j)
	local k = (math.clamp(j, 0, GM - 1) * GN + math.clamp(i, 0, GN - 1)) * 2 + 1
	return LOW + (code[text:byte(k)] * 64 + code[text:byte(k + 1)]) / 4095 * SPAN
end
local function planned(x, z)
	local u, v = (x - X0) / 8, (z - Z0) / 8
	local i, j = math.floor(u), math.floor(v)
	local a, b = u - i, v - j
	return (node(i, j) * (1 - a) + node(i + 1, j) * a) * (1 - b) + (node(i, j + 1) * (1 - a) + node(i + 1, j + 1) * a) * b
end
local NC, NR = 276, #D.ok -- columns of 4
local inside, cap = {}, {} -- per column: distance to the edge in columns (4 = free), highest ground allowed
for r, runs in D.ok do
	for k = 1, #runs, 2 do
		for i = runs[k], runs[k + 1] do
			inside[(r - 1) * NC + i] = 4
		end
	end
end
for _, way in { { 0, NR - 1, 1, 0, NC - 1, 1 }, { NR - 1, 0, -1, NC - 1, 0, -1 } } do
	for j = way[1], way[2], way[3] do
		for i = way[4], way[5], way[6] do
			local k = j * NC + i
			if inside[k] then
				local side = if i - way[6] < 0 or i - way[6] >= NC then 0 else inside[k - way[6]] or 0
				inside[k] = math.min(inside[k], side + 1, (inside[k - way[3] * NC] or 0) + 1)
			end
		end
	end
end
local function columns(x0, z0, x1, z1, fn)
	for j = math.max(0, math.floor((z0 - Z0) / 4)), math.min(NR - 1, math.floor((z1 - Z0) / 4)) do
		for i = math.max(0, math.floor((x0 - X0) / 4)), math.min(NC - 1, math.floor((x1 - X0) / 4)) do
			fn(j * NC + i, X0 + i * 4 + 2, Z0 + j * 4 + 2)
		end
	end
end
local function under(a, b, half, drop, deep, fn) -- ground under a strip from a to b lies drop below it
	local dir = V3(b.X - a.X, 0, b.Z - a.Z)
	local len = dir.Magnitude
	dir /= len
	columns(math.min(a.X, b.X) - half - 4, math.min(a.Z, b.Z) - half - 4, math.max(a.X, b.X) + half + 4, math.max(a.Z, b.Z) + half + 4, function(k, x, z)
		local v = V3(x - a.X, 0, z - a.Z)
		local s = v:Dot(dir)
		local off = (v - dir * s).Magnitude
		if s > -2.5 and s < len + 2.5 and off < half + 3 then
			local y = a.Y + (b.Y - a.Y) * math.clamp(s / len, 0, 1)
			if fn then
				fn(k, y, off)
			else
				cap[k] = math.min(cap[k] or 999, y - (if off < half then drop else deep))
			end
		end
	end)
end
for _, s in D.streets do
	if not s.t then
		for i = 2, #s.p do
			local p, q = s.p[i - 1], s.p[i]
			under(V3(p[1], p[3] + fix(p[1], p[2]), p[2]), V3(q[1], q[3] + fix(q[1], q[2]), q[2]), s.w / 2, 1, 0.25)
		end
	end
end
for _, t in D.steps do
	local h = V3(t[5], 0, t[6]) * (t[4] / 2 + 1)
	local at = V3(t[1], t[3], t[2])
	under(at - h, at + h, t[7] / 2 + 1, 1.3, 0.8)
end
for _, y in D.yards do
	columns(y[1], y[2], y[3] - 0.1, y[4] - 0.1, function(k)
		cap[k] = math.min(cap[k] or 999, y[5] - 1)
	end)
end
local bore, dug = {}, {} -- covered part of the tunnel: { lowest air, highest air }; open part: height of the ground
for _, t in D.tunnel do
	local a, b = V3(t[1], t[3], t[2]), V3(t[4], t[6], t[5])
	under(a, b, 14.6, 0, 0, function(k, y)
		if t[7] == 1 then
			bore[k] = { y - 2.2, y + 20 }
		else
			dug[k] = math.min(dug[k] or 999, y - 2.2)
		end
	end)
end
for k in bore do -- a column at the mouth belongs to one of the two
	local x = X0 + k % NC * 4 + 2
	if x > D.gates[1][1] + 3 and x < D.gates[2][1] - 3 then
		dug[k] = nil
	else
		dug[k], bore[k] = math.min(dug[k] or 999, bore[k][1]), nil
	end
end
for k, y in dug do
	cap[k] = math.min(cap[k] or 999, y)
end
local deepest, highest, changed = 0, 0, 0
for _, r in D.regions do
	local x1, z1 = math.min(r[3], X0 + NC * 4), math.min(r[4], Z0 + NR * 4)
	if r[1] < x1 and r[2] < z1 then
		local region = Region3.new(V3(r[1], -16, r[2]), V3(x1, 112, z1))
		local mats, occ = workspace.Terrain:ReadVoxels(region, 4)
		for ix = 1, (x1 - r[1]) / 4 do
			for iz = 1, (z1 - r[2]) / 4 do
				local x, z = r[1] + ix * 4 - 2, r[2] + iz * 4 - 2
				local k = (z - 2 - Z0) / 4 * NC + (x - 2 - X0) / 4
				local w = inside[k]
				if not w and not (cap[k] or bore[k]) then
					continue
				end
				local old = -16
				for iy = 32, 1, -1 do
					local m = mats[ix][iy][iz]
					if m ~= M.Air and m ~= M.Water and occ[ix][iy][iz] > 0.02 then
						old = -16 + (iy - 1) * 4 + occ[ix][iy][iz] * 4
						break
					end
				end
				local want = if w then old + (planned(x, z) - old) * w / 4 else old
				local steepness = math.max(math.abs(planned(x + 6, z) - planned(x - 6, z)), math.abs(planned(x, z + 6) - planned(x, z - 6))) / 12
				if cap[k] then
					want = math.min(want, cap[k])
				end
				deepest, highest, changed = math.min(deepest, want - old), math.max(highest, want - old), changed + 1
				local top = if steepness > 0.75 then M.Slate else M.LeafyGrass
				local tube = bore[k]
				for iy = 1, 32 do
					local base = -16 + (iy - 1) * 4
					if base + 4 < math.min(old, want) - 8 and not (tube and base + 4 > tube[1]) then
						continue
					end
					local full = math.clamp((want - base) / 4, 0, 1)
					if tube and base + 4 > tube[1] and base + 2 < tube[2] then
						full = math.clamp((tube[1] - base) / 4, 0, 1)
					end
					if full <= 0.02 then
						mats[ix][iy][iz], occ[ix][iy][iz] = M.Air, 0
					else
						mats[ix][iy][iz], occ[ix][iy][iz] = (if base > want - 9 then top else M.Ground), full
					end
				end
			end
		end
		workspace.Terrain:WriteVoxels(region, 4, mats, occ)
		task.wait()
	end
end
task.wait(1)
local buried = {} -- things that stood in the blocks before: only reported
for _, r in D.regions do
	for _, p in workspace:GetPartBoundsInBox(CFrame.new((r[1] + r[3]) / 2, 40, (r[2] + r[4]) / 2), V3(r[3] - r[1], 90, r[4] - r[2]), others) do
		local q = p.Position
		local k = math.floor((q.Z - Z0) / 4) * NC + math.floor((q.X - X0) / 4)
		if inside[k] and q.X < X0 + NC * 4 and p.Transparency < 1 then
			local top = p
			while top.Parent and top.Parent ~= workspace and top.Parent.Parent ~= workspace and top.Parent.Parent ~= workspace:FindFirstChild("City") do
				top = top.Parent
			end
			local n = (if top.Parent then top.Parent.Name .. "." else "") .. top.Name
			buried[n] = (buried[n] or 0) + 1
		end
	end
end
'''
e=cut('local function clear(','-- 3. Lots: tiles')
e=e.replace('''				local out = w / 2
				if s.c == 0 and bit32.btest(f, k * 4) then
					clear(cf * CFrame.new(u * (w / 2 + 3.5), 0, 0), 7, len)
					part("Walk", V3(7, 2, len + 0.1 + over * 0.6), cf * CFrame.new(u * (w / 2 + 3.4), -0.96, 0), PAVE, M.Pavement):SetAttribute("Trim", if s.id:find("river") then true else nil)
					out += 6.9
				end
				shoulder(cf * CFrame.new(u * out, 0, 0), u, len)
''','''				if not s.t then
					shoulder(cf * CFrame.new(u * w / 2, 0, 0), u, len)
				end
''')
e=e.replace('''		if bit32.btest(f, 16) then
			if s.c == 2 then
				part("RoadLine", V3(0.8, 0.05, len + 0.1), cf * CFrame.new(0, 0.03, 0), LINE, M.SmoothPlastic, GHOST)
			elseif''','''		for k, u in { 1, -1 } do -- low stone wall where the ground falls away
			if bit32.btest(f, k * 32) then
				part("RoadWall", V3(1.4, 4.4, len + 0.1 + over * 0.5), cf * CFrame.new(u * (w / 2 + 0.7), 0.4, 0), STONE, M.Slate)
			end
		end
		if bit32.btest(f, 16) then
			if''')
e=e.replace('		clear(cf, w, len)\n','''		local mid = (a.X + b.X) / 2
		local covered = s.t and mid > D.gates[1][1] - 8 and mid < D.gates[2][1] + 8
		if not covered then -- there the hill lies on top
			clear(cf, w, len)
		end
''').replace('if s.c == 1 then LANE else ASPHALT, M.Asphalt','if s.c == 0 then ASPHALT elseif s.c == 1 then LANE else COBBLE, if s.c == 3 then M.Cobblestone else M.Asphalt')
e=e.replace('CFrame.new(0, 4, 0), V3(w - 1, 5, len), others)','CFrame.new(0, 4, 0), V3(w - 1, 5, len), others)')
rest=r'''-- 4. Stairs
for _, t in D.steps do
	local at = V3(t[1], t[3], t[2])
	part("Step", V3(t[7], 2.4, t[4] + 0.5), CFrame.lookAt(at, at + V3(t[5], 0, t[6])) * CFrame.new(0, -1.2, 0), STEP, M.Slate)
end
for _, q in D.walls do
	local a, b = V3(q[1], q[3] + 1.5, q[2]), V3(q[4], q[6] + 1.5, q[5])
	part("StairWall", V3(1.2, 4.6, (b - a).Magnitude + 0.3), CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -2.3, 0), STONE, M.Slate)
end
for _, q in D.bollards do
	cylinder("Bollard", 1.2, 3.2, V3(q[1], ground(q[1], q[2]) - 0.2, q[2]), STONE, M.Slate)
end

-- 5. Tunnel: box under the hill, open cuttings before it
for i, t in D.tunnel do
	local a, b = V3(t[1], t[3], t[2]), V3(t[4], t[6], t[5])
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	if t[7] == 1 then
		for _, u in { -16, 16 } do
			part("TunnelWall", V3(4, 24, len + 0.1), cf * CFrame.new(u, 9.5, 0), BRICK, M.Brick)
			part("TunnelFoot", V3(0.5, 2.6, len + 0.1), cf * CFrame.new(u - math.sign(u) * 2.1, 1.2, 0), STONE, M.Slate, GHOST)
		end
		part("TunnelRoof", V3(36, 3, len + 0.1), cf * CFrame.new(0, 20.5, 0), BRICK, M.Brick)
		for _, u in { -1, 1 } do -- slanted corners: it looks vaulted
			part("TunnelRoof", V3(8, 1, len + 0.1), cf * CFrame.new(u * 11.6, 16.8, 0) * CFrame.Angles(0, 0, math.rad(-45 * u)), BRICK, M.Brick)
		end
		if i % 2 == 0 then
			for _, u in { -13.6, 13.6 } do
				local l = part("TunnelLamp", V3(0.8, 1.6, 1.6), cf * CFrame.new(u, 9.5, 0), WARM, M.Neon, GHOST)
				light(l, 26, 0.8, nil, rgb(255, 190, 120))
			end
		end
	elseif t[7] == 0 then
		for k, u in { -1, 1 } do -- k 1: left of the way east = north
			local top = t[7 + k] + 1.6
			local low = math.min(a.Y, b.Y) - 2.5
			local m = cf * CFrame.new(u * 16, 0, 0)
			local flatcf = CFrame.lookAt(V3(m.X, (top + low) / 2, m.Z), V3(m.X, (top + low) / 2, m.Z) + V3(b.X - a.X, 0, b.Z - a.Z))
			part("CuttingWall", V3(4, top - low, len + 0.1), flatcf, BRICK, M.Brick)
			part("CuttingTop", V3(4.6, 0.8, len + 0.1), flatcf * CFrame.new(0, (top - low) / 2 + 0.4, 0), STONE, M.Slate)
		end
	end
end
for _, g in D.gates do
	local at = V3(g[1], g[3], g[2])
	place("Kita_TunnelGate", CFrame.lookAt(at, at + V3(g[4], 0, 0)))
end

-- 6. Yards { x0, z0, x1, z1, height, kind }: 1 stone, 2 gravel, 3 car park on the hill; rail, bays
local YARD = { { rgb(128, 121, 110), M.Pavement }, { GRAVEL, M.Pebble }, { rgb(74, 73, 76), M.Asphalt } }
for _, y in D.yards do
	local w, d = y[3] - y[1], y[4] - y[2]
	local cf = CFrame.new((y[1] + y[3]) / 2, y[5], (y[2] + y[4]) / 2)
	clear(cf, w, d)
	local p = part("Yard", V3(w, 5, d), cf * CFrame.new(0, -2.5, 0), YARD[y[6]][1], YARD[y[6]][2])
	if y[6] == 3 then
		p:SetAttribute("Drive", true)
	end
end
for _, q in D.rail do
	local a, b = V3(q[1], q[5], q[2]), V3(q[3], q[5], q[4])
	local cf, len = CFrame.lookAt((a + b) / 2, b), (b - a).Magnitude
	part("LookoutWall", V3(1.6, 4.2, len + 1.6), cf * CFrame.new(0, 0.6, 0), STONE, M.Slate)
	part("LookoutRail", V3(0.5, 0.5, len), cf * CFrame.new(0, 4.2, 0), WOOD, M.Wood)
	for _, v in { -0.5, 0, 0.5 } do
		part("LookoutPost", V3(0.6, 1.6, 0.6), cf * CFrame.new(0, 3.3, v * (len - 0.6)), WOOD, M.Wood)
	end
end
for _, q in D.bays do
	part("RoadLine", V3(0.5, 0.06, q[3] - q[2]), CFrame.new(q[1], D.yards[1][5] + 0.03, (q[2] + q[3]) / 2), LINE, M.SmoothPlastic, GHOST)
end

-- 7. Ponds, paths, benches
local rng = Random.new(5)
for _, pond in D.ponds do
	for i, s in pond.strips do -- deeper and wider than the bed: a cell that is only partly dug keeps ground above the water
		local z = s[3] + (if i == 1 then 2 elseif i == #pond.strips then -2 else 0)
		air(CFrame.new((s[1] + s[2]) / 2, pond.y + 1, z), V3(s[2] - s[1], 14, 8))
	end
	task.wait(0.5)
	for _, s in pond.strips do
		local cf, w = CFrame.new((s[1] + s[2]) / 2, pond.y, s[3]), s[2] - s[1]
		part("PondBed", V3(w + 3, 2, 4.05), cf * CFrame.new(0, -2.4, 0), rgb(84, 80, 66), M.Slate)
		part("PondWater", V3(w + 1.5, 0.2, 4.05), cf * CFrame.new(0, -0.1, 0), WATER, M.Glass, { CanCollide = false, CanQuery = false, Reflectance = 0.12 })
	end
	for _, s in pond.stones do
		local k = rng:NextNumber(90, 122)
		part("Stone", V3(s[3], s[3] * 0.6, s[3] * 0.8), CFrame.new(s[1], pond.y + 0.6, s[2]) * CFrame.Angles(rng:NextNumber(-0.3, 0.3), rng:NextNumber(0, 6), rng:NextNumber(-0.3, 0.3)), rgb(k, k - 3, k - 9), M.Slate)
	end
end
'''+cut('for _, P in D.paths do','local TREES = {').replace('{ 2.5','{ 2.5')+r'''for _, b in D.bench do
	local at = V3(b[1], land(b[1], b[2]), b[2])
	place("Street_Bench_Wood", CFrame.lookAt(at, at + V3(b[3], 0, b[4])))
end

-- 8. Light: old double lamps along the lanes, lantern posts on the walls of the stairs and in the alley
local lamps, posts = 0, 0
for _, l in D.lamps do
	local yard = l[1] > D.yards[1][1] - 1 and l[1] < D.yards[4][3] + 1 and l[2] > D.yards[1][2] - 1 and l[2] < D.yards[4][4] + 1
	if place("Kiri_Lamp_DoubleArm", CFrame.new(l[1], if yard then D.yards[1][5] else land(l[1], l[2]) - 0.1, l[2]) * CFrame.Angles(0, math.rad(l[3]), 0)) then
		lamps += 1
	end
end
for i, q in D.posts do
	local m = place("Kita_LanternPost", CFrame.new(q[1], q[3], q[2]) * CFrame.Angles(0, math.rad(q[4]), 0))
	if m then
		posts += 1
		if i % 3 == 0 then -- not every one: phones
			local p = part("PostLight", V3(0.4, 0.4, 0.4), CFrame.new(q[1], q[3] + 7, q[2]), WARM, M.Neon, { CanCollide = false, CanQuery = false, Transparency = 1 }, m)
			light(p, 22, 0.8, nil, rgb(255, 186, 112))
		end
	end
end

'''
j=cut('local function join(t)','local msg =')
end=r'''local msg = ("BuildKitaGround: %d streets, steepest %.1f %%, %d ground columns, lowered by %.1f at most, raised by %.1f; %d steps, %d tunnel pieces, %d lamps, %d lantern posts, %d plain parts; missing: %s\nends, measured minus planned height: %s\nkerbs opened: %s\nin the way of the streets: %s\nstood in the blocks before (look at these, maybe they are under the hill now): %s"):format(
	#D.streets, steep * 100, changed, -deepest, highest, #D.steps, #D.tunnel, lamps, posts, made.parts, join(missing), join(ends), join(kerbs), join(inway), join(buried))
print(msg)
return msg
'''
e=e.replace('if drop > 0.5 and drop < 6','if drop > 1.2 and drop < 6').replace('CFrame.new(0, -0.5, 0), BANK, M.Ground)','CFrame.new(0, -0.5, 0), BANK, M.LeafyGrass)')
open(T+'BuildKitaGround.luau','w').write(head+a+b+c+d+surf+e+rest+j+end)
