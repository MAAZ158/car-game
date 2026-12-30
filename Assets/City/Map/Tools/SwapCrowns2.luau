--!nocheck
-- Sakura polish, step 2: exchanges every cherry tree of all sakura regions for the new model of the same kind, in place: same foot, size, turn, lean, tint,
-- distances and tags. New: a tree that was widened for a road (up to 1.6 times) also gets a higher crown now, so its twigs are hardly stretched any more; its lowest
-- twigs stay where they are. Every blossom gets the tag "SakuraBlossom" (for BlossomNight). No ground, no roads. Run in EDIT mode in CarGame_MapV2 after ImportCrowns2.
-- Safe to run again. BACK = true brings the trees of 29 Dec back.
assert(game.PlaceId == 101347881120570, "SwapCrowns2: wrong place, only CarGame_MapV2 (101347881120570)")
local BACK = false
local CS, store = game:GetService("CollectionService"), game:GetService("ServerStorage")
local new, old = store:FindFirstChild("ForestKit"), store:FindFirstChild("ForestKit_Old2")
assert(new and old and #old:GetChildren() == 36, "SwapCrowns2: run ImportCrowns2 first (ForestKit_Old2 should hold 36 models)")
local from, to = if BACK then new else old, if BACK then old else new
local V3 = Vector3.new

-- which model of the kit a tree is: by the mesh of its blossom, its tint by the number behind the name of its SurfaceAppearance
local kind = {}
for _, m in old:GetChildren() do
	local base = m.Name:gsub("_T%d$", "")
	kind[(if BACK then new:FindFirstChild(m.Name) else m).Blossom.MeshId] = base
end
local function source(m)
	local b = m:FindFirstChild("Blossom")
	local base = b and b:IsA("MeshPart") and kind[b.MeshId]
	if not base then
		return nil
	end
	local s = b:FindFirstChildOfClass("SurfaceAppearance")
	local tint = s and s.Name:match("_T(%d)$") or "2"
	return from:FindFirstChild(base .. "_T" .. tint), to:FindFirstChild(base .. "_T" .. tint)
end
local function widen(m, k) -- k times as wide, as high as before, round the foot (as in BuildForest)
	local foot = m:GetPivot()
	local h = if BACK then 1 else 1 + (k - 1) * 0.45 -- the crown grows upwards, from the top of the trunk: there its stem begins, from lower down it came off the trunk
	local base = m.Trunk.Position.Y + m.Trunk.Size.Y / 2 - foot.Y
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") then
			local at = foot:ToObjectSpace(p.CFrame)
			local function by(axis)
				return if math.abs(at:VectorToWorldSpace(axis).Y) > 0.7 then (if p.Name == "Trunk" then 1 else h) else k
			end
			p.Size = V3(p.Size.X * by(V3(1, 0, 0)), p.Size.Y * by(V3(0, 1, 0)), p.Size.Z * by(V3(0, 0, 1)))
			p.CFrame = foot * (CFrame.new(at.X * k, if p.Name == "Trunk" then at.Y else base + (at.Y - base) * h, at.Z * k) * at.Rotation)
		end
	end
end
local wide = {} -- [source name, k] = the widened model, made once
local function change(m)
	local a, b = source(m)
	if not a then
		return nil
	end
	local size = m:GetScale() / a:GetScale()
	local k = 1 -- how much this tree was widened when it was planted
	do
		local p, q = m.Blossom.Size, a.Blossom.Size * size
		k = math.max(p.X / q.X, p.Y / q.Y, p.Z / q.Z)
		k = math.floor(k * 50 + 0.5) / 50
	end
	local key = b.Name .. k
	if not wide[key] then
		wide[key] = b:Clone()
		if k > 1.01 then
			widen(wide[key], k)
		end
	end
	local c = wide[key]:Clone()
	c.Name = m.Name
	c:ScaleTo(b:GetScale() * size)
	c:PivotTo(m:GetPivot())
	for name, value in m:GetAttributes() do
		c:SetAttribute(name, value)
	end
	for _, t in m:GetTags() do
		CS:AddTag(c, t)
	end
	for _, p in m:GetChildren() do
		local q = p:IsA("MeshPart") and c:FindFirstChild(p.Name)
		if q then
			q.CastShadow, q.CanCollide, q.CanQuery, q.Transparency = p.CastShadow, p.CanCollide, p.CanQuery, p.Transparency
			for name, value in p:GetAttributes() do
				q:SetAttribute(name, value)
			end
			for _, t in p:GetTags() do
				CS:AddTag(q, t)
			end
		else
			p.Parent = c -- petals on the ground and the like move over
		end
	end
	local home = m.Parent
	m:Destroy()
	c.Parent = home
	return c
end

local count, near = 0, {}
local places = { workspace.City }
for _, f in store:GetChildren() do
	if f.Name:match("_Removed$") then
		table.insert(places, f) -- trees that were put aside, so that they fit if they come back
	end
end
for _, root in places do
	local list = {}
	for _, m in root:GetDescendants() do
		if m:IsA("Model") and m:FindFirstChild("Blossom") then
			table.insert(list, m)
		end
	end
	for i, m in list do
		local c = change(m)
		CS:AddTag((c or m).Blossom, "SakuraBlossom")
		if c then
			count += 1
			if c.Name == "Near" and c:IsDescendantOf(workspace) then
				table.insert(near, c)
			end
		end
		if i % 60 == 0 then
			task.wait()
		end
	end
end

-- Lanes: nothing lower than 14 over the coloured roads. Turns a tree on its foot until it is so (as in BuildLakeForest)
local CLEAR, turned, low = 14, 0, {}
local lanes = {}
for _, p in CS:GetTagged("MapV2Road") do
	if p:GetAttribute("ForestColor") and p:IsDescendantOf(workspace) then
		table.insert(lanes, p)
	end
end
for _, p in workspace.City:GetDescendants() do
	if p.Name == "CirclePad" or p.Name == "RoadTar" then
		table.insert(lanes, p)
	end
end
local onLane = RaycastParams.new()
onLane.FilterType, onLane.FilterDescendantsInstances = Enum.RaycastFilterType.Include, lanes
local points = {} -- [mesh] = low points of a part, as shares of its size
local function lows(p)
	if not points[p.MeshId] then
		local mesh = game:GetService("AssetService"):CreateEditableMeshAsync(p.MeshContent)
		local a, b, all = V3(1, 1, 1) * 1e9, V3(1, 1, 1) * -1e9, {}
		for _, v in mesh:GetVertices() do
			local q = mesh:GetPosition(v)
			table.insert(all, q)
			a, b = a:Min(q), b:Max(q)
		end
		mesh:Destroy()
		local list = {}
		for i = 1, #all, 3 do
			list[#list + 1] = (all[i] - (a + b) / 2) / (b - a)
		end
		points[p.MeshId] = list
	end
	return points[p.MeshId]
end
local up = Vector3.yAxis
local function clearance(m)
	local worst, foot = 99, m:GetPivot().Position
	for _, n in { "Branches", "Blossom" } do
		local p = m[n]
		for _, q in lows(p) do
			local w = p.CFrame * (q * p.Size)
			if w.Y - foot.Y < 26 and w.Y - foot.Y > -4 then
				local hit = workspace:Raycast(w + up * 0.2, V3(0, -24, 0), onLane)
				local d = hit and w.Y - hit.Position.Y or 99
				if d < worst and d < CLEAR then
					local lane = true -- not only the edge of the road: asphalt 8 further on every side
					for a = 0, 7 do
						lane = lane and workspace:Raycast(hit.Position + V3(math.cos(a * math.pi / 4) * 8, 3, math.sin(a * math.pi / 4) * 8), V3(0, -7, 0), onLane) ~= nil
					end
					if lane then
						worst = d
					end
				end
			end
		end
	end
	return worst
end
for i, m in if BACK then {} else near do
	local c = clearance(m)
	if c < CLEAR then
		local at, best, most = m:GetPivot(), 0, c
		for t = 1, 11 do
			m:PivotTo(at * CFrame.Angles(0, t * math.pi / 6, 0))
			local d = clearance(m)
			if d > most then
				best, most = t, d
			end
			if most >= CLEAR then
				break
			end
		end
		local turn = CFrame.Angles(0, best * math.pi / 6, 0)
		m:PivotTo(at * turn)
		local far = m.Parent:FindFirstChild("Far")
		if far then
			far:PivotTo(far:GetPivot() * turn)
		end
		local petals = m:FindFirstChild("PetalLitter") -- lies on the ground where it lay
		if petals and best > 0 then
			petals.CFrame = at * turn:Inverse() * at:Inverse() * petals.CFrame
		end
		turned += if best > 0 then 1 else 0
		if most < CLEAR then
			table.insert(low, ("(%d, %d) %.1f"):format(at.X, at.Z, most))
		end
	end
	if i % 10 == 0 then
		task.wait()
	end
end
local msg = ("SwapCrowns%s: %d trees exchanged, %d of them in full detail beside a road; %d turned for the lanes, still lower than 14: %d %s"):format(if BACK then " (back)" else "", count, #near, turned, #low, table.concat(low, " ", 1, math.min(#low, 25)))
print(msg)
return msg
