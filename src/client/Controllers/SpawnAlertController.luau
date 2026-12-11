-- World car spawns on the client: an alert banner per spawn (rarity, name, distance, countdown, top bid), a
-- see-through ring on the ground at the alert zone (not the exact spot), and the bid panel, which shows while
-- you're on foot next to the car during its countdown. The server checks every bid (CarSpawnService).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local CarReach = require(ReplicatedStorage.Shared.CarReach)
local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local SpawnAlertController = {}

local RARITY_COLOR = {
	Stock = Color3.fromRGB(200, 200, 200), Street = Color3.fromRGB(80, 200, 255), Sport = Color3.fromRGB(120, 255, 120),
	Super = Color3.fromRGB(200, 120, 255), Hyper = Color3.fromRGB(255, 190, 40),
}

type Entry = { info: any, banner: TextLabel, ring: BasePart, timeLeft: number?, at: number, topBid: number?,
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
		e.banner:Destroy()
		e.ring:Destroy()
		entries[id] = nil
	end
end

local function onSpawned(info)
	remove(info.id)
	local color = RARITY_COLOR[info.rarity] or Color3.new(1, 1, 1)
	local banner = Instance.new("TextLabel")
	banner.Name = "Spawn" .. info.id
	banner.Size = UDim2.new(1, 0, 0, 30)
	banner.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	banner.BackgroundTransparency = 0.2
	banner.TextColor3 = color
	banner.Font = Enum.Font.GothamBold
	banner.TextScaled = true
	banner.Parent = list
	Instance.new("UICorner", banner).CornerRadius = UDim.new(0, 8)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 8), UDim.new(0, 8)
	pad.Parent = banner

	local ring = Instance.new("Part") -- client-only marker of the alert zone
	ring.Name = "SpawnZone" .. info.id
	ring.Shape = Enum.PartType.Cylinder
	ring.Anchored, ring.CanCollide, ring.CanQuery, ring.CanTouch, ring.CastShadow = true, false, false, false, false
	ring.Size = Vector3.new(0.4, info.radius * 2, info.radius * 2)
	ring.CFrame = CFrame.new(info.zone + Vector3.new(0, 0.6, 0)) * CFrame.Angles(0, 0, math.pi / 2)
	ring.Color = color
	ring.Material = Enum.Material.ForceField
	ring.Transparency = 0.3
	ring.Parent = workspace

	entries[info.id] = { info = info, banner = banner, ring = ring, at = os.clock(), minNext = info.minBid }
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

-- The garage menu or contract board is open: the alert banners would cover it (phones).
local function menuOpen(): boolean
	local playerGui = player:FindFirstChild("PlayerGui")
	local garage = playerGui and playerGui:FindFirstChild("Garage")
	local contracts = playerGui and playerGui:FindFirstChild("Contracts")
	local panel = garage and garage:FindFirstChild("Panel") :: Frame?
	local board = contracts and contracts:FindFirstChild("Board") :: Frame?
	return (panel ~= nil and panel.Visible) or (board ~= nil and board.Visible)
end

local function refresh()
	list.Visible = not menuOpen()
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local bidId: number? = nil
	for id, e in entries do
		local text = ("%s car spotted! %s"):format(e.info.rarity, e.info.name)
		if root then
			text ..= ("  ·  %d studs"):format((root.Position - e.info.zone).Magnitude)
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
