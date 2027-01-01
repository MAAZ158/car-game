-- Mini map (PHASE5_PLAN.md section 7): north-up (-Z is up), roads / expressway / touge / dealership plots from
-- ReplicatedStorage.MapData (MapService), every player as a dot (live position when streamed in, else the server's
-- PlayerDots), you as an arrow, and chase markers + zone circle from ChaseController (only chases the server sends
-- you: participants and players in the zone), Hot contract job cars and your next contract checkpoint. A rounded square (a CanvasGroup's circular clip fell back to no clipping
-- on Studio test clients; a Frame's ClipsDescendants always clips). PC: 220 px bottom-left, M opens the big map (drag to pan, wheel to
-- zoom). Phone / tablet: 140 px top-left, tap opens the big map, X closes it. The big map can hide the mini map.
-- One waypoint at a time (SetWaypoint, from SORA): a marker on both maps, a world marker with the distance, and a chip
-- by the mini map (tap / click to clear). It clears itself within WAYPOINT_DONE studs.
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local Settings = require(script.Parent.Parent.Settings)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ChaseController = require(script.Parent.ChaseController)
local ContractController = require(script.Parent.ContractController)
local Menus = require(script.Parent.Parent.Menus)

local player = Players.LocalPlayer
local MapController = {}
MapController.StepMs = 0 -- last frame's update cost, for the performance check in playtests

local SPP = Config.Map.StudsPerPixel
local ROAD_COLOR = { [0] = Color3.fromRGB(78, 76, 96), Color3.fromRGB(135, 130, 160), Color3.fromRGB(170, 120, 70),
	Color3.fromRGB(58, 56, 72) }
local GROUND = Color3.fromRGB(22, 20, 32)
local BUILD_PER_FRAME = 150 -- road frames created per frame at join

local SIZE = Config.Map.SizePC

local data
local minX, minZ = 0, 0
local gui: ScreenGui
local mini: Frame
local clip: Frame
local big: Frame
local view: Frame
local canvas: Frame
local scale: UIScale
local dynamic: Frame
local arrow: TextLabel
local hideButton: TextButton
local bigOpen = false
local miniHidden = false
local zoom, pan = 1, Vector2.zero
local dots: { [number]: { frame: Frame, pos: Vector2?, target: Vector2? } } = {} -- by MapIndex
local markers: { Frame } = {}
local WAYPOINT_DONE = 25 -- studs (flat) from the waypoint that count as arrived
local waypoint: { pos: Vector3, label: string, part: BasePart, text: TextLabel }? = nil
local chip: TextButton

local function toCanvas(x: number, z: number): Vector2
	return Vector2.new((x - minX) / SPP, (z - minZ) / SPP)
end

local function box(parent: Instance, color: Color3, round: boolean?): Frame
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = color
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Parent = parent
	if round then
		Instance.new("UICorner", f).CornerRadius = UDim.new(1, 0)
	end
	return f
end

local function button(parent: Instance, text: string, size: UDim2, pos: UDim2): TextButton
	local b = Instance.new("TextButton")
	b.Size, b.Position = size, pos
	b.BackgroundColor3 = Color3.fromRGB(45, 40, 65)
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	return b
end

