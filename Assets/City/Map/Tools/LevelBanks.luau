--!strict
-- Map v2: levels the ground behind the open tunnel and underpass walls (TunnelWall) to 0.3 under the wall top. Run in EDIT mode in
-- CarGame_MapV2, after every BuildRoads run that writes terrain, and after BuildJunctions. BuildRoads fills those banks with blocks,
-- which Studio rounds by up to 2 studs; this writes the height of each 4-stud column instead. Works from the built parts, so a rerun
-- changes nothing more.
-- Behind the first BAND studs the ground may stay above or below that level, by 1 stud per 2 studs further out, as far as REACH.
assert(game.PlaceId == 101347881120570, "LevelBanks: wrong place, only CarGame_MapV2 (101347881120570)")

local WALL_THICK = 4 -- as in BuildRoads
local UNDER = 0.3
local FIRST = 3.7 -- columns nearer to the wall's inner face than this are only lowered, or the ground would show through the wall
local BAND = 5
local REACH = 21 -- from the wall's outer face
local LIFT = 2 -- Studio draws (and rays hit) a column's surface 2 studs over its filled height
local SOLID = 0.02
local TILE = 64
local terrain = workspace.Terrain
local CollectionService = game:GetService("CollectionService")

local function only(list: { Instance }): RaycastParams
	local p = RaycastParams.new()
	p.FilterType = Enum.RaycastFilterType.Include
	p.FilterDescendantsInstances = list
	p.IgnoreWater = true
	return p
end
local walls, roofs, paving = {}, {}, {}
local own: { [string]: { Instance } } = {}
local roofed: { [string]: boolean } = {} -- tunnels; the others are cuts (U3, U7)
for _, p in workspace.City.Roads.TunnelShell:GetChildren() do
	if p.Name == "TunnelWall" then
		table.insert(walls, p)
	elseif p.Name == "TunnelRoof" or p.Name == "PortalFace" then
		table.insert(roofs, p)
		roofed[p:GetAttribute("RoadId")] = true
	end
end
for _, p in CollectionService:GetTagged("MapV2Road") do
	if p:GetAttribute("Slab") then
		local id = p:GetAttribute("RoadId")
		own[id] = own[id] or {}
		table.insert(own[id], p)
		table.insert(paving, p)
	end
end
local onWall, onRoof, onGround = only(walls), only(roofs), only({ terrain })
local near = OverlapParams.new()
near.FilterType = Enum.RaycastFilterType.Include
near.FilterDescendantsInstances = paving

local clock = os.clock()
local function breathe()
	if os.clock() - clock > 0.1 then
		task.wait()
		clock = os.clock()
	end
end
local function ground(x: number, z: number, y: number): number?
	local hit = workspace:Raycast(Vector3.new(x, y + 80, z), Vector3.new(0, -300, 0), onGround)
	return hit and hit.Position.Y
end

local function besideOther(x: number, z: number, st: any): boolean -- another road's slab within 5 studs
	for _, p in workspace:GetPartBoundsInBox(CFrame.new(x, st.top, z), Vector3.new(10, 24, 10), near) do
		if p:GetAttribute("RoadId") ~= st.id then
			return true
		end
	end
	return false
end

-- Every column behind a wall belongs to its nearest station along the wall.
type Station = { at: Vector3, out: Vector3, top: number, id: string, open: boolean }
type Column = { x: number, z: number, o: number, off: number, st: Station }
local stations: { Station } = {}
local columns: { [string]: Column } = {}
local ownParams = {}
for id, list in own do
	ownParams[id] = only(list)
end
for _, w in walls do
	if w:IsA("WedgePart") then
		continue -- it stands on a box of the same length
	end
	local id = w:GetAttribute("RoadId")
	local n = math.max(1, math.ceil(w.Size.Z / 2))
	for k = 0, n do
		breathe()
		local c = (w.CFrame * CFrame.new(0, w.Size.Y / 2, (k / n - 0.5) * (w.Size.Z - 0.2))).Position
		local hit = workspace:Raycast(c + Vector3.new(0, 30, 0), Vector3.new(0, -40, 0), onWall)
		if not hit then
			continue
		end
		local out: Vector3? = nil -- away from the wall's own road
		for _, s in { 1, -1 } do
			for _, far in { 8, 16 } do
				if not out and workspace:Raycast(c + w.CFrame.RightVector * s * far + Vector3.new(0, 10, 0), Vector3.new(0, -60, 0), ownParams[id]) then
					out = -w.CFrame.RightVector * s
				end
			end
		end
		if not out then
			continue
		end
		local st = { at = c - out * (WALL_THICK / 2), out = out, top = hit.Position.Y, id = id,
			open = not workspace:Raycast(c - Vector3.new(0, 1, 0), Vector3.new(0, 40, 0), onRoof) }
		table.insert(stations, st)
		local reach = WALL_THICK + REACH
		for x = math.floor((st.at.X - reach) / 4) * 4 + 2, st.at.X + reach, 4 do
			for z = math.floor((st.at.Z - reach) / 4) * 4 + 2, st.at.Z + reach, 4 do
				local v = Vector3.new(x - st.at.X, 0, z - st.at.Z)
				local o = v:Dot(out)
				local off = (v - out * o).Magnitude
				if o >= 1.5 and o <= reach and off <= 3 then
					local key = x .. "," .. z
					local have = columns[key]
					if not have or off + o / 4 < have.off + have.o / 4 then
						columns[key] = { x = x, z = z, o = o, off = off, st = st }
					end
				end
			end
		end
	end
