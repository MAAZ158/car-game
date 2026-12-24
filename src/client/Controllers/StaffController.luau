-- The reception desk's "Pick a car" menu (StaffService): the cars on show in that dealership (name, rarity, floor,
-- price if for sale). Tapping one asks the server for a staff member to walk you there; the server checks it all.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Menus = require(script.Parent.Parent.Menus)

local player = Players.LocalPlayer
local StaffController = {}

local panel: Frame
local list: ScrollingFrame

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function hide()
	Menus.Close("Staff")
	panel.Visible = false
end

local function text(parent: Instance, name: string, pos: UDim2, size: UDim2, color: Color3, font: Enum.Font?): TextLabel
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

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "StaffMenu"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7
	panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.fromScale(0.85, 0.8)
	panel.BackgroundColor3 = Color3.fromRGB(14, 20, 40)
	panel.Visible = false
	panel.Parent = gui
	Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(460, 420)
	max.Parent = panel
	local title = text(panel, "Title", UDim2.fromScale(0.05, 0.03), UDim2.fromScale(0.75, 0.1), Color3.new(1, 1, 1))
	title.Text = "Pick a car"
	local close = Instance.new("TextButton")
	close.Name = "Close"
	close.AnchorPoint = Vector2.new(1, 0)
	close.Position = UDim2.fromScale(0.96, 0.03)
	close.Size = UDim2.fromScale(0.12, 0.1)
	close.BackgroundColor3 = Color3.fromRGB(90, 40, 60)
	close.TextColor3 = Color3.new(1, 1, 1)
	close.Font = Enum.Font.GothamBold
	close.TextScaled = true
	close.Text = "X"
	close.Parent = panel
	Instance.new("UICorner", close).CornerRadius = UDim.new(0, 8)
	close.Activated:Connect(hide)
	list = Instance.new("ScrollingFrame")
	list.Name = "List"
	list.Position = UDim2.fromScale(0.04, 0.16)
	list.Size = UDim2.fromScale(0.92, 0.8)
	list.BackgroundTransparency = 1
	list.BorderSizePixel = 0
	list.ScrollBarThickness = 6
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.Parent = panel
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = list
	gui.Parent = player:WaitForChild("PlayerGui")
end

local function show(menu)
	for _, c in list:GetChildren() do
		if c:IsA("GuiButton") then
			c:Destroy()
		end
	end
	panel.Title.Text = ("%s's cars"):format(menu.name)
	for i, car in menu.cars do
		local row = Instance.new("TextButton")
		row.Name = "Car" .. car.slot
		row.LayoutOrder = i
		row.Size = UDim2.new(1, -8, 0, 58)
		row.BackgroundColor3 = Color3.fromRGB(28, 40, 72)
		row.AutoButtonColor = true
		row.Text = ""
		row.Parent = list
		Instance.new("UICorner", row).CornerRadius = UDim.new(0, 8)
		text(row, "Name", UDim2.fromScale(0.04, 0.08), UDim2.fromScale(0.6, 0.48), Color3.new(1, 1, 1)).Text =
			("%s · %s"):format(car.name, car.rarity or "")
		text(row, "Floor", UDim2.fromScale(0.04, 0.58), UDim2.fromScale(0.6, 0.34), Color3.fromRGB(170, 180, 210),
			Enum.Font.Gotham).Text = ("Floor %d"):format(car.floor)
		local tag = text(row, "Sale", UDim2.fromScale(0.62, 0.2), UDim2.fromScale(0.35, 0.6),
			if car.price then Color3.fromRGB(120, 255, 140) else Color3.fromRGB(170, 180, 210))
		tag.TextXAlignment = Enum.TextXAlignment.Right
		tag.Text = if car.price then "For sale\n" .. money(car.price) else "On show"
		row.Activated:Connect(function()
			Remotes.PickCar:FireServer(menu.owner, car.slot)
			hide()
		end)
	end
	Menus.Open("Staff", hide)
	panel.Visible = true
end

function StaffController.Start()
	build()
	Remotes.StaffMenu.OnClientEvent:Connect(show)
end

return StaffController
