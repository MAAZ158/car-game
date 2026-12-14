-- SORA, the in-game pad (PHASE8_PLAN.md §A, §B): I (PC), gamepad Y or the SORA button on the right edge opens and
-- closes it, on foot and while driving. Never during a chase (InChase) or a Hot contract (HotContract): it closes
-- and says why. The server refuses pad requests then too (PadService.Allowed).
-- Size: a 4:3 device, 70% of the screen height on PC, 75% on tablets, 92% on phones; on a phone while driving 50% of
-- the width, centred, so the drive buttons at both edges stay usable. One menu at a time (Menus).
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Menus = require(script.Parent.Parent.Menus)
local MapController = require(script.Parent.MapController)
local Ui = require(script.Parent.Parent.Pad.Ui)
local Settings = require(script.Parent.Parent.Settings)

local player = Players.LocalPlayer
local PadController = {}

local APPS = {
	require(script.Parent.Parent.Pad.Guide), -- first tile: new players look here (PHASE9_PLAN.md §1)
	require(script.Parent.Parent.Pad.Market),
	require(script.Parent.Parent.Pad.Garage),
	require(script.Parent.Parent.Pad.Dealership),
	require(script.Parent.Parent.Pad.Daily),
	require(script.Parent.Parent.Pad.Leaderboard),
	require(script.Parent.Parent.Pad.Profile),
	require(script.Parent.Parent.Pad.Collection),
	require(script.Parent.Parent.Pad.Camera),
	require(script.Parent.Parent.Pad.Alerts),
	require(script.Parent.Parent.Pad.Updates),
	require(script.Parent.Parent.Pad.SettingsApp),
	{ Name = "Raceboard", Icon = "🏁", ComingSoon = true }, -- Phase 10
	{ Name = "Travel", Icon = "🧭", ComingSoon = true }, -- Phase 11
}
local badges: { [any]: TextLabel } = {} -- per app tile; [true] = the SORA button

local gui: ScreenGui
local openButton: TextButton
local device: Frame
local topBar: Frame
local titleLabel: TextLabel
local backButton: TextButton
local clockLabel: TextLabel
local home: Frame
local page: ScrollingFrame
local toast: TextLabel
local isOpen = false
local current: any = nil -- the open app (nil: home screen)
local garageData: any = nil -- last PadGarage (Garage and My Dealership apps)

local function why(): string?
	if player:GetAttribute("InChase") then
		return "SORA closed — you're in a chase"
	elseif player:GetAttribute("HotContract") then
		return "No SORA during a Hot contract"
	end
	return nil
end

local RED, PURPLE = Color3.fromRGB(120, 30, 40), Color3.fromRGB(80, 30, 110)

local function showToast(text: string, color: Color3?)
	toast.BackgroundColor3 = color or RED
	toast.Text = text
	toast.Visible = true
	task.delay(2.5, function()
		if toast.Text == text then
			toast.Visible = false
		end
	end)
end

local function driving(): boolean
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return humanoid ~= nil and humanoid.SeatPart ~= nil and humanoid.SeatPart:IsA("VehicleSeat")
end

local function fit()
	local screen = gui.AbsoluteSize
	if screen.X <= 0 then
		return
	end
	local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	local phone = touch and screen.Y < 500
	local fh = if phone then 0.92 elseif touch then 0.75 else 0.7
	local fw = if phone and driving() then Config.Pad.DriveWidth else 0.95
	local h = math.min(screen.Y * fh, 675)
	local w = h * 4 / 3
	if w > screen.X * fw then
		w = screen.X * fw
		h = w * 3 / 4
	end
	device.Size = UDim2.fromOffset(math.floor(w), math.floor(h))
	local s = math.floor(if touch then 60 * Settings.Get("ButtonSize") else 64)
	openButton.Size = UDim2.fromOffset(s, s)
	local left = Settings.Get("LeftHanded")
	openButton.AnchorPoint = Vector2.new(if left then 0 else 1, 0.5)
	-- Left-handed on touch: just right of the mini map and cash column, which stay on the left.
	openButton.Position = if left and touch then UDim2.new(0, Settings.MapSize() + 16, 0.5, 0)
		elseif left then UDim2.new(0, 8, 0.5, 0)
		else UDim2.new(1, -8, 0.5, 0)
	local label = openButton:FindFirstChild("Label") :: TextLabel
	label.Text = if touch or not Settings.Get("KeyHints") then "SORA" else "SORA [I]"
