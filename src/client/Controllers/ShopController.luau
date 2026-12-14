-- The customization shop panel (ShopService). Opened by the kiosk's Customize prompt with your car in your shop:
-- tabs Body / Rims / Underglow / Headlights (+ a greyed Wraps "Coming soon"), Default + 16 colours each. Tapping a
-- colour previews it on your car, on your screen only; then "Buy $X" (a colour you don't own yet: bought once, usable
-- on all your cars) or "Apply" (owned). The server checks everything again. Closing (or driving off) puts the car's
-- real look back.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarLook = require(ReplicatedStorage.Shared.CarLook)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Menus = require(script.Parent.Parent.Menus)

local player = Players.LocalPlayer
local cfg = Config.Customize
local ShopController = {}

local TABS = { { "Paint", "Body" }, { "Rims", "Rims" }, { "Underglow", "Underglow" }, { "Headlight", "Headlights" } }
local GREEN, CYAN, GREY = Color3.fromRGB(40, 170, 90), Color3.fromRGB(30, 140, 200), Color3.fromRGB(70, 74, 90)

local panel: Frame
local grid: Frame
local info: TextLabel
local action: TextButton
local tabButtons: { [string]: TextButton } = {}
local state: { [string]: any }? = nil -- the last ShopState: uuid, name, look, owned, price
local tab = "Paint"
local pick: { [string]: number } = {} -- the colour picked per category for the preview (0 = default)

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function myCar(): Model?
	local folder = state and workspace:FindFirstChild("Cars")
	for _, m in folder and folder:GetChildren() or {} do
		if m:GetAttribute("CarUuid") == state.uuid then
			return m
		end
	end
	return nil
end

local function owns(category: string, index: number): boolean
	return index == 0 or (state ~= nil and state.owned[category] ~= nil and state.owned[category][tostring(index)] == true)
end

local function previewLook(): { [string]: number? }
	local look = {}
	for _, c in CarLook.Categories do
		local i = pick[c]
		look[c] = if i and i > 0 then i else nil
	end
	return look
end

local function hide()
	Menus.Close("Shop")
	panel.Visible = false
	local car = myCar()
	if car then
		CarLook.Apply(car, CarLook.Read(car)) -- the real look again
	end
	state = nil
end

local function label(parent: Instance, name: string, pos: UDim2, size: UDim2, color: Color3, font: Enum.Font?): TextLabel
	local l = Instance.new("TextLabel")
	l.Name = name
	l.BackgroundTransparency = 1
	l.Position, l.Size = pos, size
	l.TextScaled = true
	l.Font = font or Enum.Font.GothamBold
	l.TextColor3 = color
	l.TextXAlignment = Enum.TextXAlignment.Left
	l.Parent = parent
	return l
end

local function button(parent: Instance, name: string, pos: UDim2, size: UDim2, color: Color3, text: string): TextButton
	local b = Instance.new("TextButton")
	b.Name = name
	b.Position, b.Size = pos, size
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	Instance.new("UITextSizeConstraint", b).MaxTextSize = 20 -- same size on every tab
	return b
end

local render

local function refresh()
	if not state then
		return
	end
	local car = myCar()
	if car then
		CarLook.Apply(car, previewLook())
	end
	render()
end

function render()
	if not state then
		return
	end
	for key, b in tabButtons do
		b.BackgroundColor3 = if key == tab then CYAN else GREY
	end
	local current = state.look[tab] or 0
	local chosen = pick[tab] or current
	for _, s in grid:GetChildren() do
		if s:IsA("TextButton") then
			local i = s:GetAttribute("Index")
			local stroke = s:FindFirstChildOfClass("UIStroke") :: UIStroke
			stroke.Color = if i == chosen then Color3.new(1, 1, 1) else Color3.fromRGB(20, 20, 30)
			stroke.Thickness = if i == chosen then 3 else 1
			s.Text = if i == 0 then "Default" elseif i == current then "✓" elseif owns(tab, i) then "" else "$"
		end
	end
	local name = if chosen == 0 then "Default" else cfg.Palette[chosen].Name
	if chosen == current then
		info.Text = ("%s · on your car"):format(name)
		action.Text, action.BackgroundColor3, action.AutoButtonColor = "On your car ✓", GREY, false
	elseif owns(tab, chosen) then
		info.Text = ("%s · %s"):format(name, if chosen == 0 then "free" else "owned")
		action.Text, action.BackgroundColor3, action.AutoButtonColor = "Apply", CYAN, true
	else
		info.Text = ("%s · buy once, use on all your cars"):format(name)
		action.Text, action.BackgroundColor3, action.AutoButtonColor = "Buy " .. money(state.price), GREEN, true
	end