local function buildGui()
	gui = Instance.new("ScreenGui")
	gui.Name = "MiniMap"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 5

	mini = Instance.new("Frame")
	mini.Name = "Mini"
	mini.BackgroundTransparency = 1
	mini.Parent = gui
	clip = Instance.new("Frame")
	clip.Name = "Clip"
	clip.Size = UDim2.fromScale(1, 1)
	clip.BackgroundColor3 = GROUND
	clip.ClipsDescendants = true
	clip.Parent = mini
	Instance.new("UICorner", clip).CornerRadius = UDim.new(0, 10)
	local ring = Instance.new("UIStroke")
	ring.Thickness = 3
	ring.Color = Color3.fromRGB(200, 190, 255)
	ring.Parent = clip
	local north = Instance.new("TextLabel")
	north.BackgroundTransparency = 1
	north.AnchorPoint = Vector2.new(0.5, 0)
	north.Position = UDim2.new(0.5, 0, 0, -2)
	north.Size = UDim2.fromOffset(16, 16)
	north.Text = "N"
	north.Font = Enum.Font.GothamBlack
	north.TextScaled = true
	north.TextColor3 = Color3.new(1, 1, 1)
	north.TextStrokeTransparency = 0.3
	north.ZIndex = 3
	north.Parent = mini
	local open = Instance.new("TextButton") -- tap / click the mini map: big map
	open.Name = "Open"
	open.BackgroundTransparency = 1
	open.Text = ""
	open.Size = UDim2.fromScale(1, 1)
	open.ZIndex = 4
	open.Parent = mini
	open.Activated:Connect(function()
		MapController.SetBig(true)
	end)

	big = Instance.new("Frame")
	big.Name = "Big"
	big.AnchorPoint = Vector2.new(0.5, 0.5)
	big.Position = UDim2.fromScale(0.5, 0.5)
	big.Size = UDim2.fromScale(0.92, 0.88)
	big.BackgroundColor3 = Color3.fromRGB(10, 8, 18)
	big.Visible = false
	big.Parent = gui
	Instance.new("UICorner", big).CornerRadius = UDim.new(0, 12)
	view = Instance.new("Frame")
	view.Name = "View"
	view.Position = UDim2.fromOffset(8, 8)
	view.Size = UDim2.new(1, -16, 1, -16)
	view.BackgroundColor3 = GROUND
	view.ClipsDescendants = true
	view.Active = true
	view.Parent = big
	local close = button(big, "X", UDim2.fromOffset(48, 48), UDim2.new(1, -56, 0, 8))
	close.ZIndex = 5
	close.Activated:Connect(function()
		MapController.SetBig(false)
	end)
	local plus = button(big, "+", UDim2.fromOffset(48, 48), UDim2.new(1, -56, 0, 64))
	plus.ZIndex = 5
	local minus = button(big, "-", UDim2.fromOffset(48, 48), UDim2.new(1, -56, 0, 120))
	minus.ZIndex = 5
	hideButton = button(big, "", UDim2.fromOffset(170, 40), UDim2.new(0, 16, 1, -56))
	hideButton.ZIndex = 5
	local function hideText()
		hideButton.Text = if miniHidden then "Mini map: OFF" else "Mini map: ON"
	end
	hideText()
	hideButton.Activated:Connect(function()
		Settings.Set("MiniMap", miniHidden) -- the SORA setting; OnChanged below updates the button
	end)
	Settings.OnChanged(function(s)
		miniHidden = not s.MiniMap
		hideText()
	end)

	local function zoomBy(factor: number, at: Vector2?)
		local centre = at or view.AbsolutePosition + view.AbsoluteSize / 2
		local local_ = centre - view.AbsolutePosition
		local new = math.clamp(zoom * factor, 0.25, 3)
		pan = local_ - (local_ - pan) * (new / zoom) -- keep the point under the cursor still
		zoom = new
	end
	plus.Activated:Connect(function()
		zoomBy(1.4)
	end)
	minus.Activated:Connect(function()
		zoomBy(1 / 1.4)
	end)
	local dragging: InputObject? = nil
	local last = Vector2.zero
	view.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = input
			last = Vector2.new(input.Position.X, input.Position.Y)
		end
	end)
	view.InputChanged:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseWheel then
			zoomBy(if input.Position.Z > 0 then 1.15 else 1 / 1.15, Vector2.new(input.Position.X, input.Position.Y))
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if dragging and (input == dragging or input.UserInputType == Enum.UserInputType.MouseMovement) then
			local p = Vector2.new(input.Position.X, input.Position.Y)
			pan += p - last
			last = p
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if dragging and (input == dragging or input.UserInputType == Enum.UserInputType.MouseButton1) then
			dragging = nil
		end
	end)

	chip = button(gui, "", UDim2.fromOffset(220, 30), UDim2.new())
	chip.Name = "Waypoint"
	chip.BackgroundColor3 = Color3.fromRGB(120, 40, 150)
	chip.Visible = false
	chip.Activated:Connect(function()
		MapController.SetWaypoint(nil)
	end)

	canvas = Instance.new("Frame")
	canvas.Name = "Canvas"
	canvas.BackgroundTransparency = 1
	canvas.Parent = clip
	scale = Instance.new("UIScale")
	scale.Parent = canvas
	gui.Parent = player:WaitForChild("PlayerGui")
end

-- Phone / tablet (touch, no keyboard): small, top-left. PC: bottom-left. Re-run when the input type changes.
local function layout()
	local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	SIZE = Settings.MapSize()
	mini.Size = UDim2.fromOffset(SIZE, SIZE)
	mini.AnchorPoint = if touch then Vector2.zero else Vector2.new(0, 1)
	mini.Position = if touch then UDim2.fromOffset(8, 8) else UDim2.new(0, 12, 1, -12)
	chip.Size = UDim2.fromOffset(if touch then 260 else 340, if touch then 26 else 30)
	chip.AnchorPoint = mini.AnchorPoint
	chip.Position = if touch then UDim2.fromOffset(8, 8 + SIZE + 6) else UDim2.new(0, 12, 1, -(12 + SIZE + 6))