end

function PadController.RowHeight(): number
	return math.clamp(math.floor(device.AbsoluteSize.Y * 0.2), 62, 88) -- 3 lines readable on a phone
end

local function showHome()
	if current and current.Hide then
		current.Hide()
	end
	current = nil
	page.Visible = false
	home.Visible = true
	backButton.Visible = false
	titleLabel.Text = "SORA"
end

local function openApp(app)
	if current and current.Hide then
		current.Hide()
	end
	current = app
	home.Visible = false
	page.Visible = true
	page.CanvasPosition = Vector2.zero
	backButton.Visible = true
	titleLabel.Text = app.Name
	app.Show()
end

local function close()
	if not isOpen then
		return
	end
	isOpen = false
	Menus.Close("Pad")
	if current and current.Hide then
		current.Hide()
	end
	device.Visible = false
	ContextActionService:UnbindAction("SoraBack")
	if GuiService.SelectedObject and GuiService.SelectedObject:IsDescendantOf(gui) then
		GuiService.SelectedObject = nil
	end
end

local function open()
	local no = why()
	if no then
		showToast(no)
		return
	end
	if isOpen then
		return
	end
	isOpen = true
	Menus.Open("Pad", close)
	fit()
	showHome()
	device.Visible = true
	-- Gamepad B: back to the home screen, or close (sunk, so it doesn't drift while SORA is open).
	ContextActionService:BindActionAtPriority("SoraBack", function(_, state)
		if state == Enum.UserInputState.Begin then
			if current then
				showHome()
			else
				close()
			end
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.ButtonB)
	if UserInputService:GetLastInputType() == Enum.UserInputType.Gamepad1 then
		GuiService.SelectedObject = home:FindFirstChildWhichIsA("GuiButton")
	end
end

function PadController.Toggle()
	if isOpen then
		close()
	else
		open()
	end
end

-- Opens SORA straight on an app by name (the Guide hint). An app's Open(...) runs first, if it has one.
function PadController.OpenApp(name: string, ...)
	for _, app in APPS do
		if app.Name == name and not app.ComingSoon then
			open()
			if isOpen then
				showHome() -- hides the app that's open first (it may be this one: Hide would undo Open)
				if app.Open then
					app.Open(...)
				end
				openApp(app)
			end
			return
		end
	end
end

PadController.IsOpen = function()
	return isOpen
end

-- A red count / "New" bubble on a tile's top-right corner (hidden while empty).
function PadController.Badge(parent: GuiObject): TextLabel
	local b = Ui.label(parent, "", 16)
	b.Name = "Badge"
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Position = UDim2.new(1, -4, 0, 4)
	b.Size = UDim2.fromOffset(30, 20)
	b.AutomaticSize = Enum.AutomaticSize.X
	b.BackgroundTransparency = 0
	b.BackgroundColor3 = Color3.fromRGB(220, 40, 60)
	b.ZIndex = 5
	b.Visible = false
	Instance.new("UICorner", b).CornerRadius = UDim.new(1, 0)
	return b
end

-- Tiles show their own badge; the SORA button shows the unread total (or "New" for a patch note).
local function updateBadges()
	local count, new = 0, false
	for app, badge in badges do
		if app ~= true then
			local text = app.Badge and app.Badge()
			badge.Text = text or ""
			badge.Visible = text ~= nil
			if text == "New" then
				new = true
			elseif text then
				count += tonumber(text) or 0
			end
		end
	end
	local button = badges[true]
	button.Text = if count > 0 then tostring(count) elseif new then "New" else ""
	button.Visible = button.Text ~= ""
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "Pad"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7 -- like the other menus; unlock bar (8), steal alert (9), cutscene (20) stay above

	openButton = Ui.button(gui, "", Color3.fromRGB(20, 16, 36), 16)
	local phoneIcon = Ui.label(openButton, "📱", 40)
	phoneIcon.Size = UDim2.fromScale(1, 0.6)
	local buttonLabel = Ui.label(openButton, "SORA", 18)
	buttonLabel.Name = "Label"
	buttonLabel.Size = UDim2.fromScale(1, 0.4)
	buttonLabel.Position = UDim2.fromScale(0, 0.6)
	buttonLabel.TextColor3 = Ui.ACCENT
	openButton.Name = "OpenSora"
	openButton.AnchorPoint = Vector2.new(1, 0.5)
	openButton.Position = UDim2.new(1, -8, 0.5, 0)
	openButton.TextColor3 = Ui.ACCENT
	local ring = Instance.new("UIStroke")
	ring.Color = Ui.ACCENT
	ring.Thickness = 2
	ring.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	ring.Parent = openButton
	openButton.Activated:Connect(PadController.Toggle)

	device = Instance.new("Frame")
	device.Name = "Device"
	device.AnchorPoint = Vector2.new(0.5, 0.5)
	device.Position = UDim2.fromScale(0.5, 0.5)
	device.BackgroundColor3 = Ui.BG
	device.Visible = false
	device.Active = true -- clicks on it don't fall through to the world
	device.Parent = gui
	Instance.new("UICorner", device).CornerRadius = UDim.new(0.04, 0)
	local edge = Instance.new("UIStroke")
	edge.Color = Ui.ACCENT
	edge.Thickness = 2
	edge.Transparency = 0.3
	edge.Parent = device

	topBar = Instance.new("Frame")
	topBar.Name = "TopBar"
	topBar.BackgroundTransparency = 1
	topBar.Size = UDim2.new(1, -24, 0.11, 0)
	topBar.Position = UDim2.new(0, 12, 0, 8)
	topBar.Parent = device
	backButton = Ui.button(topBar, "‹ Back", Ui.CARD, 20)
	backButton.Name = "Back"
	backButton.Size = UDim2.fromScale(0.18, 1)
	backButton.Activated:Connect(showHome)
	titleLabel = Ui.label(topBar, "SORA", 28)
	titleLabel.Name = "Title"
	titleLabel.Size = UDim2.fromScale(0.44, 1)
	titleLabel.Position = UDim2.fromScale(0.2, 0)
	titleLabel.TextColor3 = Ui.ACCENT
	titleLabel.Font = Enum.Font.GothamBlack
	clockLabel = Ui.label(topBar, "", 18)
	clockLabel.Name = "Clock"
	clockLabel.Size = UDim2.fromScale(0.2, 1)
	clockLabel.Position = UDim2.fromScale(0.64, 0)
	clockLabel.Font = Enum.Font.Gotham
	local closeButton = Ui.button(topBar, "X", Color3.fromRGB(110, 40, 60), 22)
	closeButton.Name = "Close"
	closeButton.AnchorPoint = Vector2.new(1, 0)
	closeButton.Size = UDim2.fromScale(0.12, 1)
	closeButton.Position = UDim2.fromScale(1, 0)
	closeButton.Activated:Connect(close)

	home = Instance.new("Frame")
	home.Name = "Home"
	home.BackgroundTransparency = 1
	home.Position = UDim2.new(0, 16, 0.11, 20)
	home.Size = UDim2.new(1, -32, 0.89, -32)
	home.Parent = device
	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.new(0.25, -12, 0.25, -12) -- 4 x 4
	grid.CellPadding = UDim2.fromOffset(12, 12)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = home
	for i, app in APPS do
		local tile = Ui.button(home, "", Ui.CARD)
		tile.Name = app.Name:gsub(" ", "")
		local icon = Ui.label(tile, app.Icon, 64)
		icon.Size = UDim2.fromScale(1, 0.62)
		local name = Ui.label(tile, app.Name, 20)
		name.Size = UDim2.fromScale(1, 0.32)
		name.Position = UDim2.fromScale(0, 0.66)
		tile.LayoutOrder = i
		if app.ComingSoon then
			tile.BackgroundColor3 = Ui.GREY
			tile.BackgroundTransparency = 0.5
			tile.AutoButtonColor = false
			icon.TextTransparency = 0.5
			name.Text = app.Name .. "\nComing soon"
			name.TextTransparency = 0.3
			tile.Activated:Connect(function()
				showToast(app.Name .. ": coming soon", PURPLE)
			end)
			continue
		end
		tile.Activated:Connect(function()
			openApp(app)
		end)
		badges[app] = PadController.Badge(tile)
	end

	page = Instance.new("ScrollingFrame")
	page.Name = "Page"
	page.BackgroundTransparency = 1
	page.Position = UDim2.new(0, 12, 0.11, 16)
	page.Size = UDim2.new(1, -24, 0.89, -24)
	page.AutomaticCanvasSize = Enum.AutomaticSize.Y
	page.CanvasSize = UDim2.new()
	page.ScrollBarThickness = 6
	page.Visible = false
	page.Parent = device
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 8)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = page

	badges[true] = PadController.Badge(openButton)

	toast = Ui.label(gui, "", 20)
	toast.Name = "Toast"
	toast.AnchorPoint = Vector2.new(0.5, 0)
	toast.Position = UDim2.new(0.5, 0, 0, 60)
	toast.Size = UDim2.fromOffset(380, 36)
	toast.BackgroundColor3 = Color3.fromRGB(120, 30, 40)
	toast.BackgroundTransparency = 0.1
	toast.Visible = false
	Instance.new("UICorner", toast).CornerRadius = UDim.new(0, 8)

	gui.Parent = player:WaitForChild("PlayerGui")
