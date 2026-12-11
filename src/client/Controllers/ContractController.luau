-- Contracts on the client: the contract board (opened by the server from your garage terminal's C prompt), the HUD
-- line and checkpoint beacon of the contract you're driving, and the Hot contract positions every mini map shows.
-- MapController reads ContractController.Next (your next checkpoint) and ContractController.Hot ({ { x, z } }).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local ContractController = {}
ContractController.Next = nil :: Vector3?
ContractController.Hot = {} :: { { number } }

local HOT_COLOR = Color3.fromRGB(230, 100, 20)
local NORMAL_COLOR = Color3.fromRGB(40, 25, 65)

local gui: ScreenGui
local board: Frame
local list: ScrollingFrame
local capLabel: TextLabel
local hud: TextLabel
local beacon: Part
local state: { pay: number, hot: boolean, from: Vector3, points: { Vector3 }, next: number }? = nil

local function commas(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return s
end

local function money(n: number): string
	return "$" .. commas(n)
end

local function textButton(parent: Instance, text: string, color: Color3): TextButton
	local b = Instance.new("TextButton")
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 10), UDim.new(0, 10)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 5), UDim.new(0, 5)
	pad.Parent = b
	return b
end

local function label(parent: Instance, text: string): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.TextColor3 = Color3.new(1, 1, 1)
	l.Font = Enum.Font.GothamBold
	l.TextScaled = true
	l.Text = text
	l.Parent = parent
	return l
end

local function openBoard(info)
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
	capLabel.Text = ("Hourly cap left: %s   Hot: %s"):format(money(info.capLeft or 0), money(info.hotCapLeft or 0))
	local rowHeight = if gui.AbsoluteSize.Y < 500 then 44 else 54
	if info.busy then
		local l = label(list, "Finish your current contract first.")
		l.Size = UDim2.new(1, -8, 0, rowHeight)
	end
	for i, o in info.offers or {} do
		local text = ("%s%s · %s studs · %s"):format(if o.hot then "HOT " else "", o.length, commas(o.distance), money(o.pay))
		if o.hot then
			text ..= "\nCan be stolen! Everyone sees it."
		end
		local b = textButton(list, text, if o.hot then HOT_COLOR else NORMAL_COLOR)
		b.Name = "Offer" .. i
		b.Size = UDim2.new(1, -8, 0, rowHeight)
		b.Activated:Connect(function()
			Remotes.TakeContract:FireServer(i)
			board.Visible = false
		end)
	end
	if #(info.offers or {}) == 0 then
		local l = label(list, "No contracts right now.")
		l.Size = UDim2.new(1, -8, 0, rowHeight)
	end
	board.Visible = true
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "Contracts"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7 -- above the mini map (5) and spawn alerts (6), like the garage menu

	board = Instance.new("Frame")
	board.Name = "Board"
	board.AnchorPoint = Vector2.new(0.5, 0.5)
	board.Position = UDim2.fromScale(0.5, 0.5)
	board.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	board.Visible = false
	board.Parent = gui
	Instance.new("UICorner", board).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(440, 420)
	max.Parent = board

	local title = label(board, "Contract board")
	title.Position = UDim2.fromOffset(10, 6)
	capLabel = label(board, "")
	capLabel.Name = "Cap"
	capLabel.Font = Enum.Font.Gotham

	list = Instance.new("ScrollingFrame")
	list.BackgroundTransparency = 1
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.ScrollBarThickness = 6
	list.Parent = board
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.Parent = list

	local close = textButton(board, "Close", Color3.fromRGB(90, 40, 60))
	close.Name = "Close"
	close.Activated:Connect(function()
		board.Visible = false
	end)

	hud = label(gui, "")
	hud.Name = "ContractHud"
	hud.AnchorPoint = Vector2.new(0.5, 1)
	hud.Position = UDim2.new(0.5, 0, 1, -16)
	hud.Size = UDim2.new(0.7, 0, 0, 34)
	hud.BackgroundTransparency = 0.2
	hud.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	hud.Visible = false
	Instance.new("UICorner", hud).CornerRadius = UDim.new(0, 8)
	local hmax = Instance.new("UISizeConstraint")
	hmax.MaxSize = Vector2.new(520, 34)
	hmax.Parent = hud

	gui.Parent = player:WaitForChild("PlayerGui")

	-- Short screens (phones in landscape): smaller title and rows, the panel uses more of the screen.
	local function fit()
		local compact = gui.AbsoluteSize.Y < 500
		local titleH, capH, closeH = if compact then 24 else 36, if compact then 18 else 22, if compact then 36 else 48
		board.Size = UDim2.fromScale(0.9, if compact then 0.94 else 0.8)
		title.Size = UDim2.new(1, -20, 0, titleH)
		capLabel.Position = UDim2.fromOffset(10, 6 + titleH)
		capLabel.Size = UDim2.new(1, -20, 0, capH)
		local top = 10 + titleH + capH
		list.Position = UDim2.fromOffset(10, top)
		list.Size = UDim2.new(1, -20, 1, -(top + closeH + 18))
		close.Size = UDim2.new(1, -20, 0, closeH)
		close.Position = UDim2.new(0, 10, 1, -(closeH + 10))
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()

	beacon = Instance.new("Part") -- client-only: a tall see-through column at your next checkpoint
	beacon.Name = "ContractCheckpoint"
	beacon.Shape = Enum.PartType.Cylinder
	beacon.Anchored, beacon.CanCollide, beacon.CanQuery, beacon.CanTouch, beacon.CastShadow = true, false, false, false, false
	beacon.Material = Enum.Material.Neon
	beacon.Color = Color3.fromRGB(80, 255, 140)
	beacon.Transparency = 0.55
end

local function onState(s)
	state = s
	if not s then
		ContractController.Next = nil
		hud.Visible = false
		beacon.Parent = nil
		return
	end
	local target = s.points[s.next]
	ContractController.Next = target
	local radius = Config.Contracts.CheckpointRadius
	beacon.Size = Vector3.new(300, radius * 2, radius * 2)
	beacon.CFrame = CFrame.new(target + Vector3.new(0, 150, 0)) * CFrame.Angles(0, 0, math.pi / 2)
	beacon.Color = if s.hot then HOT_COLOR else Color3.fromRGB(80, 255, 140)
	beacon.Parent = workspace
	hud.Visible = true
end

function ContractController.Start()
	build()
	Remotes.ContractBoard.OnClientEvent:Connect(openBoard)
	Remotes.ContractState.OnClientEvent:Connect(onState)
	Remotes.HotContracts.OnClientEvent:Connect(function(positions)
		if typeof(positions) == "table" then
			ContractController.Hot = positions
		end
	end)
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.2 or not state then
			return
		end
		acc = 0
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local target = state.points[state.next]
		local d = root and Vector3.new(target.X - root.Position.X, 0, target.Z - root.Position.Z).Magnitude
		hud.Text = ("%sContract %s · checkpoint %d/%d%s"):format(if state.hot then "HOT " else "", money(state.pay),
			state.next, #state.points, if d then (" · %s studs"):format(commas(d)) else "")
	end)
end

return ContractController