end

-- pos nil clears it. label: what it points at ("Home", "Bolt Mini · $1,200").
function MapController.SetWaypoint(pos: Vector3?, label: string?)
	if waypoint then
		waypoint.part:Destroy()
		waypoint = nil
	end
	chip.Visible = pos ~= nil
	if not pos then
		return
	end
	local part = Instance.new("Part") -- client-only anchor for the world marker
	part.Name = "SoraWaypoint"
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Transparency = 1
	part.Size = Vector3.one
	part.Position = pos + Vector3.new(0, 6, 0)
	local board = Instance.new("BillboardGui")
	board.AlwaysOnTop = true
	board.Size = UDim2.fromOffset(180, 44)
	board.LightInfluence = 0
	board.Parent = part
	local text = Instance.new("TextLabel")
	text.Size = UDim2.fromScale(1, 1)
	text.BackgroundTransparency = 1
	text.TextColor3 = Color3.fromRGB(240, 150, 255)
	text.TextStrokeTransparency = 0.2
	text.Font = Enum.Font.GothamBold
	text.TextScaled = true
	text.Parent = board
	part.Parent = workspace
	waypoint = { pos = pos, label = label or "Waypoint", part = part, text = text }
end

-- Moving the canvas lays out every frame on it again: 5,500 road pieces cost about 6 ms per frame while driving. So the mini map keeps only the pieces
-- near the player on the canvas; the big map has them all.
local roadBits: { { frame: Frame, home: Instance, pos: Vector2, reach: number } } = {}
local shownAt: Vector2?
local shownCount, shownSize = 0, 0
local function showRoads(me: Vector2?)
	if #roadBits == shownCount and SIZE == shownSize and (if me and shownAt then (me - shownAt).Magnitude < 30 else me == shownAt) then
		return
	end
	shownAt, shownCount, shownSize = me, #roadBits, SIZE
	for _, b in roadBits do
		local parent = if not me or (b.pos - me).Magnitude < SIZE * 0.75 + 40 + b.reach then b.home else nil
		if b.frame.Parent ~= parent then
			b.frame.Parent = parent
		end
	end
end

-- Roads and plots, BUILD_PER_FRAME frames per frame so joining doesn't hitch.
local function buildCanvas()
	local b = data.b
	minX, minZ = b[1], b[2]
	canvas.Size = UDim2.fromOffset((b[3] - b[1]) / SPP, (b[4] - b[2]) / SPP)
	local roads = Instance.new("Folder")
	roads.Name = "Roads"
	roads.Parent = canvas
	local layers = {} -- one per colour, so that the drawing order stays the same when a piece comes back
	for _, kind in { 3, 0, 1, 2 } do -- tunnels lowest, expressway and mountain roads on top
		layers[kind] = Instance.new("Folder")
		layers[kind].Name, layers[kind].Parent = tostring(kind), roads
	end
	for i, r in data.r do
		local home = layers[r[6]] or layers[0]
		local f = box(home, ROAD_COLOR[r[6]] or ROAD_COLOR[0])
		local p = toCanvas(r[1], r[2])
		f.Position = UDim2.fromOffset(p.X, p.Y)
		f.Size = UDim2.fromOffset(math.max(r[3] / SPP, 1.5), math.max(r[4] / SPP, 1.5))
		f.Rotation = r[5]
		table.insert(roadBits, { frame = f, home = home, pos = Vector2.new(p.X, p.Y), reach = math.max(r[3], r[4]) / SPP })
		if i % BUILD_PER_FRAME == 0 then
			task.wait()
		end
	end
	local mine = player:GetAttribute("PlotId")
	local plots = Instance.new("Folder")
	plots.Name = "Plots"
	plots.Parent = canvas
	for _, d in data.p do
		local f = box(plots, if d[1] == mine then Color3.fromRGB(255, 200, 40) else Color3.fromRGB(120, 80, 200))
		f.Name = tostring(d[1])
		local p = toCanvas(d[2], d[3])
		f.Position = UDim2.fromOffset(p.X, p.Y)
		f.Size = UDim2.fromOffset(110 / SPP, 120 / SPP)
		f.Rotation = d[4]
	end
	player:GetAttributeChangedSignal("PlotId"):Connect(function()
		local id = player:GetAttribute("PlotId")
		for _, f in plots:GetChildren() do
			(f :: Frame).BackgroundColor3 = if f.Name == tostring(id) then Color3.fromRGB(255, 200, 40)
				else Color3.fromRGB(120, 80, 200)
		end
	end)

	dynamic = Instance.new("Frame")
	dynamic.Name = "Dynamic"
	dynamic.BackgroundTransparency = 1
	dynamic.Size = UDim2.fromScale(1, 1)
	dynamic.ZIndex = 2
	dynamic.Parent = canvas
	arrow = Instance.new("TextLabel")
	arrow.Name = "You"
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.BackgroundTransparency = 1
	arrow.Text = "▲"
	arrow.Font = Enum.Font.GothamBlack
	arrow.TextScaled = true
	arrow.TextColor3 = Color3.fromRGB(80, 230, 255)
	arrow.TextStrokeTransparency = 0
	arrow.ZIndex = 4
	arrow.Parent = dynamic