end

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "ShopMenu"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7
	panel = Instance.new("Frame")
	panel.Name = "Panel"
	-- On the right, so the car stays in view for the preview; left of the SORA button (right edge, mid-height).
	panel.AnchorPoint = Vector2.new(1, 0.5)
	panel.Position = UDim2.new(1, -110, 0.5, 0)
	panel.Size = UDim2.fromScale(0.42, 0.86)
	panel.BackgroundColor3 = Color3.fromRGB(14, 20, 40)
	panel.Visible = false
	panel.Parent = gui
	Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(400, 520)
	max.Parent = panel
	label(panel, "Title", UDim2.fromScale(0.05, 0.02), UDim2.fromScale(0.75, 0.08), Color3.new(1, 1, 1)).Text = "Customize"
	button(panel, "Close", UDim2.fromScale(0.84, 0.02), UDim2.fromScale(0.12, 0.08), Color3.fromRGB(90, 40, 60), "X")
		.Activated:Connect(hide)

	for n, t in TABS do
		local b = button(panel, "Tab" .. t[1], UDim2.fromScale(0.04 + (n - 1) * 0.185, 0.12), UDim2.fromScale(0.175, 0.07),
			GREY, t[2])
		tabButtons[t[1]] = b
		b.Activated:Connect(function()
			tab = t[1]
			render()
		end)
	end
	local wraps = button(panel, "TabWraps", UDim2.fromScale(0.78, 0.12), UDim2.fromScale(0.18, 0.07),
		Color3.fromRGB(45, 45, 55), "Wraps\nSoon")
	wraps.AutoButtonColor = false
	wraps.TextColor3 = Color3.fromRGB(130, 130, 145)
	wraps.Activated:Connect(function()
		info.Text = "Wraps · coming soon"
	end)

	grid = Instance.new("Frame")
	grid.Name = "Swatches"
	grid.Position = UDim2.fromScale(0.04, 0.22)
	grid.Size = UDim2.fromScale(0.92, 0.46)
	grid.BackgroundTransparency = 1
	grid.Parent = panel
	local layout = Instance.new("UIGridLayout")
	layout.CellSize = UDim2.fromScale(0.15, 0.3)
	layout.CellPadding = UDim2.fromScale(0.02, 0.035)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = grid
	for i = 0, #cfg.Palette do
		local s = Instance.new("TextButton")
		s.Name = if i == 0 then "Default" else "Colour" .. i
		s.LayoutOrder = i
		s:SetAttribute("Index", i)
		s.BackgroundColor3 = if i == 0 then GREY else cfg.Palette[i].Color
		s.TextColor3 = Color3.new(1, 1, 1)
		s.TextStrokeTransparency = 0.3
		s.Font = Enum.Font.GothamBold
		s.TextScaled = true
		s.Parent = grid
		Instance.new("UICorner", s).CornerRadius = UDim.new(0, 8)
		Instance.new("UITextSizeConstraint", s).MaxTextSize = 15
		Instance.new("UIStroke", s).ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		s.Activated:Connect(function()
			pick[tab] = i
			refresh()
		end)
	end

	info = label(panel, "Info", UDim2.fromScale(0.05, 0.7), UDim2.fromScale(0.9, 0.06), Color3.fromRGB(200, 210, 235))
	action = button(panel, "Action", UDim2.fromScale(0.15, 0.78), UDim2.fromScale(0.7, 0.1), GREEN, "")
	action.Activated:Connect(function()
		if not state then
			return
		end
		local current = state.look[tab] or 0
		local chosen = pick[tab] or current
		if chosen == current then
			return
		elseif owns(tab, chosen) then
			Remotes.ApplyLook:FireServer(state.uuid, tab, if chosen == 0 then nil else chosen)
		else
			Remotes.BuyColour:FireServer(state.uuid, tab, chosen)
		end
	end)
	local note = label(panel, "Note", UDim2.fromScale(0.05, 0.9), UDim2.fromScale(0.9, 0.08), Color3.fromRGB(140, 150, 180),
		Enum.Font.Gotham)
	note.TextWrapped = true
	note.Text = "Looks only: speed, earnings and value stay the same."
	gui.Parent = player:WaitForChild("PlayerGui")
end

local function onState(s)
	if s.open then
		pick, tab = {}, "Paint"
		Menus.Open("Shop", hide)
		panel.Visible = true
	elseif not state or state.uuid ~= s.uuid then
		return -- an answer for a panel that's closed now
	else
		for _, c in CarLook.Categories do -- a category still showing the old look follows the new one
			if pick[c] == (state.look[c] or 0) then
				pick[c] = nil
			end
		end
	end
	state = s
	for _, c in CarLook.Categories do
		pick[c] = pick[c] or (s.look[c] or 0)
	end
	panel.Title.Text = "Customize · " .. s.name
	refresh()
end

-- Shops are on every plot: only their owner sees the Customize prompt.
local function hidePrompt(d: Instance)
	if d:IsA("ProximityPrompt") and d.Name == "CustomizePrompt" then
		local shop = d:FindFirstAncestor("CustomShop")
		d.Enabled = shop ~= nil and shop:GetAttribute("ShopOwner") == player.UserId
	end
end

function ShopController.Start()
	build()
	Remotes.ShopState.OnClientEvent:Connect(onState)
	local plots = workspace:WaitForChild("Dealerships")
	plots.DescendantAdded:Connect(hidePrompt)
	for _, d in plots:GetDescendants() do
		hidePrompt(d)
	end
	-- Driving off or walking away closes the panel (and undoes the preview).
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.5 or not state then
			return
		end
		acc = 0
		local car = myCar()
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not car or not car.PrimaryPart or not root
			or (root.Position - car.PrimaryPart.Position).Magnitude > cfg.UseRange
			or car.PrimaryPart.AssemblyLinearVelocity.Magnitude > cfg.MaxSpeed * 3 then
			hide()
		end
	end)
end

return ShopController
