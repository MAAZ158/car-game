import re
s=open('BuildBamboo.luau').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
i=s.index('assert(game.PlaceId')
s='''--!nocheck
-- Mountain forests in three parts (PART "W" west, "M" middle, "E" east): a web of narrow forest lanes, cedars and pines on every slope, and the part's places.
-- Run in EDIT mode in CarGame_MapV2 after ImportMountainKit. Made from BuildBamboo.luau with all corrections of the friend's side.
-- Reads ServerStorage.MapV2Data.MountainW1 / W2 / W3 (Data/mountain_w1.json, _w2, _w3 as text). A rerun replaces City.MountainW.
-- Before: ServerStorage.MountainW_Terrain_before; a rerun starts from it. Moved originals (rails at the mouths): ServerStorage.MountainW_Removed.
local PART = "W"
local ROOT = "Mountain" .. PART
'''+s[i:]
s=s.replace('BuildBamboo:','BuildMountain:').replace('"BuildBamboo,','"BuildMountain,')
r('read("Bamboo1"), read("Bamboo2"), read("Bamboo3")','read(ROOT .. "1"), read(ROOT .. "2"), read(ROOT .. "3")')
r('store:FindFirstChild("BambooKit"), "BuildMountain: run ImportBambooKit first"','store:FindFirstChild("MountainKit"), "BuildMountain: run ImportMountainKit first"')
r('assert(kit:GetAttribute("LitterPicture"), "BuildMountain: BambooKit has no LitterPicture")','assert(store:FindFirstChild("BambooKit") and store.BambooKit:GetAttribute("LitterPicture"), "BuildMountain: BambooKit has no LitterPicture")')
r('local TOP = 420','local TOP = 1000')
r('rgb(172, 148, 112), rgb(146, 144, 134), rgb(104, 110, 88), rgb(176, 148, 84)','rgb(142, 126, 104), rgb(138, 138, 132), rgb(94, 102, 82), rgb(104, 80, 56)')
r('if city:FindFirstChild("Bamboo") then\n\tcity.Bamboo:Destroy()','if city:FindFirstChild(ROOT) then\n\tcity[ROOT]:Destroy()')
s=s.replace('"BambooMap"','ROOT .. "Map"').replace('"BambooCut"','ROOT .. "Cut"').replace('"Bamboo_Removed"','ROOT .. "_Removed"').replace('"Bamboo_Terrain_before"','ROOT .. "_Terrain_before"').replace('"bamboo_lanes"','LANES')
r('root.Name, root.Parent = "Bamboo", city','root.Name, root.Parent = ROOT, city')
r('local ROOT = "Mountain" .. PART\n','local ROOT = "Mountain" .. PART\nlocal LANES = "mountain_lanes_" .. PART:lower()\n')
r('assert(#seam > 60,','assert(#seam > 25,')
r('p.Name ~= "RoadTar" and p.Transparency < 1 and','p.Name ~= "RoadTar" and p.Transparency < 1 and')
cut("-- Kirigaoka's grey edge lies",'task.wait()\n\n-- 2. The ground','')
r('local cutRails, cutEdges = 0, 0','local cutRails = 0')
# ---- ground: several fields, only near the lanes and terraces; everywhere else only the floor's material. Water stays as it is
cut('local F = G.field\n','local others = Overlap','''local function field(x, z) -- distance, height of the road, wall; far from all lanes only 99
	for _, F in G.fields do
		local u, v = (x - F.box[1]) / F.cell, (z - F.box[2]) / F.cell
		if u >= 0 and v >= 0 and u < #F.d[1] - 1 and v < #F.d - 1 then
			local i, j = math.floor(u), math.floor(v)
			local p, q = u - i, v - j
			local d, y, w = 0, 0, 0
			for a = 0, 1 do
				for b = 0, 1 do
					local k = (if a == 0 then 1 - p else p) * (if b == 0 then 1 - q else q)
					local row, col = j + b + 1, i + a
					d += k * CODE[F.d[row]:byte(col + 1)]
					y += k * (F.base + 0.06 * (CODE[F.y[row]:byte(2 * col + 1)] * 64 + CODE[F.y[row]:byte(2 * col + 2)]))
					w += k * CODE[F.w[row]:byte(col + 1)] / 5
				end
			end
			return d, y, w
		end
	end
	return 99, 0, 0
end
''')
r('local shaped, most = 0, { 0, 0 }','local shaped, floored, most = 0, 0, { 0, 0 }\nlocal function wetNear(x, z) -- a brook, pool or lake here or beside: hands off\n\tfor _, o in { { 0, 0 }, { 5, 0 }, { -5, 0 }, { 0, 5 }, { 0, -5 } } do\n\t\tlocal hit = workspace:Raycast(V3(x + o[1], TOP, z + o[2]), V3(0, -TOP - 60, 0), ray)\n\t\tif hit and hit.Material == M.Water then\n\t\t\treturn true\n\t\tend\n\tend\n\treturn false\nend')
r('local now = inBox(V3(x, 0, z)) and bed(x, z)','local now, lean\n\t\t\tif inBox(V3(x, 0, z)) then\n\t\t\t\tnow, lean = bed(x, z)\n\t\t\tend')
r('				if now and not keep then\n					local d, ry, w = field(x, z)\n					local y = now + 0.9 * math.noise(x / 21, z / 21, 4) * math.clamp((d - 8) / 16, 0, 1)','				if now and not keep and not wetNear(x, z) then\n					local d, ry, w = field(x, z)\n					local y = now + 0.9 * math.noise(x / 21, z / 21, 4) * math.clamp((d - 8) / 16, 0, 1) * (if d < 90 then 1 else 0)')
cut('					local s = pondEdge(x, z)\n','					most[1], most[2]','					local move = math.abs(y - now) > 0.05\n')
r('table.insert(set, { ix, iz, y, water, d, x, z })','table.insert(set, { ix, iz, y, move, d, x, z, lean.Y, now })')
r('math.min(a, math.floor((q[3] - 12) / 4) * 4), math.max(c, math.ceil((q[3] + 8) / 4) * 4)','math.min(a, math.floor((math.min(q[3], q[9]) - 12) / 4) * 4), math.max(c, math.ceil((math.max(q[3], q[9]) + 8) / 4) * 4)')
i=s.index('		for _, q in set do\n			local fill = q[3] - 2');j=s.index('		terrain:WriteVoxelChannels(region',i)
s=s[:i]+'''		for _, q in set do
			local fill = (if q[4] then q[3] else q[9]) - 2
			-- the floor: needles and bare earth, moss and grass in the light, a little mud; bare rock where it is too steep for soil
			local n = math.noise(q[6] / 41, q[7] / 41, 9) + 0.45 * math.noise(q[6] / 9, q[7] / 9, 2)
			local rock = q[8] < 0.70 + 0.05 * n
			local face = if rock then (if n > 0 then M.Rock else M.Slate) elseif n > 0.18 then M.LeafyGrass elseif n < -0.45 then M.Mud else M.Ground
			for iy = 1, (c - a) // 4 do
				local y0 = a + (iy - 1) * 4
				local m = mats[q[1]][iy][q[2]]
				if q[4] then -- a new height, or
					local o = math.clamp((fill - y0) / 4, 0, 1)
					occ[q[1]][iy][q[2]] = o
					liquid[q[1]][iy][q[2]] = 0
					if o == 0 then
						m = M.Air
					elseif m == M.Air or fill - y0 < 8 and GRASS[m] then
						m = face
					end
				elseif m ~= M.Air and GRASS[m] and y0 > fill - 10 then -- only another floor
					m = face
				end
				mats[q[1]][iy][q[2]] = m
			end
			shaped += if q[4] then 1 else 0
			floored += 1
		end
'''+s[j:]
r('		shaped += #set\n','')
cut('local wetHit = workspace','local function free(','')
# ---- sides: round timber instead of bamboo
s=s.replace('"CanePost"','"LogPost"').replace('"Cane"','"LogRail"').replace('0.36, 0.36), cf','0.5, 0.5), cf').replace('V3(3.7, 0.5, 0.5)','V3(3.7, 0.75, 0.75)')
cut('-- Bamboo Lane itself:','-- old leaves on the lanes','')
r('d.Face, d.Texture, d.Parent = Enum.NormalId.Top, id, p','d.Face, d.Texture, d.Color3, d.Parent = Enum.NormalId.Top, id, if id == LITTER then rgb(176, 128, 96) else rgb(255, 255, 255), p -- brown needles')
r('if s.name == "gates" then\n\t\tfor i = 3, n - 1, 3 do','if s.name == "gates" then\n\t\tfor i = 3, n - 1, 5 do')
# ---- places
cut('local HOUSE, shrine, tea, well','local lamps = 0','''local HOUSE = CFrame.Angles(0, math.pi, 0) -- the kits' models look to -Z
local function level(x, z, y)
	return tar(x, z) or y
end
local function log(a, b, thick, colour, parent, limit)
	return far(part("Log", V3((b - a).Magnitude, thick, thick), CFrame.lookAt((a + b) / 2, b) * CFrame.Angles(0, math.pi / 2, 0), colour, M.Wood, { Shape = Enum.PartType.Cylinder, CastShadow = true }, parent), limit)
end
local PLACES = {
	W = function()
		do -- shrine in the cedars: hall at the back, paved court, looks south down the long stair of gates
			local x, z, _, _, y = table.unpack(D.terraces[1])
			far(part("Paving", V3(84, 1.4, 58), CFrame.new(x, y - 0.35, z), rgb(118, 120, 108), M.Cobblestone, nil, things), 900)
			place("KiriKit", "Kiri_TempleHall", CFrame.new(x, y + 0.35, z - 7) * HOUSE, 1100)
			for _, s in { -1, 1 } do
				place("KitaKit", "Kita_LanternPost", CFrame.new(x + s * 11, y + 0.35, z + 26) * HOUSE, 600)
				place("KitaKit", "Kita_LanternPost", CFrame.new(x + s * 34, y + 0.35, z + 14) * HOUSE, 600)
			end
			glow(V3(x, y + 9, z + 22), 42, 0.7)
			place("CityKit", "Street_Bench_Wood", CFrame.new(x - 36, y + 0.35, z + 4) * CFrame.Angles(0, -math.pi / 2, 0), 350)
		end
		do -- platform of planks in front of Ryusei Falls
			local x, z, w, d, y = table.unpack(D.terraces[2])
			for k = 0, 12 do
				far(part("Plank", V3(w * 2 - 2, 0.6, 1.9), CFrame.new(x, y + 0.35, z - d + 1 + k * 2), rgb(112 + k * 7 % 18, 88 + k * 5 % 14, 62), M.WoodPlanks, nil, things), 700)
			end
			for _, s in { { -w + 1, -d + 0.6, w - 1, -d + 0.6 }, { -w + 1, -d + 0.6, -w + 1, d - 1 }, { w - 1, -d + 0.6, w - 1, d - 1 } } do
				local a, b = V3(x + s[1], y + 0.6, z + s[2]), V3(x + s[3], y + 0.6, z + s[4])
				log(a + up * 3.4, b + up * 3.4, 0.5, CANE, things, 420)
				log(a + up * 1.8, b + up * 1.8, 0.4, CANE, things, 420)
				local n = math.ceil((b - a).Magnitude / 9)
				for k = 0, n do
					local q = a:Lerp(b, k / n)
					log(q - up * 2, q + up * 3.8, 0.7, CANE, things, 420)
				end
			end
			place("CityKit", "Street_Bench_Wood", CFrame.new(x - 10, y + 0.65, z + 4), 350)
			place("CityKit", "Street_Bench_Wood", CFrame.new(x + 10, y + 0.65, z + 4), 350)
			place("KitaKit", "Kita_LanternPost", CFrame.new(x + w - 4, y + 0.65, z + d - 3), 500)
			glow(V3(x, y + 8, z), 30, 0.5)
		end
		do -- camp: fire, logs to sit on, two tents, a stall, a string of lanterns
			local x, z, w, d = B.camp[1], B.camp[2], B.camp[3], B.camp[4]
			local y = level(x, z, B.camp[5])
			local f = V3(x - 22, y, z)
			for k = 0, 8 do
				local a = k * math.pi * 2 / 9
				far(part("FireStone", V3(1.3, 1.1, 1), CFrame.new(f + V3(math.cos(a) * 2.6, 0.4, math.sin(a) * 2.6)) * CFrame.Angles(0, -a, 0.2), rgb(96 + k * 9 % 24, 94, 90), M.Slate, nil, things), 350)
			end
			for k = 0, 3 do
				local a = k * math.pi / 2 + 0.4
				local out = V3(math.cos(a), 0, math.sin(a))
				log(f + out * 1.7 + up * 0.3, f - out * 0.2 + up * 2, 0.5, rgb(52, 38, 28), things, 350)
				if k > 0 then
					local side_ = V3(-out.Z, 0, out.X)
					log(f + out * 8.5 - side_ * 4 + up * 0.8, f + out * 8.5 + side_ * 4 + up * 0.8, 1.6, rgb(92, 70, 50), things, 500)
				end
			end
			local flame = part("CampFire", V3(1.6, 1.2, 1.6), CFrame.new(f + up * 0.9), rgb(255, 128, 40), M.Neon, { Transparency = 0.35, CanCollide = false, CanQuery = false }, things)
			local fire = Instance.new("ParticleEmitter")
			fire.Texture, fire.Rate, fire.Lifetime, fire.Speed = "rbxasset://textures/particles/fire_main.dds", 16, NumberRange.new(0.6, 1.1), NumberRange.new(3, 5)
			fire.Size, fire.LightEmission, fire.LightInfluence = NumberSequence.new(2.2, 0.3), 0.8, 0
			fire.Color = ColorSequence.new(rgb(255, 176, 84), rgb(255, 92, 32))
			fire.Transparency, fire.SpreadAngle, fire.EmissionDirection, fire.Parent = NumberSequence.new(0.35, 1), Vector2.new(12, 12), Enum.NormalId.Top, flame
			local light = Instance.new("PointLight")
			light.Range, light.Brightness, light.Color, light.Shadows, light.Parent = 34, 1.1, rgb(255, 150, 70), false, flame
			for k, c in { rgb(152, 104, 54), rgb(70, 92, 74) } do -- tents: two slanted cloths over a ridge
				local t = CFrame.new(x + 12 + k * 13, y, z - d + 9)
				for _, s in { -1, 1 } do
					far(part("Tent", V3(0.25, 8.6, 11), t * CFrame.new(s * 2.7, 3.35, 0) * CFrame.Angles(0, 0, s * 0.68), c, M.Fabric, { CastShadow = true }, things), 700)
				end
				log((t * CFrame.new(0, 6.6, -6)).Position, (t * CFrame.new(0, 6.6, 6)).Position, 0.35, BLACK, things, 300)
				far(part("TentFloor", V3(9.6, 0.15, 10.6), t * CFrame.new(0, 0.1, 0), c:Lerp(BLACK, 0.5), M.Fabric, GHOST, things), 300)
			end
			place("CityKit", "Cart_Oden", CFrame.new(x + w - 8, y, z + d - 9) * CFrame.Angles(0, math.pi / 2, 0), 600)
			strings(V3(x - 34, y, z - d + 2), V3(x + 2, y, z - d + 2), 10)
		end
		do -- lookout on the Skyline: benches, coin telescope, vending machine; bays along the road's side
			local x, north, south, w = B.look[1], B.look[2], B.look[3], B.look[4]
			local y = level(x, south - 12, B.look[5])
			for k = -1, 1 do
				place("CityKit", "Street_Bench_Wood", CFrame.new(x + k * 22, y, south - 5) * HOUSE, 400)
			end
			log(V3(x + 11, y, south - 3.5), V3(x + 11, y + 4.2, south - 3.5), 0.6, rgb(70, 76, 78), things, 350)
			far(part("Telescope", V3(2.6, 1.1, 1.1), CFrame.new(x + 11, y + 4.8, south - 3.5) * CFrame.Angles(0, math.pi / 2, 0) * CFrame.Angles(0, 0, 0.12), rgb(92, 104, 104), M.Metal, { Shape = Enum.PartType.Cylinder }, things), 350)
			place("KiriKit", "Kiri_VendingMachine", CFrame.new(x - w + 6, y, south - 9) * CFrame.Angles(0, -math.pi / 2, 0), 450)
			for k = 0, 5 do
				far(part("BayLine", V3(0.5, 0.1, 14), CFrame.new(x - 25 + k * 10, y + 0.03, south - 20), rgb(214, 208, 196), M.SmoothPlastic, GHOST, things), 450)
			end
			place("KitaKit", "Kita_LanternPost", CFrame.new(x + w - 5, y, south - 6), 600)
			glow(V3(x, y + 9, south - 8), 34, 0.5)
		end
	end,
}
PLACES[PART]()
''')
r('if y and src and free(r[1], y, r[2], 3) then','if y and src and free(r[1], y, r[2], 4) then')
r('far(p, 420)\n','far(p, 520)\n')
r('		m.Parent = things\n		rocks += 1\n	end\nend\n','''		m.Parent = things
		rocks += 1
	end
end
local trunks, bushes = 0, 0
for i, l in B.log do -- fallen trunks { x, z, turn, length, thickness }, mossy on top, along the ground
	local out = V3(math.cos(math.rad(l[3])), 0, math.sin(math.rad(l[3]))) * l[4] / 2
	local a, b = land(l[1] - out.X, l[2] - out.Z), land(l[1] + out.X, l[2] + out.Z)
	local m = land(l[1], l[2])
	if a and b and m and math.abs((a + b) / 2 - m) < 2 and free(l[1], m, l[2], 5) then
		local p, q = V3(l[1] - out.X, a + l[5] * 0.3, l[2] - out.Z), V3(l[1] + out.X, b + l[5] * 0.3, l[2] + out.Z)
		log(p, q, l[5], rgb(84 + i * 7 % 20, 66 + i * 5 % 14, 50), things, 420)
		far(part("Moss", V3((q - p).Magnitude * 0.7, l[5] * 0.5, l[5] * 0.94), CFrame.lookAt((p + q) / 2 + up * l[5] * 0.28, q + up * l[5] * 0.28) * CFrame.Angles(0, math.pi / 2, 0), rgb(82, 104, 54), M.Grass, GHOST, things), 260)
		trunks += 1
	end
end
for i, b in B.bush do -- undergrowth { x, z, turn, size, 1 = bush, 2 = tall grass }
	local y, n = land(b[1], b[2])
	local src = forestKit:FindFirstChild(if b[5] == 1 then "Bush_Round" else "Meadow_Tuft_V2")
	if y and src and n.Y > 0.7 and free(b[1], y, b[2], 3) then
		local m = src:Clone()
		m:ScaleTo(src:GetScale() * b[4] * (if b[5] == 1 then 1 else 1.5))
		m:PivotTo(CFrame.new(b[1], y - 0.2, b[2]) * CFrame.Angles(0, math.rad(b[3]), 0))
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				if b[5] == 2 then
					p.Color = if p.Name == "Flowers" then rgb(226, 220, 190) else rgb(64 + i * 7 % 22, 92 + i * 5 % 18, 44)
				end
				far(p, 190)
			end
		end
		m.Parent = things
		bushes += 1
	end
	if i % 100 == 0 then
		task.wait()
	end
end
''')
# ---- the forest
cut('-- 6. The bamboo {','-- falling leaves and thin mist','''-- 6. The forest { x, z, kind, size, turn, first row }. Every tree stands there as light model "Far" (first rows also as "Near", in full detail) for the client's
-- TreeSwap, and as a card for the distance. The cards lie in one persistent model, so that the slopes are never bare, however little is streamed in
local NAMES = { { "Cedar_Tree_V1", "Far_Cedar_V1" }, { "Cedar_Tree_V2", "Far_Cedar_V2" }, { "Mountain_Pine_V1", "Far_Pine_V1" }, { "Mountain_Pine_V2", "Far_Pine_V2" }, { "Zelkova_Tree_V1", "Far_Zelkova_V1" }, { "Maple_Tree_V1", "Far_Maple_V1" } }
local CARD_AT, CARDS_TO = 240, 3200 -- light model up to here, then the card; cards up to here
local count, firsts, steep, blocked, folders = 0, 0, 0, {}, {}
local cards = Instance.new("Model")
cards.Name, cards.ModelStreamingMode, cards.Parent = "FarTrees", Enum.ModelStreamingMode.Persistent, root
local function folder(x, z)
	local n = ("%d_%d"):format(x // 256, z // 256)
	if not folders[n] then
		folders[n] = Instance.new("Folder")
		folders[n].Name, folders[n].Parent = n, root
	end
	return folders[n]
end
local function stand(name, cf, size, parent, shadow, solid)
	local src = kit:FindFirstChild(name)
	if not src then
		missing[name] = (missing[name] or 0) + 1
		return nil
	end
	local m = src:Clone()
	m:ScaleTo(src:GetScale() * size)
	m:PivotTo(cf)
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			p.CastShadow = shadow and p.Name ~= "Branches"
			p.CanCollide = solid and p.Name == "Trunk"
			p.CanQuery = p.CanCollide
		end
	end
	m.Parent = parent
	return m
end
for i, t in if PLANTS then B.trees else {} do
	local x, z = t[1], t[2]
	local y, n = land(x, z)
	if not y or n.Y < 0.55 then
		steep += 1
	elseif not free(x, y, z, 5) then
		table.insert(blocked, ("(%d, %d)"):format(x, z))
	else
		local cf = CFrame.new(x, y - 0.4 - (1 - n.Y) * 5, z) * CFrame.Angles(math.rad((i * 7 % 5 - 2) * 0.6), math.rad(t[5]), math.rad((i * 11 % 5 - 2) * 0.6))
		local m = Instance.new("Model")
		m.Name = "Tree"
		local light = stand(NAMES[t[3]][1] .. "_LOD", cf, t[4], m, t[6] == 0, t[6] == 0)
		if light then
			light.Name = "Far"
		end
		if t[6] == 1 then
			local near = stand(NAMES[t[3]][1], cf, t[4], m, true, true)
			if near then
				near.Name = "Near"
				if n.Y > 0.8 then
					leaves(V3(x, y, z), n, 15 * t[4], near, "ContactShadow", SHADOW, 0.3)
					if i % 2 == 0 then
						leaves(V3(x, y, z), n, 17, near, "Litter", LITTER, 0.42)
					end
				end
				firsts += 1
			end
		end
		local card = kit:FindFirstChild(NAMES[t[3]][2])
		if card then
			local c = card:Clone()
			c:ScaleTo(card:GetScale() * t[4])
			c:PivotTo(cf)
			local p = c:FindFirstChildWhichIsA("BasePart")
			p.Name = "FarTree"
			p:SetAttribute("Foot", V3(x, y, z))
			p:SetAttribute("NearAt", CARD_AT)
			p:SetAttribute("FarAt", CARDS_TO)
			CS:AddTag(p, "FarHide")
			p.Parent = cards
			c:Destroy()
		else
			missing[NAMES[t[3]][2]] = (missing[NAMES[t[3]][2]] or 0) + 1
		end
		m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
		m:SetAttribute("Foot", V3(x, y, z))
		m:SetAttribute("SwapAt", if t[6] == 1 then 95 else 0) -- 0: never "Near", there is none
		m:SetAttribute("FarAt", CARD_AT)
		m:SetAttribute("Mountain", true)
		CS:AddTag(m, "TreeSwap")
		m.Parent = folder(x, z)
		count += 1
	end
	if i % 50 == 0 then
		task.wait()
	end
end
''')
r('rgb(196, 204, 112)','rgb(150, 128, 78)'); r('petal, false, 3, NumberRange','petal, false, 2, NumberRange'); r('if i % 3 == 0 then\n			local q = part("MistSource"','if i % 2 == 0 then\n			local q = part("MistSource"'); r('NumberSequence.new(9, 16)','NumberSequence.new(11, 20)')
i=s.index('local msg = (');s=s[:i]+'''local msg = ("BuildMountain %s: %d triangles, %d pieces of road; mouths: %d corners on old roads (without a road: %d %s), at most %.2f off the plan; %d old rails opened; ground: %d columns moved, %.1f up, %.1f down, %d with a new floor; %d pieces of fence, %d of stone wall, %d drifts of needles; %d steps; %d of %d lanterns, %d rocks, %d trunks, %d bushes; trees: %d of %d (%d in the first rows), %d too steep or wet, %d where something stands: %s; in the way on the lanes: %s; missing: %s"):format(
	PART, #D.tri, #TAR, #seam, #noRoad, table.concat(noRoad, " ", 1, math.min(#noRoad, 12)), worst, cutRails, shaped, most[1], most[2], floored, fences, walls, drifts, steps, lamps, #B.lamp, rocks, trunks, bushes, count, #B.trees, firsts, steep, #blocked, table.concat(blocked, " ", 1, math.min(#blocked, 15)), if #list > 0 then table.concat(list, ", ", 1, math.min(#list, 15)) else "nothing", if #miss > 0 then table.concat(miss, ", ") else "none")
print(msg)
return msg
'''
open('BuildMountain.luau','w').write(s)
# client scripts
def ed(f,l):
    t=open(f).read()
    for a,b in l: assert t.count(a)==1,(f,a[:60],t.count(a));t=t.replace(a,b)
    open(f,'w').write(t)
