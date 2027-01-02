-- World car spawns on the client: an alert banner per spawn (the car's name and the distance to its alert zone; during its
-- countdown also the time and top bid), a thin circle on the ground round the alert zone (not the exact spot), and the bid
-- panel, which shows while you're on foot next to the car during its countdown. The server checks every bid (CarSpawnService).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local CarReach = require(ReplicatedStorage.Shared.CarReach)
local Config = require(ReplicatedStorage.Shared.Config)
local Settings = require(script.Parent.Parent.Settings)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Menus = require(script.Parent.Parent.Menus)

local player = Players.LocalPlayer
local SpawnAlertController = {}

local RING_COLOR = Color3.fromRGB(80, 200, 255)

type Entry = { info: any, banner: TextLabel, holder: Frame, ring: BasePart, ringOn: boolean?, timeLeft: number?, at: number, topBid: number?,
	topBidder: string?, minNext: number }
local entries: { [number]: Entry } = {}

local gui: ScreenGui
local list: Frame
local panel: Frame
local panelTitle: TextLabel
local panelInfo: TextLabel
local amountBox: TextBox
local shownId: number?

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function button(parent, text, color, size, pos)
	local b = Instance.new("TextButton")
	b.Size, b.Position = size, pos
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	return b
end

local function onFoot(): BasePart?
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 or humanoid.SeatPart then
		return nil
	end
	return humanoid.RootPart
end

-- The world car of a spawn, if it's streamed in.
local function carOf(id: number): Model?
	local cars = workspace:FindFirstChild("Cars")
	for _, m in cars and cars:GetChildren() or {} do
		if m:GetAttribute("SpawnId") == id then
			return m
		end
	end
	return nil
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "SpawnAlerts"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 6

	list = Instance.new("Frame")
	list.BackgroundTransparency = 1
	list.AnchorPoint = Vector2.new(0.5, 0)
	list.Position = UDim2.new(0.5, 0, 0, 58)
	list.Size = UDim2.new(0.6, 0, 0, 0)
	list.AutomaticSize = Enum.AutomaticSize.Y
	list.Parent = gui
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(520, math.huge)
	max.Parent = list
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 4)
	layout.Parent = list

	panel = Instance.new("Frame")
	panel.Name = "BidPanel"
	panel.AnchorPoint = Vector2.new(1, 1)
	panel.Position = UDim2.new(1, -12, 1, -12)
	panel.Size = UDim2.fromScale(0.42, 0.5)
	panel.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	panel.BackgroundTransparency = 0.1
	panel.Visible = false
	panel.Parent = gui
	Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 12)
	local pmax = Instance.new("UISizeConstraint")
	pmax.MaxSize = Vector2.new(340, 230)
	pmax.Parent = panel

	panelTitle = Instance.new("TextLabel")
	panelTitle.BackgroundTransparency = 1
	panelTitle.Size = UDim2.new(1, -16, 0.17, 0)
	panelTitle.Position = UDim2.new(0, 8, 0.03, 0)
	panelTitle.TextScaled = true
	panelTitle.Font = Enum.Font.GothamBold
	panelTitle.TextColor3 = Color3.new(1, 1, 1)
	panelTitle.Parent = panel

	panelInfo = panelTitle:Clone()
	panelInfo.Font = Enum.Font.Gotham
	panelInfo.Position = UDim2.new(0, 8, 0.21, 0)
	panelInfo.Size = UDim2.new(1, -16, 0.15, 0)
	panelInfo.Parent = panel

	amountBox = Instance.new("TextBox")
	amountBox.Name = "Amount"
	amountBox.Size = UDim2.new(1, -16, 0.18, 0)
	amountBox.Position = UDim2.new(0, 8, 0.39, 0)
	amountBox.BackgroundColor3 = Color3.fromRGB(45, 35, 70)
	amountBox.TextColor3 = Color3.new(1, 1, 1)
	amountBox.Font = Enum.Font.GothamBold
	amountBox.TextScaled = true
	amountBox.ClearTextOnFocus = false
	amountBox.Parent = panel
	Instance.new("UICorner", amountBox).CornerRadius = UDim.new(0, 8)

	local function add(n)
		amountBox.Text = tostring((tonumber(amountBox.Text) or 0) + n)
	end
	local plus50 = button(panel, "+$50", Color3.fromRGB(60, 50, 95), UDim2.new(0.47, -8, 0.17, 0), UDim2.new(0, 8, 0.6, 0))
	plus50.Name = "Plus50"
	plus50.Activated:Connect(function() add(50) end)
	local plus500 = button(panel, "+$500", Color3.fromRGB(60, 50, 95), UDim2.new(0.47, -8, 0.17, 0), UDim2.new(0.53, 0, 0.6, 0))
	plus500.Name = "Plus500"
	plus500.Activated:Connect(function() add(500) end)
	local bid = button(panel, "BID", Color3.fromRGB(0, 170, 210), UDim2.new(1, -16, 0.18, 0), UDim2.new(0, 8, 0.8, 0))
	bid.Name = "Bid"
	bid.Activated:Connect(function()
		local amount = tonumber(amountBox.Text)
		if shownId and amount then
			Remotes.PlaceBid:FireServer(shownId, math.floor(amount))
		end
	end)

	gui.Parent = player:WaitForChild("PlayerGui")
