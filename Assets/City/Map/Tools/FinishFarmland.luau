--!nocheck
-- Edit mode, CarGame_MapV2 only, after BuildFarmland (and again after every rerun of it; also after BuildTekko, the halls stand there). Safe to run again.
-- 1. Two dirt tracks ran into halls of Tekko: a piece of old fence and two bales close them before the wall.
-- 2. A groove up to 1.6 deep along the west highway's edge (x -4434, z 2286 to 2460) is filled. The ground before lies in ServerStorage.Farmland_Terrain_before.
assert(game.PlaceId == 101347881120570, "FinishFarmland: wrong place, only CarGame_MapV2 (101347881120570)")
local CS, store, terrain = game:GetService("CollectionService"), game:GetService("ServerStorage"), workspace.Terrain
local V3, M = Vector3.new, Enum.Material
local farm = assert(workspace.City:FindFirstChild("Farmland"), "FinishFarmland: run BuildFarmland first")
local kit = assert(store:FindFirstChild("FarmKit"), "FinishFarmland: no FarmKit")
local data = game:GetService("HttpService"):JSONDecode(store.MapV2Data.Farmland3.Value)
if farm:FindFirstChild("Ends") then
	farm.Ends:Destroy()
end
local ends = Instance.new("Folder")
ends.Name, ends.Parent = "Ends", farm
local rays = RaycastParams.new()
rays.FilterType, rays.FilterDescendantsInstances, rays.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local function bed(x, z)
	local hit = workspace:Raycast(V3(x, 200, z), V3(0, -300, 0), rays)
	return hit and hit.Position.Y or error(("FinishFarmland: no ground at %d, %d"):format(x, z))
end
local function part(name, size, cf, color, mat, more)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.Size, p.CFrame, p.Color, p.Material = name, true, false, size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in more or {} do
		p[k] = v
	end
	p.Parent = ends
	return p
end
local function far(p, limit)
	p:SetAttribute("FarAt", limit)
	CS:AddTag(p, "FarHide")
end
local WOOD, GREY = Color3.fromRGB(112, 96, 78), Color3.fromRGB(122, 112, 98) -- as in BuildFarmland
local said = {}
for id, stop in { t18 = 2498.6, t21 = 2467 } do -- z: 12 before the wall; at t21 before the asphalt lane along the silos
	local track = assert(data.tracks[id], "FinishFarmland: no track " .. id)
	local at, dir
	for i = 2, #track do
		local a, b = V3(track[i - 1][1], 0, track[i - 1][2]), V3(track[i][1], 0, track[i][2])
		if not at and b.Z >= stop then
			at, dir = a:Lerp(b, (stop - a.Z) / (b.Z - a.Z)), (b - a).Unit
		end
	end
	local side = V3(-dir.Z, 0, dir.X)
	local last
	for i = -3, 3 do -- posts closer than a car is wide
		local q = at + side * i * 4.4 + dir * ((i * 7) % 3 - 1) * 0.15
		local y, n = bed(q.X, q.Z), (i * 17 + 60) % 11
		far(part("FencePost", V3(0.7, 5.2, 0.7), CFrame.new(q.X, y + 1.7, q.Z) * CFrame.Angles((n - 5) * 0.012, n, (n % 4 - 1.5) * 0.03), WOOD:Lerp(GREY, n / 11), M.Wood), 450)
		local now = V3(q.X, y, q.Z)
		if last then
			for k, h in { 1.5, 3.3 } do
				local u, v = last + V3(0, h + (n % 3 - 1) * 0.12, 0), now + V3(0, h, 0)
				far(part("FenceBoard", V3(0.25, 0.8, (v - u).Magnitude + 0.5), CFrame.lookAt((u + v) / 2, v), WOOD:Lerp(GREY, (n + k) % 7 / 7), M.WoodPlanks, { CanCollide = false, CanQuery = false, CastShadow = false }), 450)
			end
		end
		last = now
	end
	for k, s in { -5.2, 3.6 } do
		local q = at + side * s - dir * (4.6 + k)
		local cf = CFrame.new(q.X, bed(q.X, q.Z), q.Z) * CFrame.Angles(0, 0.7 * k, 0)
		local m = kit.Farm_Bale:Clone()
		m:PivotTo(cf)
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.Anchored, p.CanTouch, p.CastShadow = true, false, true
				far(p, 650)
			end
		end
		m.Parent = ends
		part("Bale", V3(5.6, 5.4, 5), cf * CFrame.new(0, 2.6, 0), GREY, M.WoodPlanks, { Transparency = 1, CanQuery = false, CastShadow = false })
	end
	table.insert(said, ("%s closed at (%d, %d)"):format(id, at.X, at.Z))
end
-- the groove
local road = RaycastParams.new()
road.FilterType, road.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { workspace.City.Roads }
local filled, deep = 0, 0
for z = 2286, 2462, 4 do
	local hit = workspace:Raycast(V3(-4437, 200, z), V3(0, -300, 0), road)
	local was = hit and bed(-4432.5, z)
	if was and math.abs(hit.Position.Y - was) > 0.3 and math.abs(hit.Position.Y - was) < 4 then
		deep = math.max(deep, hit.Position.Y - was)
		local low = math.floor(hit.Position.Y / 4) * 4 - 12
		local cell = Region3.new(V3(-4436, low, z - 2), V3(-4432, low + 20, z + 2))
		local mats, occ = terrain:ReadVoxels(cell, 4)
		for i = 1, 5 do -- the ground shows about 2 above the filled part of a cell, as in BuildFarmland
			local o = math.clamp((hit.Position.Y - 0.1 - 2 - (low + (i - 1) * 4)) / 4, 0, 1)
			occ[1][i][1] = o
			mats[1][i][1] = if o > 0 then M.Ground else M.Air
		end
		terrain:WriteVoxels(cell, 4, mats, occ)
		filled += 1
	end
end
local msg = ("FinishFarmland: %s; groove beside the west highway filled at %d places, up to %.1f deep"):format(table.concat(said, ", "), filled, deep)
print(msg)
return msg
