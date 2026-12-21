-- Mini map data (PHASE5_PLAN.md section 7). Clients only stream ~2,048 studs of the city, so the server packs the
-- road shapes and dealership plots into JSON, split into StringValue chunks (Folder ReplicatedStorage.MapData,
-- children "1".."n", attribute Count; sent once on join), and
-- sends every player's position as a packed PlayerDots buffer at Config.Map.DotRate Hz.
-- MapData: { b = { minX, minZ, maxX, maxZ }, r = { { x, z, w, l, rot, kind } }, p = { { plotId, x, z, rot } } }
--   rot is the GUI rotation in degrees (screen x = world X, screen y = world Z: north-up with -Z as north).
--   kind: 0 street, 1 highway / expressway, 2 touge, 3 lot / runway.
-- PlayerDots: per player u8 MapIndex (player attribute), i16 x, i16 z (one-stud steps).
local CollectionService = game:GetService("CollectionService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local MapService = {}

local CHUNK = 190000 -- characters per MapData StringValue (Roblox limit 200,000)

local KIND = { highway = 1, Deck = 1, Ramp = 1, TougeRoad = 2, ParkingLot = 3, runway = 3 }
-- Pieces of one road (same folder, RoadId or name, width and kind) that run on in a straight line are sent as one piece: each next
-- piece within MERGE_DEG of the way, its ends within MERGE_GAP of the last end along it, every joint within MERGE_OFF of the new line.
local MERGE_DEG, MERGE_OFF, MERGE_GAP = 2, 1, 6 -- the map's road slabs lap by up to 4 at a joint

local function round(n: number): number
	return math.floor(n + 0.5)
end

-- GUI rotation of a part's X axis on the north-up map.
local function guiRotation(cf: CFrame): number
	local r = cf.RightVector
	return round(math.deg(math.atan2(r.Z, r.X))) % 180
end

local function build(city: Instance?): string
	local roads = {}
	local minX, minZ, maxX, maxZ = math.huge, math.huge, -math.huge, -math.huge
	local function add(part: BasePart)
		local rot = guiRotation(part.CFrame)
		local w, l = part.Size.X, part.Size.Z
		if rot == 90 then -- store axis-aligned pieces unrotated
			rot, w, l = 0, l, w
		end
		local p = part.Position
		table.insert(roads, { round(p.X), round(p.Z), round(w), round(l), rot, KIND[part.Name] or 0 })
		local reach = math.max(w, l) / 2
		minX, maxX = math.min(minX, p.X - reach), math.max(maxX, p.X + reach)
		minZ, maxZ = math.min(minZ, p.Z - reach), math.max(maxZ, p.Z + reach)
	end
	local function addLine(a: Vector3, b: Vector3, w: number, kind: number) -- a merged piece from a to b (flat)
		local d = (b - a).Unit
		local rot, l = round(math.deg(math.atan2(d.X, -d.Z))) % 180, (b - a).Magnitude
		if rot == 90 then
			rot, w, l = 0, l, w
		end
		local p = (a + b) / 2
		table.insert(roads, { round(p.X), round(p.Z), round(w), round(l), rot, kind })
		local reach = math.max(w, l) / 2
		minX, maxX = math.min(minX, p.X - reach), math.max(maxX, p.X + reach)
		minZ, maxZ = math.min(minZ, p.Z - reach), math.max(maxZ, p.Z + reach)
	end
	local groups: { [string]: { any } } = {}
	for _, folder in { "Roads", "Expressway", "Touge" } do
		local f = city and city:FindFirstChild(folder)
		for _, part in f and f:GetChildren() or {} do
			if part:IsA("BasePart") and (folder == "Roads" or KIND[part.Name]) then
				local look = part.CFrame.LookVector
				local d = Vector3.new(look.X, 0, look.Z)
				if d.Magnitude < 0.7 then -- stands on end: as it is
					add(part)
					continue
				end
				d = d.Unit * part.Size.Z / 2
				local p = Vector3.new(part.Position.X, 0, part.Position.Z)
				local kind = KIND[part.Name] or 0
				local key = ("%s|%s|%d|%d"):format(folder, tostring(part:GetAttribute("RoadId") or part.Name), round(part.Size.X), kind)
				groups[key] = groups[key] or {}
				table.insert(groups[key], { part = part, a = p - d, b = p + d, w = part.Size.X, kind = kind })
			end
		end
	end
	local COS = math.cos(math.rad(MERGE_DEG))
	for _, list in groups do
		local hash: { [string]: { number } } = {}
		for i, s in list do
			for _, e in { s.a, s.b } do
				local k = math.floor(e.X / 8) .. "," .. math.floor(e.Z / 8)
				hash[k] = hash[k] or {}
				table.insert(hash[k], i)
			end
		end
		local used = {}
		for i, s in list do
			if used[i] then
				continue
			end
			used[i] = true
			local A, B, joints, n = s.a, s.b, {}, 1
			for _, forward in { true, false } do
				while true do
					local tip, from = if forward then B else A, if forward then A else B
					local dir = (tip - from).Unit
					local found, near, far
					local cx, cz = math.floor(tip.X / 8), math.floor(tip.Z / 8)
					for dx = -1, 1 do
						for dz = -1, 1 do
							for _, j in hash[cx + dx .. "," .. cz + dz] or {} do
								local o = list[j]
								if used[j] or found then
									continue
								end
								local n0, f0 = o.a, o.b
								if (o.b - tip).Magnitude < (o.a - tip).Magnitude then
									n0, f0 = o.b, o.a
								end
								local along = (n0 - tip):Dot(dir)
								if (f0 - n0).Unit:Dot(dir) > COS and along > -MERGE_GAP and along < 1.5 and (f0 - tip):Dot(dir) > 0.5 then
									local u, ok = (f0 - from).Unit, true
									for _, q in { tip, n0, table.unpack(joints) } do
										local v = q - from
										ok = ok and (v - u * v:Dot(u)).Magnitude <= MERGE_OFF
									end
									if ok then
										found, near, far = j, n0, f0
									end
								end
							end
						end
					end
					if not found then
						break
					end
					used[found] = true
					table.insert(joints, tip)
					table.insert(joints, near)
					if forward then
						B = far
					else
						A = far
					end
					n += 1
				end
			end
			if n == 1 then
				add(s.part)
			else
				addLine(A, B, s.w, s.kind)
			end
		end
	end
	local plots = {}
	for _, marker in CollectionService:GetTagged("DealershipPlot") do
		if marker:IsA("BasePart") then
			local p = marker.Position
			table.insert(plots, { marker:GetAttribute("PlotId"), round(p.X), round(p.Z), guiRotation(marker.CFrame) })
		end
	end
	if #roads == 0 then
		warn("[MapService] workspace.City has no roads: the mini map will be empty")
		minX, minZ, maxX, maxZ = -100, -100, 100, 100
	end
	return HttpService:JSONEncode({ b = { round(minX), round(minZ), round(maxX), round(maxZ) }, r = roads, p = plots })
end

-- MapIndex 1-255 per player, reused after they leave.
local used: { [number]: boolean } = {}
local function onPlayerAdded(player: Player)
	for i = 1, 255 do
		if not used[i] then
			used[i] = true
			player:SetAttribute("MapIndex", i)
			return
		end
	end
end

local function onPlayerRemoving(player: Player)
	local i = player:GetAttribute("MapIndex")
	if i then
		used[i] = nil
	end
end

local function sendDots()
	local list = Players:GetPlayers()
	local buf = buffer.create(#list * 5)
	local n = 0
	for _, p in list do
		local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local index = p:GetAttribute("MapIndex")
		if root and index then
			buffer.writeu8(buf, n * 5, index)
			buffer.writei16(buf, n * 5 + 1, math.clamp(round(root.Position.X), -32768, 32767))
			buffer.writei16(buf, n * 5 + 3, math.clamp(round(root.Position.Z), -32768, 32767))
			n += 1
		end
	end
	if n < #list then
		local trimmed = buffer.create(n * 5)
		buffer.copy(trimmed, 0, buf, 0, n * 5)
		buf = trimmed
	end
	Remotes.PlayerDots:FireAllClients(buf)
end

function MapService.Init()
	local t = os.clock()
	-- MapData is a Folder of StringValues "1".."n" (each <= CHUNK characters; a StringValue holds at most 200,000).
	-- The Count attribute is set last, so a client that sees Count knows every chunk exists.
	local json = build(workspace:FindFirstChild("City"))
	assert(not json:find("[\128-\255]"), "[MapService] MapData must be ASCII to split by bytes")
	local folder = Instance.new("Folder")
	folder.Name = "MapData"
	local n = 0
	for i = 1, #json, CHUNK do
		n += 1
		local part = Instance.new("StringValue")
		part.Name = tostring(n)
		part.Value = json:sub(i, i + CHUNK - 1)
		part.Parent = folder
	end
	folder:SetAttribute("Count", n)
	folder.Parent = ReplicatedStorage
	print(("[MapService] MapData %d bytes in %d chunk(s), built in %.1f ms"):format(#json, n, (os.clock() - t) * 1000))
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, p in Players:GetPlayers() do
		onPlayerAdded(p)
	end
end

function MapService.Start()
	while true do
		task.wait(1 / Config.Map.DotRate)
		sendDots()
	end
end

return MapService