end

local function remove(id: number)
	local e = entries[id]
	if e then
		e.holder:Destroy()
		e.ring:Destroy()
		entries[id] = nil
	end
end

local function tween(inst: Instance, time: number, goal: { [string]: any }, style: Enum.EasingStyle?, delay: number?)
	TweenService:Create(inst, TweenInfo.new(time, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0, false, delay or 0),
		goal):Play()
end

-- The alert's entrance, bigger for a car that is harder to get (style 1..5, Config.AlertStyle): 1 slides in, 2 also
-- pops, 3 also flashes white, 4 also gets a shine across it, 5 shines three times and flashes the screen softly.
local function entrance(banner: TextLabel, style: number)
	local calm = Settings.Get("LowEffects")
	banner.Position = UDim2.fromScale(-1.3, 0)
	tween(banner, 0.35 + style * 0.05, { Position = UDim2.new() }, if style >= 2 then Enum.EasingStyle.Back else nil)
	if style >= 2 then
		local scale = Instance.new("UIScale")
		scale.Scale = 1 + style * 0.08
		scale.Parent = banner
		tween(scale, 0.5, { Scale = 1 }, nil, 0.35)
	end
	if style < 3 or calm then
		return
	end
	local function cover(parent: Instance, transparency: number, time: number)
		local f = Instance.new("Frame")
		f.Name = "Flash"
		f.Size = UDim2.fromScale(1, 1)
		f.BackgroundColor3 = Color3.new(1, 1, 1)
		f.BackgroundTransparency = transparency
		f.Parent = parent
		if parent == banner then
			Instance.new("UICorner", f).CornerRadius = UDim.new(0, 8)
		end
		tween(f, time, { BackgroundTransparency = 1 })
		Debris:AddItem(f, time)
	end
	cover(banner, 0.6 - style * 0.1, 0.9)
	if style >= 4 then
		banner.ClipsDescendants = true
		for i = 1, if style >= 5 then 3 else 1 do
			local shine = Instance.new("Frame")
			shine.Name = "Shine"
			shine.Size = UDim2.fromScale(0.12, 3)
			shine.Position = UDim2.fromScale(-0.3, -1)
			shine.Rotation = 20
			shine.BackgroundColor3 = Color3.new(1, 1, 1)
			shine.BackgroundTransparency = 0.45
			shine.BorderSizePixel = 0
			shine.Parent = banner
			tween(shine, 0.7, { Position = UDim2.fromScale(1.3, -1) }, nil, 0.3 + i * 0.5)
			Debris:AddItem(shine, 1.1 + i * 0.5)
		end
	end
	if style >= 5 and list.Visible then
		cover(gui, 0.65, 0.8)
	end
end