end

function PadController.Start()
	build()
	local ctx = {
		page = page,
		device = device,
		rowHeight = PadController.RowHeight,
		current = function()
			return if isOpen then current else nil
		end,
		garage = function()
			return garageData
		end,
		badgeChanged = function()
			if badges[true] then
				updateBadges()
			end
		end,
		close = close,
		toast = function(text: string)
			showToast(text, PURPLE)
		end,
		waypoint = function(pos: Vector3, label: string)
			MapController.SetWaypoint(pos, label)
			showToast("📍 Waypoint set: " .. label, PURPLE)
		end,
	}
	for _, app in APPS do
		if app.Init then
			app.Init(ctx)
		end
	end
	updateBadges()
	Settings.OnChanged(function()
		fit()
	end)
	Remotes.PadGarage.OnClientEvent:Connect(function(data)
		garageData = data
		if isOpen and current and current.Render then
			current.Render()
		end
	end)

	ContextActionService:BindActionAtPriority("SoraToggle", function(_, state)
		if state == Enum.UserInputState.Begin then
			PadController.Toggle()
		end
		return Enum.ContextActionResult.Sink -- I would also zoom the default camera
	end, false, Enum.ContextActionPriority.High.Value, Enum.KeyCode[Config.Pad.Key], Enum.KeyCode[Config.Pad.GamepadKey])

	for _, attr in { "InChase", "HotContract" } do
		player:GetAttributeChangedSignal(attr):Connect(function()
			local no = why()
			openButton.AutoButtonColor = no == nil
			openButton.BackgroundTransparency = if no then 0.6 else 0
			if no and isOpen then
				close()
				showToast(no)
			end
		end)
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	UserInputService:GetPropertyChangedSignal("TouchEnabled"):Connect(fit)
	UserInputService:GetPropertyChangedSignal("KeyboardEnabled"):Connect(fit)
	local function watchSeat(character: Model)
		local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
		if humanoid then
			humanoid:GetPropertyChangedSignal("SeatPart"):Connect(fit)
		end
	end
	player.CharacterAdded:Connect(watchSeat)
	if player.Character then
		task.spawn(watchSeat, player.Character)
	end
	fit()
	task.spawn(function()
		while true do
			clockLabel.Text = os.date("%H:%M")
			task.wait(5)
		end
	end)
end

return PadController