end

local function onDots(buf)
	if typeof(buf) ~= "buffer" then
		return
	end
	local seen = {}
	for i = 0, buffer.len(buf) // 5 - 1 do
		local index = buffer.readu8(buf, i * 5)
		local target = toCanvas(buffer.readi16(buf, i * 5 + 1), buffer.readi16(buf, i * 5 + 3))
		seen[index] = true
		local d = dots[index]
		if not d then
			d = { frame = box(dynamic, Color3.new(1, 1, 1), true), pos = nil, target = nil }
			d.frame.ZIndex = 2
			dots[index] = d
		end
		d.target = target
	end
	for index, d in dots do
		if not seen[index] then
			d.frame:Destroy()
			dots[index] = nil
		end
	end
end

function MapController.SetBig(on: boolean)
	if on then
		Menus.Open("Map", function()
			MapController.SetBig(false)
		end)
	else
		Menus.Close("Map")
	end
	bigOpen = on
	big.Visible = on
	gui.DisplayOrder = if on then 15 else 5 -- the big map covers the HUD and alerts while it's open
	canvas.Parent = if on then view else clip
	if on then
		-- Fit the whole city, centred.
		local size = view.AbsoluteSize
		local c = canvas.Size
		zoom = math.min(size.X / c.X.Offset, size.Y / c.Y.Offset)
		pan = (size - Vector2.new(c.X.Offset, c.Y.Offset) * zoom) / 2
	end
end

local function marker(i: number, color: Color3, pos: Vector2, size: number, round: boolean): Frame
	local f = markers[i]
	if not f then
		f = box(dynamic, color, true)
		f.ZIndex = 3
		markers[i] = f
	end
	f.BackgroundColor3 = color
	f.BackgroundTransparency = if round then 0 else 1
	f.Position = UDim2.fromOffset(pos.X, pos.Y)
	f.Size = UDim2.fromOffset(size, size)
	f.Rotation = 0
	f.Visible = true
	local stroke = f:FindFirstChildOfClass("UIStroke")
	if not round and not stroke then
		stroke = Instance.new("UIStroke")
		stroke.Thickness = 2
		stroke.Parent = f
	end
	if stroke then
		stroke.Enabled = not round
		stroke.Color = color
	end
	return f
end