-- Only the edge of the alert zone, lying on the ground. Never a filled disc: it hung at roof height, and everybody inside the
-- 600-stud zone saw the street and every car through it, tinted cyan (owner's laptop, 1 Jan: black cars looked grey).
local RING_POINTS, RING_WIDTH, RING_SEE, RING_FIT = 48, 0.8, 900, 1 -- points; studs; fitted to the ground within RING_SEE studs, every RING_FIT s
local function makeRing(info): BasePart
	local ring = Instance.new("Part")
	ring.Name = "SpawnZone" .. info.id
	ring.Anchored, ring.CanCollide, ring.CanQuery, ring.CanTouch, ring.CastShadow = true, false, false, false, false
	ring.Size, ring.Transparency = Vector3.one, 1
	ring.CFrame = CFrame.new(info.zone)
	local points = {}
	for i = 1, RING_POINTS do
		local a = i / RING_POINTS * math.pi * 2
		local at = Instance.new("Attachment")
		at.CFrame = CFrame.Angles(0, 0, math.pi / 2) -- the beam lies flat
		at.Position = Vector3.new(math.cos(a), 0, math.sin(a)) * info.radius
		at.Parent = ring
		points[i] = at
	end
	for i, at in points do
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = at, points[i % RING_POINTS + 1]
		beam.Width0, beam.Width1, beam.Segments, beam.FaceCamera = RING_WIDTH, RING_WIDTH, 1, true
		beam.Color, beam.Transparency = ColorSequence.new(RING_COLOR), NumberSequence.new(0.6)
		beam.LightEmission, beam.LightInfluence = 0.3, 0
		beam.Parent = ring
	end
	ring.Parent = workspace
	return ring
end

local down = RaycastParams.new()
down.FilterType = Enum.RaycastFilterType.Exclude
local function fitRing(ring: BasePart, from: Vector3)
	down.FilterDescendantsInstances = { workspace:FindFirstChild("Cars") :: any, player.Character :: any }
	for _, at in ring:GetChildren() do
		if at:IsA("Attachment") then
			local p = at.WorldPosition
			if ((p - from) * Vector3.new(1, 0, 1)).Magnitude < RING_SEE then
				local hit = workspace:Raycast(Vector3.new(p.X, ring.Position.Y + 25, p.Z), Vector3.new(0, -90, 0), down)
				if hit then
					at.WorldPosition = hit.Position + Vector3.new(0, 0.35, 0) -- higher it was a broad blue band close by
				end
			end
		end
	end
end

local function onSpawned(info)
	remove(info.id)
	local holder = Instance.new("Frame") -- keeps the banner's place in the list while it slides in
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.new(1, 0, 0, 30)
	holder.Parent = list
	local banner = Instance.new("TextLabel")
	banner.Name = "Spawn" .. info.id
	banner.Size = UDim2.fromScale(1, 1)
	banner.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	banner.BackgroundTransparency = 0.2
	banner.TextColor3 = Color3.new(1, 1, 1)
	banner.Font = Enum.Font.GothamBold
	banner.TextScaled = true
	banner.Text = info.name
	banner.Parent = holder
	Instance.new("UICorner", banner).CornerRadius = UDim.new(0, 8)
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 3), UDim.new(0, 3)
	pad.Parent = banner
	entrance(banner, Config.AlertStyle[info.rarity] or 1)

	local ring = makeRing(info)

	entries[info.id] = { info = info, banner = banner, holder = holder, ring = ring, at = os.clock(), minNext = info.minBid }
end

local function onCountdown(u)
	local e = entries[u.id]
	if e then
		e.timeLeft, e.at, e.topBid, e.topBidder, e.minNext = u.timeLeft, os.clock(), u.topBid, u.topBidder, u.minNext
		if shownId == u.id and not amountBox:IsFocused() then
			amountBox.Text = tostring(u.minNext)
		end
	end
end

local fitted = 0
local function refresh()
	list.Visible = Menus.Current() == nil and Settings.Get("SpawnAlerts") -- a menu covers them on phones; or switched off
	local eye = workspace.CurrentCamera and workspace.CurrentCamera.CFrame.Position
	local fit = os.clock() - fitted > RING_FIT
	if fit then
		fitted = os.clock()
	end
	for _, e in entries do
		local on = Settings.Get("SpawnAlerts")
		if e.ringOn ~= on then
			e.ringOn = on
			for _, b in e.ring:GetChildren() do
				if b:IsA("Beam") then
					b.Enabled = on
				end
			end
		end
		if fit and on and eye then
			fitRing(e.ring, eye)
		end
	end
	local bidId: number? = nil
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	for id, e in entries do
		local text = e.info.name
		if root then -- on foot or driving; to the alert zone, not the exact spot
			text ..= (" · %d studs"):format((root.Position - e.info.zone).Magnitude)
		end
		local left = e.timeLeft and math.max(0, e.timeLeft - (os.clock() - e.at))
		if left then
			text ..= ("  ·  %ds  ·  %s"):format(math.ceil(left),
				e.topBid and ("top bid %s (%s)"):format(money(e.topBid), e.topBidder) or ("min bid " .. money(e.info.minBid)))
			local foot = onFoot()
			local car = carOf(id)
			if foot and car and car.PrimaryPart
				and CarReach.Distance(car, foot.Position) <= Config.Spawn.InteractRange then
				bidId = id
			end
		end
		e.banner.Text = text
	end
	if bidId ~= shownId then
		shownId = bidId
		if bidId then
			amountBox.Text = tostring(entries[bidId].minNext)
			Menus.Dismiss("Pad") -- SORA would cover the bid panel
		end
	end
	panel.Visible = bidId ~= nil
	if bidId then
		local e = entries[bidId]
		panelTitle.Text = "Bid on " .. e.info.name
		panelInfo.Text = if e.topBid then ("Top: %s (%s)  ·  min %s"):format(money(e.topBid), e.topBidder, money(e.minNext))
			else ("Minimum bid: %s"):format(money(e.minNext))
	end
end

function SpawnAlertController.Start()
	build()
	Remotes.CarSpawned.OnClientEvent:Connect(onSpawned)
	Remotes.CountdownUpdate.OnClientEvent:Connect(onCountdown)
	Remotes.SpawnEnded.OnClientEvent:Connect(remove)
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc >= 0.1 then
			acc = 0
			refresh()
		end
	end)
end

return SpawnAlertController