end

local function measure(): (number, number, number, number, string)
	task.wait(0.5) -- terrain raycasts see an edit only after a frame
	local high, low, bad, n, at = 0, 0, 0, 0, ""
	for _, s in stations do
		breathe()
		local p = s.at + s.out * (WALL_THICK + 2)
		if s.open and not besideOther(p.X, p.Z, s) then
			local over = (ground(p.X, p.Z, s.top) or -math.huge) - s.top
			n += 1
			if over > 0.3 or over < -1.5 then
				bad += 1
				at ..= if bad <= 12 then (" %s (%d, %d) %.1f"):format(s.id, p.X, p.Z, over) else ""
			end
			high, low = math.max(high, over), math.min(low, over)
		end
	end
	return high, low, bad, n, at
end
local h0, l0, b0, n0 = measure()

local tiles: { [string]: { Column } } = {}
for _, c in columns do
	breathe()
	-- Beside another road the ground follows that road.
	if c.st.open and not besideOther(c.x, c.z, c.st) then
		local key = math.floor(c.x / TILE) .. "," .. math.floor(c.z / TILE)
		tiles[key] = tiles[key] or {}
		table.insert(tiles[key], c)
	end
end
local raised, lowered = 0, 0
for key, list in tiles do
	breathe()
	local t = key:split(",")
	local x0, z0 = (tonumber(t[1]) :: number) * TILE, (tonumber(t[2]) :: number) * TILE
	local lo, hi = math.huge, -math.huge
	for _, c in list do
		lo, hi = math.min(lo, c.st.top), math.max(hi, c.st.top)
	end
	local y0, y1 = math.floor(lo / 4) * 4 - 60, math.ceil(hi / 4) * 4 + 60
	local region = Region3.new(Vector3.new(x0, y0, z0), Vector3.new(x0 + TILE, y1, z0 + TILE))
	local mats, occ = terrain:ReadVoxels(region, 4)
	local ny = (y1 - y0) / 4
	for _, c in list do
		local ix, iz = (c.x - x0 + 2) / 4, (c.z - z0 + 2) / 4
		local old, mat = 0, Enum.Material.Grass -- the top voxel with ground in it
		for iy = ny, 1, -1 do
			local m = mats[ix][iy][iz]
			if m ~= Enum.Material.Air and m ~= Enum.Material.Water and occ[ix][iy][iz] > SOLID then
				old, mat = iy, m
				break
			end
		end
		if old == 0 then
			continue
		end
		local now = y0 + (old - 1 + occ[ix][old][iz]) * 4 + LIFT
		local level = c.st.top - UNDER
		-- Studio rounds the ground off beside the drop into a narrow cut: the first column behind its wall stands 1 higher.
		if not roofed[c.st.id] and c.o >= FIRST and c.o < FIRST + 2 then
			level += 1
		end
		local slack = math.max(c.o - WALL_THICK - BAND, 0) / 2
		local want = math.clamp(now, if c.o < FIRST then -math.huge else level - slack, level + slack) -- inside the wall: only lower
		if math.abs(want - now) < 0.1 then
			continue
		end
		raised += if want > now then 1 else 0
		lowered += if want < now then 1 else 0
		for iy = 1, ny do
			local full = math.clamp((want - LIFT - (y0 + (iy - 1) * 4)) / 4, 0, 1)
			if full <= 0 then
				if iy <= old then
					mats[ix][iy][iz], occ[ix][iy][iz] = Enum.Material.Air, 0
				end
			elseif full < 1 or iy >= old then
				mats[ix][iy][iz], occ[ix][iy][iz] = mat, full
			end
		end
	end
	terrain:WriteVoxels(region, 4, mats, occ)
end

local h1, l1, b1, n1, at = measure()
local msg = ("LevelBanks: %d columns raised, %d lowered; ground over the wall top at most %.2f (was %.2f), under it %.2f (was %.2f); outside +0.3 / -1.5: %d of %d spots (was %d of %d)%s"):format(
	raised, lowered, h1, h0, -l1, -l0, b1, n1, b0, n0, at)
print(msg)
return msg
