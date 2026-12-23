--!nocheck
-- M4a: Kirigaoka's buildings. Run in EDIT mode in CarGame_MapV2, after BuildKirigaoka. Reads ServerStorage.MapV2Data.KiriBuildings1..n
-- (Data/kirigaoka_buildings.json) and copies the finished models from ServerStorage.KiriKit. A rerun replaces everything it made.
-- A model that isn't in KiriKit yet gets a plain placeholder of the right size (attribute Placeholder = true), so a rerun swaps it in.
-- KiriKit.<Name>: a Model whose WorldPivot is at the foot (middle of the walls at ground level, Y up) with its front towards -Z.
local STREETS = { "kg_014" } -- the test street
local AREAS = { "A", "B", "C" } -- areas to build: "A" middle (493 buildings with the test street), "B" west (542), "C" east (298); {} = only the street and the middles
local SKIP = { Kiri_PlayerHome = true } -- the owner hasn't designed them yet; their lots stay empty
local MIDDLES = { "M026", "M008", "M003", "M024", "M001", "M011" } -- ids of the middles to build, each with its parking lot or temples
assert(game.PlaceId == 101347881120570, "BuildKiriBuildings: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, H = game:GetService("CollectionService"), game:GetService("HttpService")
local TAG = "MapV2KiriBuildings"
local store = game:GetService("ServerStorage")
local data = store:WaitForChild("MapV2Data")
local chunks = {}
while data:FindFirstChild("KiriBuildings" .. #chunks + 1) do
	table.insert(chunks, data["KiriBuildings" .. #chunks + 1].Value)
end
local D = H:JSONDecode(table.concat(chunks))
local kit = store:FindFirstChild("KiriKit")
for _, p in CS:GetTagged(TAG) do
	p:Destroy()
end
local root = Instance.new("Folder")
root.Name = "KiriBuildings"
CS:AddTag(root, TAG)
root.Parent = workspace.City

local P = D.plane
local GROUND = 0.3 -- the ground tiles lie this far under the streets
local UP = Vector3.new(-P.gx, 1, -P.gz).Unit
local function at(x: number, z: number, drop: number): Vector3
	return Vector3.new(x, P.gx * (x - P.x0) + P.gz * (z - P.z0) + P.y - drop, z)
end
local function wanted(list: { string }, id: string): boolean
	return table.find(list, id) ~= nil
end
local function inArea(x: number): boolean
	for _, name in AREAS do
		local a = D.areas[name]
		if x >= a[1] and x < a[2] then
			return true
		end
	end
	return false
end
local middleX = {}
for _, m in D.middles do
	middleX[m.id] = m.x
end
local function middle(id: string): boolean
	return wanted(MIDDLES, id) or inArea(middleX[id])
end
local made = { real = 0, placeholder = 0, parts = 0, walls = 0, lamps = 0, lanterns = 0, vending = 0, trees = 0, middles = 0 }
local function part(name: string, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material, parent: Instance, solid: boolean?, class: string?)
	local p = Instance.new(class or "Part")
	p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = name, true, size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.CanCollide, p.CanTouch = solid ~= false, false
	p.Parent = parent
	made.parts += 1
	return p
end
-- Copies a kit model, or returns nil when it isn't there yet.
local function place(name: string, cf: CFrame, parent: Instance): Model?
	local src = kit and kit:FindFirstChild(name)
	if not src then
		return nil
	end
	local m = src:Clone()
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
local WALL = { Kiri_Shop = "#d9cdb4", Kiri_RowHouse = "#6d4c32", Kiri_CornerStore = "#e6dcc6", Kiri_OldHouse = "#8a6a48", Kiri_ModernHouse = "#c9ccc8",
	Kiri_Apartment = "#b8a28c", Kiri_Storehouse = "#ece7da", Kiri_PlayerHome = "#e4ddcc" }
local ROOF, FLAT = Color3.fromHex("#4c5158"), { Kiri_CornerStore = true, Kiri_ModernHouse = true, Kiri_Apartment = true }
local function placeholder(name: string, cf: CFrame, w: number, d: number, h: number, parent: Instance)
	local m = Instance.new("Model")
	m.Name = name
	m:SetAttribute("Placeholder", true)
	local color, wallH = Color3.fromHex(WALL[name] or "#cccccc"), if FLAT[name] then h else h - 5
	part("Body", Vector3.new(w, wallH, d), cf * CFrame.new(0, wallH / 2, 0), color, Enum.Material.SmoothPlastic, m)
	if not FLAT[name] then -- a gable from two wedges, ridge along the street
		for s = 0, 1 do
			part("Roof", Vector3.new(w, 5, d / 2), cf * CFrame.Angles(0, math.pi * s, 0) * CFrame.new(0, wallH + 2.5, -d / 4), ROOF, Enum.Material.Slate, m, true, "WedgePart")
		end
	end
	part("Front", Vector3.new(w - 6, 6, 0.4), cf * CFrame.new(0, 4.5, -d / 2 - 0.1), Color3.fromHex("#ffd38a"), Enum.Material.SmoothPlastic, m, false) -- shows which side is the front
	m.Parent = parent
	return m
end

-- Buildings: id, model, x, z, front x, front z, floor y, drop, street, colour version
local TINTS = { Color3.fromRGB(33, 41, 69), Color3.fromRGB(122, 40, 34), Color3.fromRGB(38, 78, 58) } -- awning cloth
local missing = {}
for _, b in D.buildings do
	if not SKIP[b[2]] and (wanted(STREETS, b[9]) or inArea(b[3])) then
		local size = D.kit[b[2]]
		local w, d, h = size[1], size[2], size[3]
		local foot = Vector3.new(b[3], b[7] - GROUND + 0.05, b[4])
		local cf = CFrame.lookAt(foot, foot + Vector3.new(b[5], 0, b[6]))
		local m = place(b[2], cf, root)
		if m then
			made.real += 1
			for _, p in m:GetDescendants() do
				if p:IsA("SurfaceAppearance") then
					-- colour versions: KiriKit.<Name>.Body holds SurfaceAppearances "SheetA" (default), "SheetB", "SheetC"; one of them stays
					local v = p.Name:match("^Sheet(%u)$")
					if v and v ~= ({ "A", "B", "C" })[b[10] + 1] then
						p:Destroy()
					elseif p.Parent.Name == "Awning" then
						p.Color = TINTS[b[10] + 1]
					end
				end
			end
		else
			missing[b[2]] = (missing[b[2]] or 0) + 1
			m = placeholder(b[2], cf, w, d, h, root)
			made.placeholder += 1
		end
		m:SetAttribute("BuildingId", b[1])
		CS:AddTag(m, "KiriBuilding")
		local deep = b[8] + 2 -- the block under the house, down past the lowest corner of the ground
		part("Foundation", Vector3.new(w - 0.1, deep, d - 0.1), cf * CFrame.new(0, -deep / 2, 0), Color3.fromHex("#8b8780"), Enum.Material.Concrete, m)
	end
end

-- Garden walls: x, z, x, z, street
for _, w in D.walls do
	if wanted(STREETS, w[5]) or inArea((w[1] + w[3]) / 2) then
		local a, b = at(w[1], w[2], GROUND), at(w[3], w[4], GROUND)
		local flat = Vector3.new(b.X - a.X, 0, b.Z - a.Z)
		local low, high = math.min(a.Y, b.Y) - 1, math.max(a.Y, b.Y) + 5
		local mid = Vector3.new((a.X + b.X) / 2, (low + high) / 2, (a.Z + b.Z) / 2)
		local cf = CFrame.lookAt(mid, mid + flat)
		part("GardenWall", Vector3.new(1, high - low, flat.Magnitude), cf, Color3.fromHex("#ddd3bf"), Enum.Material.Plaster, root)
		part("GardenWallTop", Vector3.new(2, 0.7, flat.Magnitude), cf * CFrame.new(0, (high - low) / 2 + 0.35, 0), ROOF, Enum.Material.Slate, root)
		made.walls += 1
	end
end

-- Back fences (v5.8): dark boards on a low stone foot, one line behind each row of houses, open at shortcuts and parking entrances.
-- Each fence: x, z, x, z, ... It follows the slope, so there are no steps in it.
local BOARD, CAP, FOOT = Color3.fromRGB(84, 62, 47), Color3.fromRGB(52, 42, 36), Color3.fromRGB(128, 126, 120)
local fences = 0
for _, f in D.fences or {} do
	local built = {}
	for i = 1, #f - 3, 2 do
		if inArea((f[i] + f[i + 2]) / 2) then
			local a, b = at(f[i], f[i + 1], GROUND), at(f[i + 2], f[i + 3], GROUND)
			local len = (b - a).Magnitude
			if len > 0.3 then
				local cf = CFrame.lookAt((a + b) / 2, b)
				part("FenceFoot", Vector3.new(0.9, 2.2, len), cf * CFrame.new(0, 0.1, 0), FOOT, Enum.Material.Concrete, root)
				part("Fence", Vector3.new(0.4, 6.4, len), cf * CFrame.new(0, 4.4, 0), BOARD, Enum.Material.WoodPlanks, root)
				part("FenceCap", Vector3.new(1.3, 0.45, len + 0.4), cf * CFrame.new(0, 7.8, 0), CAP, Enum.Material.Wood, root, false)
				built[i], built[i + 2] = a, b
				fences += 1
			end
		end
	end
	for _, p in built do -- a post at every corner and end
		part("FencePost", Vector3.new(0.9, 9.4, 0.9), CFrame.new(p + Vector3.new(0, 3.7, 0)), CAP, Enum.Material.Wood, root, false)
	end
end

-- Lamps, lantern strings and vending machines
for street, list in D.lamps do
	for _, l in list do
		if wanted(STREETS, street) or inArea(l[1]) then
			local p = at(l[1], l[2], GROUND)
			if place("Kiri_Lamp_DoubleArm", CFrame.lookAt(p, p + Vector3.new(l[3], 0, l[4])), root) then
				made.lamps += 1
			end
		end
	end
end
local HANG = 20 -- height of the cord over the street; the lowest lantern stays 15 above it
for street, list in D.lanterns do
	for _, s in list do
		if wanted(STREETS, street) or inArea(s[1]) then
			local dir = Vector3.new(s[3], 0, s[4])
			local c, right, half = at(s[1], s[2], 0) + Vector3.new(0, HANG, 0), dir:Cross(Vector3.yAxis), s[5] / 2 + 3
			for _, side in { -1, 1 } do -- its own two poles, so it needs no house to hold it
				local foot = at(s[1] + right.X * side * half, s[2] + right.Z * side * half, GROUND)
				local top = c.Y + 0.5
				part("StringPole", Vector3.new(0.6, top - foot.Y, 0.6), CFrame.new(foot.X, (top + foot.Y) / 2, foot.Z), Color3.fromHex("#4b3626"), Enum.Material.Wood, root)
			end
			part("Cord", Vector3.new(0.12, 0.12, half * 2), CFrame.lookAt(c, c + right), Color3.fromHex("#23262b"), Enum.Material.SmoothPlastic, root, false)
			for i = -2, 2 do
				local m = place("Kiri_Lantern_Chochin", CFrame.lookAt(c + right * (i * 5.5) - Vector3.new(0, 3.45, 0), c + right * (i * 5.5) - Vector3.new(0, 3.45, 0) - dir), root)
				if m then
					made.lanterns += 1
					for _, p in m:GetDescendants() do
						if p:IsA("BasePart") then
							p.CanCollide = false
							if p.Name == "Light" and i % 2 ~= 0 then
								p.Color = Color3.fromRGB(217, 26, 15)
								p:SetAttribute("NeonColor", p.Color)
							end
						elseif p:IsA("PointLight") and i ~= 0 then
							p:Destroy() -- one real light per string is enough, and phones need it that way
						end
					end
				end
			end
		end
	end
end
for street, list in D.vending do
	for _, v in list do
		if wanted(STREETS, street) or inArea(v[1]) then
			local p = at(v[1], v[2], GROUND)
			if place("Kiri_VendingMachine", CFrame.lookAt(p, p + Vector3.new(v[3], 0, v[4])), root) then
				made.vending += 1
			end
		end
	end
end

-- Middles: lawn or paving, the shortcut, pond and trees, all in the district's plane
local function triangle(a: Vector3, b: Vector3, c: Vector3, thick: number, name: string, color: Color3, mat: Enum.Material)
	if (b - c).Magnitude > (a - b).Magnitude and (b - c).Magnitude >= (a - c).Magnitude then
		a, b, c = b, c, a
	elseif (a - c).Magnitude > (a - b).Magnitude then
		a, b, c = a, c, b
	end
	local foot = a + (b - a) * ((c - a):Dot(b - a) / (b - a):Dot(b - a))
	for _, corner in { a, b } do
		if (corner - foot).Magnitude > 0.05 and (foot - c).Magnitude > 0.05 then
			local y, z = (corner - foot).Unit, (foot - c).Unit
			local x = y:Cross(z)
			local up = if x.Y > 0 then x else -x
			part(name, Vector3.new(thick, (corner - foot).Magnitude, (foot - c).Magnitude), CFrame.fromMatrix((corner + c) / 2 - up * (thick / 2), x, y, z), color, mat, root, true, "WedgePart")
		end
	end
end
local FLOOR = {
	park = { Color3.fromRGB(98, 128, 66), Enum.Material.Grass },
	garden = { Color3.fromRGB(108, 134, 78), Enum.Material.Grass },
	yard = { Color3.fromRGB(104, 107, 112), Enum.Material.Asphalt },
	temple = { Color3.fromRGB(170, 158, 134), Enum.Material.Sand },
}
local function disc(name: string, x: number, z: number, r: number, drop: number, color: Color3, mat: Enum.Material): Part
	local p = part(name, Vector3.new(1, 2 * r, 2 * r), CFrame.fromMatrix(at(x, z, drop) - UP * 0.5, UP, UP:Cross(Vector3.xAxis).Unit), color, mat, root)
	p.Shape = Enum.PartType.Cylinder
	return p
end
local LANE_W, LANE_COLOR = 22, Color3.fromRGB(128, 130, 132)
local court = {} -- middles with a designed temple court get gravel
for _, c in D.courts or {} do
	court[c.middle] = true
end
for _, m in D.middles do
	if middle(m.id) then
		made.middles += 1
		local f = if court[m.id] then { Color3.fromRGB(196, 188, 170), Enum.Material.Pebble } else FLOOR[m.kind]
		for _, t in m.tris do
			triangle(at(t[1], t[2], 0.17), at(t[3], t[4], 0.17), at(t[5], t[6], 0.17), 1, "Middle_" .. m.kind, f[1], f[2])
		end
		for k = 2, #(m.lane or {}) do
			local a, b = at(m.lane[k - 1][1], m.lane[k - 1][2], 0.09), at(m.lane[k][1], m.lane[k][2], 0.09)
			local back = (a - b).Unit
			part("Shortcut", Vector3.new(LANE_W, 1, (b - a).Magnitude), CFrame.fromMatrix((a + b) / 2 - UP * 0.5, UP:Cross(back), UP, back), LANE_COLOR, Enum.Material.Concrete, root)
			if k < #m.lane then
				disc("Shortcut", m.lane[k][1], m.lane[k][2], LANE_W / 2, 0.095, LANE_COLOR, Enum.Material.Concrete)
			end
		end
		if m.pond then
			disc("PondEdge", m.pond[1], m.pond[2], m.pond[3] + 2, 0.13, Color3.fromRGB(150, 146, 136), Enum.Material.Cobblestone)
			disc("Pond", m.pond[1], m.pond[2], m.pond[3], 0.11, Color3.fromRGB(88, 140, 176), Enum.Material.SmoothPlastic)
		end
		for i, t in m.trees do -- simple trees for now; the finished Sakura_Tree is too heavy to use this often
			local p, s = at(t[1], t[2], 0.17), t[3]
			local trunk = part("Trunk", Vector3.new(11 * s, 1.4 * s, 1.4 * s), CFrame.new(p + Vector3.new(0, 4.5 * s, 0)) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromRGB(92, 68, 52), Enum.Material.Wood, root)
			trunk.Shape = Enum.PartType.Cylinder
			local crown = part("Crown", Vector3.one * 13 * s, CFrame.new(p + Vector3.new(0, 13 * s, 0)), if i % 5 < 3 then Color3.fromRGB(240, 176, 200) else Color3.fromRGB(86, 128, 70), Enum.Material.Grass, root, false)
			crown.Shape = Enum.PartType.Ball
			made.trees += 1
		end
	end
end
-- Parking lots (owner, 22 Dec): flat paving in the hill's plane, so cars roll on from the shortcut without a step. Marked bays until the
-- owner's own model is in KiriKit as Kiri_ParkingLot; then each lot gets a copy instead of the bays, tilted with the hill.
local lots, bays = 0, 0
for _, q in D.parking or {} do
	if middle(q.middle) then
		lots += 1
		local c = at(q.x, q.z, 0.07)
		local a = at(q.x + q.uz * 10, q.z - q.ux * 10, 0.07) -- a point further along the lot's length
		local back = (c - a).Unit
		local right = UP:Cross(back)
		local pad = part("ParkingLot", Vector3.new(q.w, 1, q.l), CFrame.fromMatrix(c - UP * 0.5, right, UP, back), Color3.fromRGB(70, 73, 79), Enum.Material.Asphalt, root)
		pad:SetAttribute("LotId", q.id)
		CS:AddTag(pad, "KiriParking")
		for _, l in q.links do
			local x, y = at(l[1], l[2], 0.08), at(l[3], l[4], 0.08)
			local b = (x - y).Unit
			part("ParkingEntrance", Vector3.new(24, 1, (x - y).Magnitude), CFrame.fromMatrix((x + y) / 2 - UP * 0.5, UP:Cross(b), UP, b), Color3.fromRGB(70, 73, 79), Enum.Material.Asphalt, root)
		end
		if not place("Kiri_ParkingLot", CFrame.fromMatrix(c, right, UP, back), root) then
			bays += q.bays
			for _, l in q.lines do
				local x, y = at(l[1], l[2], 0.04), at(l[3], l[4], 0.04)
				local b = (x - y).Unit
				part("BayLine", Vector3.new(0.5, 0.2, (x - y).Magnitude), CFrame.fromMatrix((x + y) / 2 - UP * 0.1, UP:Cross(b), UP, b), Color3.fromRGB(235, 235, 230), Enum.Material.SmoothPlastic, root, false)
			end
		end
	end
end
-- Temple terraces (v5.3): a level stone base for each temple and the pagoda, front to the south (+Z). It is as high as the highest corner of
-- its ground, so nothing is cut into the hill: walls and steps at the front, a short ramp down to the ground at the back.
local STONE, PAVING, STEP = Color3.fromRGB(132, 130, 124), Color3.fromRGB(170, 166, 156), 1.6
local terraces = 0
for _, t in D.terraces or {} do
	if middle(t.middle) then
		terraces += 1
		local w, d = t.w, t.d
		local back, front = t.zc - d / 2, t.zc + d / 2
		local y = t.y
		local low = at(t.x - w / 2, front, 0.17).Y - 2
		part("TerraceWall", Vector3.new(w - 1, y - 1 - low, d - 1), CFrame.new(t.x, (y - 1 + low) / 2, t.zc), STONE, Enum.Material.Cobblestone, root)
		part("TerraceTop", Vector3.new(w, 1, d), CFrame.new(t.x, y - 0.5, t.zc), PAVING, Enum.Material.Slate, root)
		for i = 1, t.steps do
			local z = front + STEP * (i - 0.5)
			local top, foot = y - i, at(t.x - t.stairs / 2, z, 0.17).Y - 1.5
			part("TerraceStep", Vector3.new(t.stairs, top - foot, STEP), CFrame.new(t.x, (top + foot) / 2, z), PAVING, Enum.Material.Slate, root)
		end
		if t.west then -- steps on the west side: middle z, width, count
			for i = 1, t.west[3] do
				local x = t.x - w / 2 - STEP * (i - 0.5)
				local top, foot = y - i, at(x, t.west[1] + t.west[2] / 2, 0.17).Y - 1.5
				part("TerraceStep", Vector3.new(STEP, top - foot, t.west[2]), CFrame.new(x, (top + foot) / 2, t.west[1]), PAVING, Enum.Material.Slate, root)
			end
		end
		local a, b = Vector3.new(t.x - w / 2, y, back), Vector3.new(t.x + w / 2, y, back)
		local e, f = at(t.x - w / 2, back - t.apron, 0.12), at(t.x + w / 2, back - t.apron, 0.12)
		triangle(a, b, f, 2, "TerraceRamp", PAVING, Enum.Material.Slate)
		triangle(a, f, e, 2, "TerraceRamp", PAVING, Enum.Material.Slate)
		local foot = Vector3.new(t.x, y, t.z)
		local cf = CFrame.lookAt(foot, foot + Vector3.new(0, 0, 1))
		if not place(t.model, cf, root) then
			local s = D.kit[t.model]
			missing[t.model] = (missing[t.model] or 0) + 1
			made.placeholder += 1
			placeholder(t.model, cf, s[1], s[2], s[3], root)
		end
	end
end
-- Temple courts (v5.4): enclosing wall behind the houses, flagstone paths, planted beds, dry garden, pond, trees and lamps. Everything lies in
-- the hill's plane; nothing on the ways in is higher than half a stud. Paths use the MaterialVariant "KiriFlagstone" (Slate) when it exists.
local FLAG = game:GetService("MaterialService"):FindFirstChild("KiriFlagstone")
local PATH, KERB, MOSS = Color3.fromRGB(150, 148, 140), Color3.fromRGB(186, 182, 170), Color3.fromRGB(96, 124, 62)
local function tilted(name: string, x1: number, z1: number, x2: number, z2: number, w: number, thick: number, drop: number, color: Color3, mat: Enum.Material)
	local a, b = at(x1, z1, drop), at(x2, z2, drop)
	local back = (a - b).Unit
	return part(name, Vector3.new(w, thick, (a - b).Magnitude), CFrame.fromMatrix((a + b) / 2 - UP * (thick / 2), UP:Cross(back), UP, back), color, mat, root)
end
local function blob(name: string, p: Vector3, size: Vector3, turn: number, color: Color3, mat: Enum.Material, solid: boolean)
	local b = part(name, size, CFrame.new(p) * CFrame.Angles(0, math.rad(turn), 0), color, mat, root, solid)
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Sphere
	mesh.Parent = b
end
local courts = 0
for _, c in D.courts or {} do
	if middle(c.middle) then
		courts += 1
		local flags = {}
		for i, p in c.paths do -- x, z, x, z, width, drop; the bit extra keeps crossing pieces with the same drop from flickering
			table.insert(flags, tilted("TemplePath", p[1], p[2], p[3], p[4], p[5], 1, p[6] + i % 3 * 0.006, PATH, Enum.Material.Slate))
		end
		for _, j in c.joints do
			table.insert(flags, disc("TemplePath", j[1], j[2], j[3], 0.07, PATH, Enum.Material.Slate))
		end
		for _, p in flags do
			if FLAG then
				p.MaterialVariant, p.Color = "KiriFlagstone", Color3.new(1, 1, 1)
			end
		end
		for _, e in c.edges do
			tilted("PathEdge", e[1], e[2], e[3], e[4], 1.2, 1, -0.12, KERB, Enum.Material.Granite)
		end
		for _, b in c.beds do
			disc("BedEdge", b[1], b[2], b[3] + 1.2, -0.2, KERB, Enum.Material.Cobblestone)
			disc("Bed", b[1], b[2], b[3], -0.3, MOSS, Enum.Material.LeafyGrass)
		end
		for _, b in c.pond do
			disc("PondEdge", b[1], b[2], b[3] + 2, -0.2, KERB, Enum.Material.Cobblestone)
			disc("Pond", b[1], b[2], b[3], -0.24, Color3.fromRGB(62, 112, 128), Enum.Material.SmoothPlastic).Reflectance = 0.25
		end
		for _, q in c.zen do -- raked sand: x, z, width, length
			local x, z, w, l = q[1], q[2], q[3], q[4]
			tilted("DryGarden", x, z - l / 2, x, z + l / 2, w, 1, -0.05, Color3.fromRGB(232, 226, 210), Enum.Material.Sand)
			for k = 1, math.floor(w / 2.4) - 1 do
				local u = x - w / 2 + k * 2.4
				tilted("DryGardenLine", u, z - l / 2 + 1, u, z + l / 2 - 1, 0.9, 0.5, -0.17, Color3.fromRGB(214, 206, 188), Enum.Material.Sand)
			end
			for _, s in { -1, 1 } do
				tilted("DryGardenEdge", x + s * (w / 2 + 0.6), z - l / 2 - 1.2, x + s * (w / 2 + 0.6), z + l / 2 + 1.2, 1.2, 1.4, -0.4, Color3.fromRGB(96, 78, 62), Enum.Material.Wood)
				tilted("DryGardenEdge", x - w / 2, z + s * (l / 2 + 0.6), x + w / 2, z + s * (l / 2 + 0.6), 1.2, 1.4, -0.4, Color3.fromRGB(96, 78, 62), Enum.Material.Wood)
			end
		end
		for _, r in c.rocks do -- x, z, width, depth, height, turn
			blob("Rock", at(r[1], r[2], -r[5] * 0.25), Vector3.new(r[3], r[5], r[4]), r[6], Color3.fromRGB(112, 112, 108), Enum.Material.Slate, true)
		end
		for i, b in c.bushes do
			blob("Bush", at(b[1], b[2], -b[3] * 0.6), Vector3.new(b[3] * 2, b[3] * 1.6, b[3] * 2), 0, if i % 4 == 0 then Color3.fromRGB(176, 72, 84) else Color3.fromRGB(70, 108, 54), Enum.Material.Grass, false)
		end
		for _, t in c.trees do -- model, x, z, scale, turn
			local p = at(t[2], t[3], -0.2)
			local m = place(t[1], CFrame.new(p) * CFrame.Angles(0, math.rad(t[5]), 0), root)
			if m then
				m:ScaleTo(m:GetScale() * t[4])
			else
				missing[t[1]] = (missing[t[1]] or 0) + 1
				part("CourtTrunk", Vector3.new(1.4, 11, 1.4) * t[4], CFrame.new(p + Vector3.new(0, 5 * t[4], 0)), Color3.fromRGB(92, 68, 52), Enum.Material.Wood, root)
				blob("CourtCrown", p + Vector3.new(0, 15 * t[4], 0), Vector3.new(22, 14, 22) * t[4], 0, MOSS, Enum.Material.Grass, false)
			end
			made.trees += 1
		end
		for _, w in c.walls do -- variant (1 long, 2 short, 3 pillar), x, z, plane height at its higher end, direction x, z, stretch
			local dir = Vector3.new(w[5], 0, w[6])
			local foot = Vector3.new(w[2], w[4] - 0.17 - 1.43, w[3])
			if w[1] == 3 then -- a pillar takes its height from the section above it; its own lowest corner must stay in the ground
				foot = Vector3.new(w[2], math.min(foot.Y, at(w[2], w[3], 0.17).Y - 0.3), w[3])
			end
			local name, long = "Kiri_TempleWall_V" .. w[1], ({ 16, 8, 7.7 })[w[1]]
			local cf = CFrame.fromMatrix(foot, dir, Vector3.yAxis, dir:Cross(Vector3.yAxis))
			local m = place(name, cf, root)
			if m then
				for _, p in m:GetDescendants() do
					if p:IsA("BasePart") then
						p.Size *= Vector3.new(w[7], 1, 1)
					end
				end
			else
				missing[name] = (missing[name] or 0) + 1
				part("CourtWall", Vector3.new(long * w[7], 11.8, if w[1] == 3 then 7.7 else 4), cf * CFrame.new(0, 5.9, 0), Color3.fromHex("#e4dac4"), Enum.Material.Plaster, root)
			end
		end
		for _, l in c.lamps do
			local p = at(l[1], l[2], 0.17)
			if place("Kiri_Lamp_Shrine", CFrame.lookAt(p, p + Vector3.new(l[3], 0, l[4])), root) then
				made.lamps += 1
			end
		end
	end
end
local waiting = {}
for name, n in missing do
	table.insert(waiting, name .. " x" .. n)
end
return ("BuildKiriBuildings: %d finished buildings, %d placeholders (%s), %d walls, %d lamps, %d lanterns, %d vending machines, %d middles, %d trees, %d parking lots (%d bays), %d terraces, %d temple courts, %d fence pieces, %d parts"):format(
	made.real, made.placeholder, table.concat(waiting, ", "), made.walls, made.lamps, made.lanterns, made.vending, made.middles, made.trees, lots, bays, terraces, courts, fences, made.parts)
