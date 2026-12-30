--!nocheck
-- Sakura polish, step 3, for all sakura regions (Hanamori forest, lake, Hanamori streets, Hanamori II): free view from the lookout, round paper lanterns, clearer
-- basins, lawns with tufts of grass and flowers, contact shadows under all roadside trees, visible spray at the falls. Nothing on roads. Run in EDIT mode in
-- CarGame_MapV2 after ImportCrowns2 and SwapCrowns2, and again after every new run of BuildHanamori2 or BuildHanamoriStreets. Safe to run again.
-- Trees that go: ServerStorage.SakuraPolish_Removed. The ground before: ServerStorage.SakuraPolish_Terrain_before. Never delete either.
assert(game.PlaceId == 101347881120570, "SakuraPolish: wrong place, only CarGame_MapV2 (101347881120570)")
local TUFTS_MOST, EYE = 2200, 5.3 -- tufts on the whole map; eyes of a standing player above the ground
local SHADOW = "rbxassetid://132206322789445" -- Contact_Shadow.png
local CS, store, Http = game:GetService("CollectionService"), game:GetService("ServerStorage"), game:GetService("HttpService")
local V3, up, rgb, M = Vector3.new, Vector3.yAxis, Color3.fromRGB, Enum.Material
local city, terrain = workspace.City, workspace.Terrain
local kit = assert(store:FindFirstChild("ForestKit"), "SakuraPolish: no ForestKit")
local tufts = { kit:FindFirstChild("Meadow_Tuft_V1"), kit:FindFirstChild("Meadow_Tuft_V2") }
assert(#tufts == 2, "SakuraPolish: run ImportCrowns2 first (Meadow_Tuft_V1 and V2)")
assert(store:FindFirstChild("ForestKit_Old2"), "SakuraPolish: run ImportCrowns2 and SwapCrowns2 first")
local hill = assert(city:FindFirstChild("Hanamori2"), "SakuraPolish: no Hanamori2")
local data = assert(store.MapV2Data:FindFirstChild("Hanamori2"), "SakuraPolish: MapV2Data.Hanamori2 is missing")
local D = Http:JSONDecode(data.Value)
local before = city:FindFirstChild("SakuraPolish")
if before then
	before:Destroy()
end
for _, p in CS:GetTagged("PolishShadow") do
	p:Destroy()
end
local root = Instance.new("Folder")
root.Name, root.Parent = "SakuraPolish", city
local removed = store:FindFirstChild("SakuraPolish_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "SakuraPolish_Removed", store

local ground, dry = RaycastParams.new(), RaycastParams.new()
ground.FilterType, ground.FilterDescendantsInstances = Enum.RaycastFilterType.Include, { terrain }
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local hard = {} -- all roads, squares and paths
for _, p in CS:GetTagged("MapV2Road") do
	if p:IsA("BasePart") and p:IsDescendantOf(workspace) and p.Name ~= "GuardRail" then
		table.insert(hard, p)
	end
end
for _, p in city:GetDescendants() do
	if p:IsA("BasePart") and (p.Name == "RoadTar" or p.Name == "CirclePad" or p.Name == "LookoutSlab" or p.Name == "LookoutEntrance") then
		table.insert(hard, p)
	end
end
local onHard = RaycastParams.new()
onHard.FilterType, onHard.FilterDescendantsInstances = Enum.RaycastFilterType.Include, hard

-- 1. The view from the lookout: no crown above the eyes of somebody who stands at its south edge. A tree that is only a little too high gets smaller, if no lane
-- lies under it; the others go
local LOT, gone, less = D.lot, 0, 0
local floor = workspace:Raycast(V3(LOT[1], 400, LOT[2]), V3(0, -400, 0), onHard)
local eye = (if floor then floor.Position.Y else assert(LOT[5], "SakuraPolish: no lookout slab")) + EYE
local south = LOT[2] + LOT[4] / 2
local function top(p)
	local cf, s = p.CFrame, p.Size
	return cf.Position.Y + (math.abs(cf.RightVector.Y) * s.X + math.abs(cf.UpVector.Y) * s.Y + math.abs(cf.LookVector.Y) * s.Z) / 2
end
local trees = {} -- every cherry tree: beside the roads a pair Near and Far in one model, further in a single model
for _, m in city:GetDescendants() do
	if m:IsA("Model") and m.Name ~= "Far" and m:FindFirstChild("Blossom") and m:FindFirstChild("Trunk") then
		local pair = if m.Name == "Near" then m.Parent else nil
		table.insert(trees, { pair or m, (pair and pair:GetAttribute("Foot")) or m:GetPivot().Position, m.Blossom, if pair then { m, pair:FindFirstChild("Far") } else { m } })
	end
end
table.sort(trees, function(a, b)
	return if a[2].X == b[2].X then a[2].Z < b[2].Z else a[2].X < b[2].X
end)
for _, t in trees do
	local m, foot, crown = t[1], t[2], t[3]
	if math.abs(foot.X - LOT[1]) < LOT[3] / 2 + 30 and foot.Z > south - 6 and foot.Z < south + 190 then
		local limit = eye - 1.2
		local high = top(crown)
		if high > limit then
			local f = (limit - foot.Y) / (high - foot.Y)
			local lane = false
			local r = math.max(crown.Size.X, crown.Size.Z) / 2
			for a = 0, 7 do
				lane = lane or workspace:Raycast(foot + V3(math.cos(a * math.pi / 4) * r, 40, math.sin(a * math.pi / 4) * r), V3(0, -70, 0), onHard) ~= nil
			end
			if f > (if lane then 0.93 else 0.62) then
				for _, one in t[4] do
					one:ScaleTo(one:GetScale() * f)
				end
				less += 1
			else
				m.Parent = removed
				gone += 1
			end
		end
	end
end

-- 2. Paper lanterns: a lying roller stood upright, black rings above and below, light not quite as harsh
local LAY = CFrame.Angles(0, 0, math.pi / 2)
local lanterns = 0
for _, p in city:GetDescendants() do
	if p.Name == "PaperLantern" and p:IsA("BasePart") then
		if p.Shape ~= Enum.PartType.Cylinder then
			local at = p.CFrame
			p.Shape = Enum.PartType.Cylinder
			p.Size, p.CFrame = V3(1.9, 1.7, 1.7), at * LAY
			local c = p:GetAttribute("NeonColor")
			if c then
				p:SetAttribute("NeonColor", Color3.new(c.R * 0.86, c.G * 0.80, c.B * 0.72))
				p.Color = p:GetAttribute("NeonColor")
			end
		end
		for _, s in { -1, 1 } do
			local r = Instance.new("Part")
			r.Name, r.Shape, r.Anchored, r.CanCollide, r.CanTouch, r.CanQuery, r.CastShadow = "LanternRing", Enum.PartType.Cylinder, true, false, false, false, false
			r.Size, r.CFrame, r.Color, r.Material = V3(0.22, 1.25, 1.25), p.CFrame * CFrame.new(s * 1.02, 0, 0), rgb(26, 24, 26), M.SmoothPlastic
			r:SetAttribute("FarAt", 260)
			CS:AddTag(r, "FarHide")
			r.Parent = root
		end
		lanterns += 1
	end
end

-- 3. The eight basins: 2.9 to 3.1 deep they were only dark blue. The bed comes up to about 1.5 under the water and gets pale stone, so that you see it
local backup = store:FindFirstChild("SakuraPolish_Terrain_before")
if not backup then
	backup = Instance.new("Folder")
	backup.Name, backup.Parent = "SakuraPolish_Terrain_before", store
end
local raised, deep = 0, {}
for i, b in D.basins do
	local lo = V3((b[1] - b[3] - 8) // 4 * 4, (b[5] - 14) // 4 * 4, (b[2] - b[4] - 8) // 4 * 4)
	local hi = V3((b[1] + b[3] + 12) // 4 * 4, (b[5] + 10) // 4 * 4, (b[2] + b[4] + 12) // 4 * 4)
	if not backup:FindFirstChild("Basin" .. i) then
		local c = terrain:CopyRegion(Region3int16.new(Vector3int16.new(lo.X // 4, lo.Y // 4, lo.Z // 4), Vector3int16.new(hi.X // 4 - 1, hi.Y // 4 - 1, hi.Z // 4 - 1)))
		c.Name = "Basin" .. i
		c:SetAttribute("Corner", lo)
		c.Parent = backup
	end
	local region = Region3.new(lo, hi)
	local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
	local mats, occ, liquid = vox.SolidMaterial, vox.SolidOccupancy, vox.LiquidOccupancy
	local ny = #mats[1]
	-- (only water of this basin: the box also holds the edge of the next one, which got a spike of ground and water)
	-- Where ground and water together fill more than the top cell, no surface of water is drawn at all: the bed stays below that (basins 5 and 6)
	local cell = math.ceil(b[5] / 4 - 1) * 4
	local most = cell + 4 * (0.99 - (b[5] - cell) / 4) + 2
	for ix = 1, #mats do
		for iz = 1, #mats[1][1] do
			local solid, high = 0, -1e9 -- high: the top of the water in this column
			for iy = 1, ny do
				solid += occ[ix][iy][iz]
				if liquid[ix][iy][iz] > 0 then
					high = math.max(high, lo.Y + (iy - 1 + liquid[ix][iy][iz]) * 4)
				end
			end
			local x, z = lo.X + ix * 4 - 2, lo.Z + iz * 4 - 2
			local y = lo.Y + solid * 4 + 2 -- the surface lies 2 above what is filled
			local bed = b[5] - 1.5 + 0.35 * math.noise(x / 6, z / 6, 21)
			if math.abs(high - b[5]) < 1 and y < b[5] - 0.3 then
				local fill = math.min(math.max(y, bed), most) - 2
				raised += if bed > y + 0.05 then 1 else 0
				for iy = 1, ny do
					local y0 = lo.Y + (iy - 1) * 4
					local o = math.clamp((fill - y0) / 4, 0, 1)
					occ[ix][iy][iz] = o
					if o == 0 then
						mats[ix][iy][iz] = M.Air
					elseif fill - y0 < 8 then
						mats[ix][iy][iz] = if math.noise(x / 9, z / 9, 5) > 0.12 then M.Slate else M.Limestone
					elseif mats[ix][iy][iz] == M.Air then
						mats[ix][iy][iz] = M.Slate
					end
					liquid[ix][iy][iz] = if o < 1 then math.clamp((b[5] - y0) / 4, 0, 1) else 0
				end
			end
		end
	end
	terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liquid })
	task.wait()
end
task.wait(0.8) -- raycasts see changed ground only some frames later
for _, b in D.basins do
	local a, c = workspace:Raycast(V3(b[1], b[5] + 60, b[2]), V3(0, -120, 0), ground), workspace:Raycast(V3(b[1], b[5] + 60, b[2]), V3(0, -120, 0), dry)
	table.insert(deep, if a and c and a.Material == M.Water then ("%.1f"):format(a.Position.Y - c.Position.Y) else "DRY")
end

-- 4. Under the roadside trees: contact shadows where there are none yet (in the model "Near": TreeSwap hides them in the distance); the ones there get larger
local rng = Random.new(77)
local shades, spots = 0, {}
for _, p in city:GetDescendants() do
	if p.Name == "ContactShadow" and p:IsA("BasePart") then
		if not p:GetAttribute("Wider") then
			p:SetAttribute("Wider", true)
			p.Size *= V3(1.3, 1, 1.3)
		end
		spots[V3(p.Position.X // 8, 0, p.Position.Z // 8)] = true
	end
end
local function land(x, y, z)
	local hit = workspace:Raycast(V3(x, y + 30, z), V3(0, -60, 0), ground)
	return if hit and hit.Material ~= M.Water then hit.Position else nil, hit
end
local list = CS:GetTagged("TreeSwap")
table.sort(list, function(a, b)
	local p, q = a:GetAttribute("Foot") or up, b:GetAttribute("Foot") or up
	return if p.X == q.X then p.Z < q.Z else p.X < q.X
end)
for i, m in list do
	local foot, near = m:GetAttribute("Foot"), m:FindFirstChild("Near")
	local trunk = near and near:FindFirstChild("Trunk")
	if foot and trunk and m:IsDescendantOf(city) then
		local taken = false
		for dx = -1, 1 do
			for dz = -1, 1 do
				taken = taken or spots[V3(foot.X // 8 + dx, 0, foot.Z // 8 + dz)]
			end
		end
		local r = math.clamp(trunk.Size.X * 1.1, 6, 11)
		local k = r * 0.5
		local e, w, s, n = land(foot.X + k, foot.Y, foot.Z), land(foot.X - k, foot.Y, foot.Z), land(foot.X, foot.Y, foot.Z + k), land(foot.X, foot.Y, foot.Z - k)
		if not taken and e and w and s and n and not workspace:Raycast(foot + up * 8, V3(0, -16, 0), onHard) then
			local ax, az = (e - w).Unit, (s - n).Unit
			local normal = az:Cross(ax).Unit
			if normal.Y > 0.85 then
				local p = Instance.new("Part")
				p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = "ContactShadow", true, false, false, false, false, 1
				p.Size = V3(2 * r, 0.1, 2 * r)
				p.CFrame = CFrame.fromMatrix((e + w + s + n) / 4 + normal * 0.4, ax, normal) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0)
				p:SetAttribute("Wider", true)
				local d = Instance.new("Decal")
				d.Face, d.Texture, d.Parent = Enum.NormalId.Top, SHADOW, p
				CS:AddTag(p, "PolishShadow")
				p.Parent = near
				shades += 1
			end
		end
	end
	if i % 200 == 0 then
		task.wait()
	end
end

-- 5. Lawns: tufts of longer grass and small flowers, in drifts by noise as they really grow, beside the roads where you see them. Each drift has its flower colour
local meadow = Instance.new("Folder")
meadow.Name, meadow.Parent = "Meadow", root
local GREEN = { rgb(74, 104, 48), rgb(86, 116, 52), rgb(98, 118, 58) }
local BLOOM = { rgb(240, 236, 220), rgb(236, 208, 96), rgb(168, 150, 206), rgb(240, 236, 220) } -- white, buttercup, violet
local box = OverlapParams.new()
box.FilterType, box.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { terrain, root }
local spotsOf, count, tried = {}, 0, 0
local seen = {} -- squares of 40 round the coloured roads, the lookout and the blankets in the glade: further away nobody would see tufts
local function see(x, z)
	for dx = -1, 1 do
		for dz = -1, 1 do
			seen[V3(x // 40 + dx, 0, z // 40 + dz)] = true
		end
	end
end
for _, p in hard do
	if p:GetAttribute("ForestColor") or p.Name == "RoadTar" or p.Name == "CirclePad" or p.Name == "LookoutSlab" then
		local long = if p.Size.X > p.Size.Z then p.CFrame.RightVector * p.Size.X else p.CFrame.LookVector * p.Size.Z
		local n = math.ceil(long.Magnitude / 30)
		for i = 0, n do
			local q = p.Position + long * (i / n - 0.5)
			see(q.X, q.Z)
		end
	end
end
for _, b in D.mats do
	see(b[1], b[2])
end
for _, t in trees do
	local foot = t[2]
	if t[1]:IsDescendantOf(city) then
		for _ = 1, 5 do
			local a, r = rng:NextNumber(0, 6.28), rng:NextNumber(8, 34)
			local x, z = foot.X + math.cos(a) * r, foot.Z + math.sin(a) * r
			local drift = math.noise(x / 46, z / 46, 31) + 0.35 * math.noise(x / 13, z / 13, 8)
			if drift > -0.05 and seen[V3(x // 40, 0, z // 40)] then
				table.insert(spotsOf, { x, foot.Y, z, drift, rng:NextNumber(0, 6.28), rng:NextNumber(0.6, 1.15), rng:NextNumber() })
			end
		end
	end
end
local step = math.max(1, #spotsOf / (TUFTS_MOST * 1.6)) -- evenly over all regions, if there are more places than tufts
local used = {}
local index = 1
while index <= #spotsOf and count < TUFTS_MOST do
	local q = spotsOf[math.floor(index)]
	index += step
	tried += 1
	local at, hit = land(q[1], q[2], q[3])
	local key = V3(q[1] // 7, 0, q[3] // 7)
	if at and not used[key] and (hit.Material == M.Grass or hit.Material == M.LeafyGrass) and hit.Normal.Y > 0.84 then
		local free = true
		for a = 0, 5 do -- the whole tuft beside the road, not over its edge
			free = free and not workspace:Raycast(at + V3(math.cos(a * math.pi / 3) * 6, 12, math.sin(a * math.pi / 3) * 6), V3(0, -20, 0), onHard)
		end
		if free and #workspace:GetPartBoundsInBox(CFrame.new(at + up * 1.2), V3(5, 1.6, 5), box) == 0 then
			used[key] = true
			local c = tufts[if q[7] < 0.55 then 1 else 2]:Clone()
			c:ScaleTo(c:GetScale() * q[6])
			local n = up:Lerp(hit.Normal, 0.85).Unit
			local side = (V3(math.cos(q[5]), 0, math.sin(q[5])) - n * n:Dot(V3(math.cos(q[5]), 0, math.sin(q[5])))).Unit
			c:PivotTo(CFrame.fromMatrix(at - n * 0.12, side, n))
			c.Blades.Color = GREEN[1 + math.floor(q[7] * 8) % 3]
			c.Flowers.Color = BLOOM[1 + math.floor((math.noise(q[1] / 150, q[3] / 150, 77) + 0.5) * 3.99) % 4]
			for _, p in c:GetChildren() do
				p:SetAttribute("FarAt", if p.Name == "Flowers" then 210 else 170)
				CS:AddTag(p, "FarHide")
				p.Parent = meadow
			end
			c:Destroy()
			count += 1
		end
	end
	if tried % 100 == 0 then
		task.wait()
	end
end

-- 6. Spray at the foot of the falls: more and larger drops of mist
local spray = 0
for _, p in hill:GetDescendants() do
	if p.Name == "Spray" and p:IsA("BasePart") then
		local e = p:FindFirstChildOfClass("ParticleEmitter")
		if e then
			e.Rate, e.Lifetime, e.Speed, e.Size = 12, NumberRange.new(1, 2), NumberRange.new(0.8, 2), NumberSequence.new(1.6, 4.2)
			e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.2, 0.7), NumberSequenceKeypoint.new(1, 1) })
			e.LightEmission = 0.25
			spray += 1
		end
	end
end
local msg = ("SakuraPolish: lookout: eyes at %.1f, %d trees put aside, %d made smaller; %d lanterns round; basins: %d columns raised, now deep %s; %d new contact shadows; %d tufts of %d places tried; spray at %d falls"):format(
	eye, gone, less, lanterns, raised, table.concat(deep, " / "), shades, count, tried, spray)
print(msg)
return msg
