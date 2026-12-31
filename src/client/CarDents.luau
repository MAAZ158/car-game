-- Dents in the body of the car you drive, on this screen only (owner, 2026-12-31: "Procedural Vehicle Deformation").
-- One field moves paint, trim, doors and lamps alike, so nothing floats: strongest at the point of the hit, inwards, with
-- some crumple. The big meshes become EditableMeshes and really bend. That needs meshes the place's owner owns and, online,
-- "Allow Mesh / Image APIs" in the experience settings; without it (pcall) and for all small parts, parts shift and tilt
-- a little instead. Looks only: collision boxes, speed and handling stay as they are. A new car comes without dents.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarDents = {}

-- [TUNE] MESHES: most bent meshes at once (Roblox allows about 8 per player). Studs.
local MESHES, DEEPEST, RESET_MOST = 6, 1.5, 2500

type Bent = { part: MeshPart, mesh: any, ids: { number }, home: { Vector3 }, now: { Vector3 }, center: Vector3, scale: Vector3 }
type State = { model: Model, primary: BasePart, bent: { [BasePart]: Bent }, loose: { [BasePart]: { weld: Weld, home: CFrame, moved: Vector3 } }, marks: { Instance } }
local state: State? = nil

local function clear()
	local s = state
	state = nil
	if not s then
		return
	end
	for _, b in s.bent do
		-- A car still standing gets its own mesh back from the template: bent meshes are few (MESHES), the next car needs them
		local template = ReplicatedStorage:FindFirstChild("CarModels") and ReplicatedStorage.CarModels:FindFirstChild(s.model:GetAttribute("CarId") or s.model.Name)
		local own = template and template:FindFirstChild("Body") and template.Body:FindFirstChild(b.part.Name)
		if b.part:IsDescendantOf(workspace) and own then
			pcall(function()
				local size = b.part.Size
				b.part:ApplyMesh(own)
				b.part.Size = size
			end)
		end
		if own or not b.part:IsDescendantOf(workspace) then
			pcall(b.mesh.Destroy, b.mesh)
		end
	end
	for _, m in s.marks do
		m:Destroy()
	end
end

local function bodyParts(model: Model): { BasePart }
	local out = {}
	local body = model:FindFirstChild("Body")
	for _, p in body and body:GetDescendants() or {} do
		if p:IsA("BasePart") and p.Transparency < 1 and p.Name ~= "Underglow" then
			table.insert(out, p)
		end
	end
	table.sort(out, function(a, b)
		return a.Size.X * a.Size.Y * a.Size.Z > b.Size.X * b.Size.Y * b.Size.Z
	end)
	return out
end