local function step(dt: number)
	local t0 = os.clock()
	local s = if bigOpen then zoom else 1
	local px = 1 / s -- marker sizes stay the same on screen at any zoom
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local me = root and toCanvas(root.Position.X, root.Position.Z)
	mini.Visible = not miniHidden and not bigOpen and not gui.Parent:FindFirstChild("ChaseCutscene")
	scale.Scale = s
	if bigOpen then
		canvas.Position = UDim2.fromOffset(pan.X, pan.Y)
		showRoads(nil)
	elseif me then
		canvas.Position = UDim2.fromOffset(SIZE / 2 - me.X, SIZE / 2 - me.Y)
		showRoads(Vector2.new(me.X, me.Y))
	end
	if me and root then
		local look = (workspace.CurrentCamera :: Camera).CFrame.LookVector
		arrow.Visible = true
		arrow.Position = UDim2.fromOffset(me.X, me.Y)
		arrow.Size = UDim2.fromOffset(16 * px, 16 * px)
		arrow.Rotation = math.deg(math.atan2(look.X, -look.Z))
	else
		arrow.Visible = false
	end

	-- Other players: live position when their character is streamed in, else the server dot, smoothed.
	local live = {}
	for _, p in Players:GetPlayers() do
		local index = p:GetAttribute("MapIndex")
		local r = p ~= player and p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if index and r then
			live[index] = toCanvas(r.Position.X, r.Position.Z)
		end
	end
	local myIndex = player:GetAttribute("MapIndex")
	local k = 1 - math.exp(-dt * 4)
	for index, d in dots do
		local target = live[index] or d.target
		d.frame.Visible = index ~= myIndex and target ~= nil
		if target then
			d.pos = if d.pos and not live[index] then d.pos:Lerp(target, k) else target
			d.frame.Position = UDim2.fromOffset(d.pos.X, d.pos.Y)
			d.frame.Size = UDim2.fromOffset(7 * px, 7 * px)
		end
	end

	-- Chases the server shows you: zone circle, the chased car (red, pulsing), chasers (orange), owner (blue).
	local n = 0
	local pulse = 11 + 3 * math.sin(os.clock() * 8)
	for _, c in ChaseController.Seen do
		local info = c.info
		local centre = c.centre and toCanvas(c.centre.X, c.centre.Z) or toCanvas(info.x, info.z)
		n += 1
		marker(n, Color3.fromRGB(230, 40, 50), centre, info.radius * 2 / SPP, false)
		n += 1
		marker(n, Color3.fromRGB(255, 40, 50), centre, pulse * px, true)
		for _, pos in info.chasers do
			n += 1
			marker(n, Color3.fromRGB(255, 150, 30), toCanvas(pos[1], pos[2]), 9 * px, true)
		end
		if info.owner then
			n += 1
			marker(n, Color3.fromRGB(60, 140, 255), toCanvas(info.owner[1], info.owner[2]), 9 * px, true)
		end
	end
	-- Hot contract job cars (yellow, pulsing; everyone sees them) and your next contract checkpoint (green square).
	for _, pos in ContractController.Hot do
		n += 1
		marker(n, Color3.fromRGB(255, 220, 40), toCanvas(pos[1], pos[2]), pulse * px, true)
	end
	local nextPoint = ContractController.Next
	if nextPoint then
		n += 1
		marker(n, Color3.fromRGB(80, 255, 140), toCanvas(nextPoint.X, nextPoint.Z), 14 * px, false)
	end
	-- The waypoint (SORA): magenta diamond, distance on the world marker and the chip; cleared on arrival.
	if waypoint then
		n += 1
		marker(n, Color3.fromRGB(240, 90, 255), toCanvas(waypoint.pos.X, waypoint.pos.Z), 13 * px, true).Rotation = 45
		local d = root and ((root.Position - waypoint.pos) * Vector3.new(1, 0, 1)).Magnitude
		if d and d <= WAYPOINT_DONE then
			MapController.SetWaypoint(nil)
		else
			local dist = if d then ("%d studs"):format(d) else ""
			waypoint.text.Text = ("📍 %s\n%s"):format(waypoint.label, dist)
			chip.Text = ("📍 %s · %s   X"):format(waypoint.label, dist)
		end
	end
	for i = n + 1, #markers do
		markers[i].Visible = false
	end
	MapController.StepMs = (os.clock() - t0) * 1000
end

function MapController.Start()
	buildGui()
	layout()
	UserInputService:GetPropertyChangedSignal("TouchEnabled"):Connect(layout)
	UserInputService:GetPropertyChangedSignal("KeyboardEnabled"):Connect(layout)
	Settings.OnChanged(layout)
	-- MapData is a Folder of StringValue chunks "1".."n" with a Count attribute (MapService); join them in order.
	local folder = ReplicatedStorage:WaitForChild("MapData")
	while folder:GetAttribute("Count") == nil do
		folder:GetAttributeChangedSignal("Count"):Wait()
	end
	local parts = {}
	for i = 1, folder:GetAttribute("Count") :: number do
		local chunk = folder:WaitForChild(tostring(i), 10) :: StringValue?
		if not chunk then
			warn(("[MapController] MapData chunk %d missing after 10 s"):format(i))
			return
		end
		parts[i] = chunk.Value
	end
	data = HttpService:JSONDecode(table.concat(parts))
	buildCanvas()
	Remotes.PlayerDots.OnClientEvent:Connect(onDots)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode[Config.Map.BigMapKey] then
			MapController.SetBig(not bigOpen)
		end
	end)
	RunService.RenderStepped:Connect(step)
end

return MapController