ed('FarHide.client.luau',[('	for i, p in CS:GetTagged("FarHide") do\n		local limit = p:GetAttribute("FarAt")','	for i, p in CS:GetTagged("FarHide") do\n		local limit, from = p:GetAttribute("FarAt"), p:GetAttribute("NearAt")'),
('local d = (p.Position - workspace.CurrentCamera.CFrame.Position).Magnitude\n			local hidden = p.LocalTransparencyModifier == 1\n			if hidden and d < limit - EDGE then','local d = ((p:GetAttribute("Foot") or p.Position) - workspace.CurrentCamera.CFrame.Position).Magnitude\n			local hidden = p.LocalTransparencyModifier == 1\n			if from and d < (if hidden then from else from - EDGE) then -- a card of a far tree: the real tree stands there now (same limits as TreeSwap)\n				p.LocalTransparencyModifier = 1\n			elseif hidden and d < limit - EDGE then'),
("-- beyond their attribute FarAt (studs from the camera).","-- beyond their attribute FarAt (studs from the camera), nor nearer than NearAt, if they have one (cards of far trees).")])
ed('TreeSwap.client.luau',[('local EDGE, SLICE = 50, 120','local EDGE, SLICE = 50, 260'),('-- neither beyond FarAt.','-- neither beyond FarAt (mountain trees: from there on their card, see FarHide).')])
ed('LakeLife.client.luau',[('{ "Branches", "Blossom", "Leaves" }','{ "Branches", "Blossom", "Leaves", "Needles" }')])
ed('ForestLight.client.luau',[('if q[2]:GetAttribute("Bamboo") then','if q[2]:GetAttribute("Bamboo") or q[2]:GetAttribute("Mountain") then')])
