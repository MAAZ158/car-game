-- Contracts on the client: the contract board (opened by the server from your garage terminal's G prompt), the car
-- cards to pick which of your cars does the job, the HUD line (car, HP on Hot), the "Get back in" countdown and
-- checkpoint beacon of your contract, and the Hot contract positions every mini map shows.
-- MapController reads ContractController.Next (your next checkpoint) and ContractController.Hot ({ { x, z } }).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Menus = require(script.Parent.Parent.Menus)

local player = Players.LocalPlayer
local ContractController = {}
ContractController.Next = nil :: Vector3?
ContractController.Hot = {} :: { { number } }

local HOT_COLOR = Color3.fromRGB(230, 100, 20)
local NORMAL_COLOR = Color3.fromRGB(40, 25, 65)
local RARITY_COLOR = { -- as on the chase car cards
	Stock = Color3.fromRGB(200, 200, 200), Street = Color3.fromRGB(80, 200, 255), Sport = Color3.fromRGB(120, 255, 120),
	Super = Color3.fromRGB(200, 120, 255), Hyper = Color3.fromRGB(255, 190, 40),
}

local gui: ScreenGui
local board: Frame
local list: ScrollingFrame
local picker: ScrollingFrame
local title: TextLabel
local close: TextButton
local capLabel: TextLabel
local hud: TextLabel
local outLabel: TextLabel
local beacon: Part
local state: { pay: number, hot: boolean, carId: string, from: Vector3, points: { Vector3 }, next: number,
	started: boolean, outUntil: number?, hp: number?, maxHp: number? }? = nil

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

local function clear(frame: Instance)
	for _, child in frame:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

local function hideBoard()
	Menus.Close("Contracts")
	board.Visible = false
end

local function showOffers()
	picker.Visible, list.Visible = false, true
	title.Text = "Contract board"
	close.Text = "Close"
end

-- Step 2 after picking an offer: which of your cars does it (big touch-friendly cards, best car first).
local function showCars(index: number, cars, hot: boolean)
	clear(picker)
	picker.Visible, list.Visible = true, false
	title.Text = "Pick your car"
	close.Text = "Back"
	local sorted = {}
	for _, c in cars or {} do
		if not (hot and c.beginner) then -- the server refuses beginner cars on Hot contracts too
			table.insert(sorted, c)
		end
	end
	table.sort(sorted, function(a, b)
		local ca, cb = CarCatalog[a.carId], CarCatalog[b.carId]
		return (ca and ca.BaseValue or 0) > (cb and cb.BaseValue or 0)
	end)
	for i, c in sorted do
		local car = CarCatalog[c.carId]
		local color = RARITY_COLOR[car and car.Rarity or ""] or Color3.new(1, 1, 1)
		local card = Instance.new("TextButton")
		card.Name = "Car_" .. c.uuid
		card.LayoutOrder = i
		card.Size = UDim2.new(0, 150, 1, -10)
		card.BackgroundColor3 = Color3.fromRGB(35, 30, 50)
		card.Text = ""
		card.Parent = picker
		Instance.new("UICorner", card).CornerRadius = UDim.new(0, 10)
		local stroke = Instance.new("UIStroke")
		stroke.Color = color
		stroke.Thickness = 1.5
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		stroke.Parent = card
		local picture = Instance.new("ImageLabel") -- picture slot: car thumbnails come later
		picture.Name = "Picture"
		picture.BackgroundColor3 = Color3.fromRGB(55, 50, 72)
		picture.Size = UDim2.new(1, -12, 0.5, -6)
		picture.Position = UDim2.fromOffset(6, 6)
		picture.Image = ""
		picture.Parent = card
		Instance.new("UICorner", picture).CornerRadius = UDim.new(0, 8)
		local name = label(card, car and car.Name or c.carId)
		name.Size = UDim2.new(1, -12, 0.26, 0)
		name.Position = UDim2.new(0, 6, 0.5, 2)
		local rarity = label(card, car and car.Rarity or "?")
		rarity.Font = Enum.Font.Gotham
		rarity.TextColor3 = color
		rarity.Size = UDim2.new(1, -12, 0.18, 0)
		rarity.Position = UDim2.new(0, 6, 0.77, 2)
		card.Activated:Connect(function()
			Remotes.TakeContract:FireServer(index, c.uuid)
			hideBoard()
		end)
	end
	if #sorted == 0 then
		local l = label(picker, if hot then "No car you can use: Hot contracts need a non-beginner car."
			else "No car you can use right now.")
		l.Size = UDim2.new(0, 300, 1, -10)
	end
end

local function openBoard(info)
	clear(list)
	showOffers()
	capLabel.Text = ("Hourly cap left: %s   Hot: %s"):format(money(info.capLeft or 0), money(info.hotCapLeft or 0))
	local rowHeight = if gui.AbsoluteSize.Y < 500 then 44 else 54
	if info.busy then
		local l = label(list, "Finish your current contract first.")
		l.Size = UDim2.new(1, -8, 0, rowHeight)
	end
	for i, o in info.offers or {} do
		local text = ("%s%s · %s studs · %s"):format(if o.hot then "HOT " else "", o.length, commas(o.distance), money(o.pay))
		if o.hot then
			text ..= "\nEveryone can ram you. Wrecked = the top rammer takes your car"
		end
		local b = textButton(list, text, if o.hot then HOT_COLOR else NORMAL_COLOR)
		b.Name = "Offer" .. i
		b.Size = UDim2.new(1, -8, 0, rowHeight)
		b.Activated:Connect(function()
			showCars(i, info.cars, o.hot)
		end)
	end
	if #(info.offers or {}) == 0 then
		local l = label(list, "No contracts right now.")
		l.Size = UDim2.new(1, -8, 0, rowHeight)
	end
	Menus.Open("Contracts", hideBoard)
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

	title = label(board, "Contract board")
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

	picker = Instance.new("ScrollingFrame")
	picker.Name = "Cars"
	picker.BackgroundTransparency = 1
	picker.AutomaticCanvasSize = Enum.AutomaticSize.X
	picker.CanvasSize = UDim2.new()
	picker.ScrollingDirection = Enum.ScrollingDirection.X
	picker.ScrollBarThickness = 6
	picker.Visible = false
	picker.Parent = board
	local row = Instance.new("UIListLayout")
	row.FillDirection = Enum.FillDirection.Horizontal
	row.SortOrder = Enum.SortOrder.LayoutOrder -- best car first
	row.Padding = UDim.new(0, 8)
	row.Parent = picker

	close = textButton(board, "Close", Color3.fromRGB(90, 40, 60))
	close.Name = "Close"
	close.Activated:Connect(function()
		if picker.Visible then
			showOffers()
		else
			hideBoard()
		end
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
	hmax.MaxSize = Vector2.new(620, 34)
	hmax.Parent = hud

	outLabel = label(gui, "") -- the get-back-in countdown, just above the HUD line
	outLabel.Name = "OutTimer"
	outLabel.AnchorPoint = Vector2.new(0.5, 1)
	outLabel.Position = UDim2.new(0.5, 0, 1, -56)
	outLabel.Size = UDim2.fromOffset(300, 40)
	outLabel.Font = Enum.Font.GothamBlack
	outLabel.TextColor3 = Color3.fromRGB(255, 210, 60)
	outLabel.TextStrokeTransparency = 0.3
	outLabel.Visible = false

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
		picker.Position, picker.Size = list.Position, list.Size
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
		outLabel.Visible = false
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
		local car = CarCatalog[state.carId]
		hud.Text = ("%sContract %s · %s (%s)%s · checkpoint %d/%d%s"):format(if state.hot then "HOT " else "",
			money(state.pay), car and car.Name or "?", car and car.Rarity or "?",
			if state.hp then (" · HP %d/%d"):format(state.hp, state.maxHp or 0) else "", state.next, #state.points,
			if d then (" · %s studs"):format(commas(d)) else "")
		local left = state.outUntil and math.max(0, math.ceil(state.outUntil - workspace:GetServerTimeNow()))
		outLabel.Visible = left ~= nil
		if left then
			outLabel.Text = ("%s: %d:%02d"):format(if state.started then "Get back in" else "Get in your car", left // 60,
				left % 60)
		end
	end)
end

return ContractController