local function prepare(part: MeshPart): Bent?
	local ok, mesh = pcall(function()
		return AssetService:CreateEditableMeshAsync((part :: any).MeshContent, { FixedSize = true })
	end)
	if not ok or not mesh then
		return nil
	end
	local ids = mesh:GetVertices()
	local home = table.create(#ids)
	local low, high = Vector3.one * math.huge, -Vector3.one * math.huge
	for i, id in ids do
		local p = mesh:GetPosition(id)
		home[i] = p
		low, high = low:Min(p), high:Max(p)
		if i % 3000 == 0 then
			task.wait()
		end
	end
	local size = part.Size
	local extent = (high - low):Max(Vector3.one * 1e-4)
	local shown
	ok, shown = pcall(function()
		return AssetService:CreateMeshPartAsync(Content.fromObject(mesh), { CollisionFidelity = Enum.CollisionFidelity.Box })
	end)
	if not ok or not shown or not part:IsDescendantOf(workspace) then
		mesh:Destroy()
		return nil
	end
	ok = pcall(function()
		part:ApplyMesh(shown)
		part.Size = size
	end)
	shown:Destroy()
	if not ok then
		mesh:Destroy()
		return nil
	end
	return { part = part, mesh = mesh, ids = ids, home = home, now = table.clone(home), center = (low + high) / 2, scale = size / extent }
end

-- Get a car ready while it is being driven, not in the frame of the crash. low: no bent meshes.
function CarDents.Use(model: Model, low: boolean)
	if state and state.model == model then
		return
	end
	clear()
	local primary = model.PrimaryPart
	if not primary then
		return
	end
	local s: State = { model = model, primary = primary, bent = {}, loose = {}, marks = {} }
	state = s
	if low then
		return
	end
	task.spawn(function()
		task.wait(2) -- after the busy moment of getting in
		local count = 0
		for _, p in bodyParts(model) do
			if state ~= s or not model.Parent or count >= MESHES then
				return
			end
			if p:IsA("MeshPart") and p.Name ~= "Glass" and p.Size.Magnitude > 3 then
				local b = prepare(p)
				if not b then
					return -- no permission here: the parts shift instead
				end
				s.bent[p] = b
				count += 1
				task.wait(0.15)
			end
		end
	end)
end

-- Moves one small part by the field, keeping it fixed to the car
local function shift(s: State, p: BasePart, move: Vector3, tilt: Vector3)
	local l = s.loose[p]
	if not l then
		for _, j in p:GetJoints() do
			if j:IsA("JointInstance") or j:IsA("WeldConstraint") then
				(j :: any).Enabled = false
			end
		end
		local weld = Instance.new("Weld")
		weld.Name = "DentWeld"
		local home = s.primary.CFrame:ToObjectSpace(p.CFrame)
		weld.Part0, weld.Part1, weld.C0 = s.primary, p, home
		weld.Parent = p
		l = { weld = weld, home = home, moved = Vector3.zero }
		s.loose[p] = l
	end
	local moved = l.moved + move
	if moved.Magnitude > DEEPEST * 0.7 then
		moved = moved.Unit * DEEPEST * 0.7
	end
	l.moved = moved
	l.weld.C0 = CFrame.new(moved) * l.weld.C0.Rotation * CFrame.Angles(tilt.X, tilt.Y, tilt.Z) + l.home.Position
end

-- at, inward: in the car's space (PrimaryPart); strength 0..1
function CarDents.Hit(model: Model, at: Vector3, inward: Vector3, strength: number)
	local s = state
	if not s or s.model ~= model or not s.primary.Parent then
		return
	end
	local depth, radius = 0.15 + 1.05 * strength, 2 + 3 * strength
	local seed = math.random() * 100
	local function field(p: Vector3): Vector3?
		local d = p - at
		d = Vector3.new(d.X, d.Y * 0.8, d.Z)
		local r = d.Magnitude / radius
		if r >= 1 then
			return nil
		end
		local f = (1 - r * r) ^ 2
		local wave = math.noise(p.X * 1.3 + seed, p.Y * 1.3, p.Z * 1.3)
		local side = Vector3.new(math.noise(p.Y * 1.7, p.Z * 1.7, seed), math.noise(p.Z * 1.7, p.X * 1.7, seed), math.noise(p.X * 1.7, p.Y * 1.7, seed))
		return inward * depth * f * (1 + 0.7 * wave) + side * depth * 0.45 * f
	end
	for part, b in s.bent do
		if not part.Parent then
			s.bent[part] = nil
			continue
		end
		local frame = s.primary.CFrame:ToObjectSpace(part.CFrame)
		local back = frame:Inverse().Rotation
		local touched = {}
		for i, home in b.home do
			local place = frame * ((b.now[i] - b.center) * b.scale)
			local move = field(place)
			if move then
				local total = (b.now[i] - home) * b.scale + back * move
				if total.Magnitude > DEEPEST then
					total = total.Unit * DEEPEST
				end
				b.now[i] = home + total / b.scale
				b.mesh:SetPosition(b.ids[i], b.now[i])
				table.insert(touched, b.ids[i])
			end
		end
		-- New shading where it bent, else a dent hardly shows
		if #touched <= RESET_MOST then
			pcall(function()
				local done = {}
				for _, id in touched do
					for _, face in b.mesh:GetFacesWithAttribute(id) do
						if not done[face] then
							done[face] = true
							for _, n in b.mesh:GetFaceNormals(face) do
								b.mesh:ResetNormal(n)
							end
						end
					end
				end
			end)
		end
	end
	for _, p in bodyParts(model) do
		if not s.bent[p] and p.Name ~= "Body_Paint" and p.Name ~= "Trim_Black" and p.Name ~= "Glass" then
			local move = field(s.primary.CFrame:PointToObjectSpace(p.Position))
			if move then
				local t = strength * 0.09
				shift(s, p, move * (if next(s.bent) then 1 else 0.35), Vector3.new((math.random() - 0.5) * t, (math.random() - 0.5) * t, (math.random() - 0.5) * t))
			end
		end
	end
end

-- Where the skin of the car is now, for a scratch: position and outward direction in the car's space
function CarDents.Surface(model: Model, at: Vector3): (Vector3?, Vector3?)
	local s = state
	if not s or s.model ~= model then
		return nil, nil
	end
	for part, b in s.bent do
		if part.Name == "Body_Paint" then
			local frame = s.primary.CFrame:ToObjectSpace(part.CFrame)
			local ok, face, point = pcall(b.mesh.FindClosestPointOnSurface, b.mesh, (frame:Inverse() * at) / b.scale + b.center)
			if ok and face and point then
				local v = b.mesh:GetFaceVertices(face)
				local p1, p2, p3 = b.mesh:GetPosition(v[1]) * b.scale, b.mesh:GetPosition(v[2]) * b.scale, b.mesh:GetPosition(v[3]) * b.scale
				local n = (p2 - p1):Cross(p3 - p1)
				if n.Magnitude > 1e-6 then
					return frame * ((point - b.center) * b.scale), frame.Rotation * n.Unit
				end
			end
		end
	end
	return nil, nil
end

function CarDents.Mark(mark: Instance)
	if state then
		table.insert(state.marks, mark)
		if #state.marks > 8 then
			table.remove(state.marks, 1):Destroy()
		end
	end
end

-- For tests: is the car bent for real, and how many meshes
function CarDents._State(): (boolean, number)
	local n = 0
	for _ in state and state.bent or {} do
		n += 1
	end
	return n > 0, n
end

return CarDents
