-- Garage menu (opened by the server when you use your garage terminal), Notify toasts, and hiding the
-- garage prompts of dealerships that aren't yours.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local GarageController = {}

local gui: ScreenGui
local panel: Frame
local list: ScrollingFrame
local toast: TextLabel

local function close()
	panel.Visible = false
end

local function textButton(parent, text, height, color)
	local b = Instance.new("TextButton")
	b.Size = UDim2.new(1, 0, 0, height)
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 10), UDim.new(0, 10)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
	pad.Parent = b
	return b
end

local function open(cars)
	for _, child in list:GetChildren() do
		if child:IsA("GuiButton") or child:IsA("TextLabel") then
			child:Destroy()
		end
	end
	if #cars == 0 then
		local l = Instance.new("TextLabel")
		l.Size = UDim2.new(1, 0, 0, 40)
		l.BackgroundTransparency = 1
		l.TextColor3 = Color3.new(1, 1, 1)
		l.TextScaled = true
		l.Text = "No cars yet."
		l.Parent = list
	end
	table.sort(cars, function(a, b)
		return (CarCatalog[a.carId] and CarCatalog[a.carId].BaseValue or 0) < (CarCatalog[b.carId] and CarCatalog[b.carId].BaseValue or 0)
	end)
	for _, entry in cars do
		local car = CarCatalog[entry.carId]
		if car then
			local tag = if entry.stolen then "  - STOLEN" elseif entry.out then "  - OUT" else ""
			local b = textButton(list, ("%s  (%s)%s"):format(car.Name, car.Rarity, tag), 52,
				if entry.stolen then Color3.fromRGB(110, 25, 35) else Color3.fromRGB(40, 25, 65))
			b.Name = entry.carId
			b.TextXAlignment = Enum.TextXAlignment.Left
			b.Activated:Connect(function()
				Remotes.SpawnOwnedCar:FireServer(entry.uuid)
				close()
			end)
		end
	end
	panel.Visible = true
end

local function showToast(text: string)
	toast.Text = text
	toast.Visible = true
	local shown = text
	task.delay(3, function()
		if toast.Text == shown then
			toast.Visible = false
		end
	end)
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "Garage"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 5

	panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.fromScale(0.9, 0.8)
	panel.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	panel.Visible = false
	panel.Parent = gui
	Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint") -- phone: most of the screen; PC: a compact panel
	max.MaxSize = Vector2.new(420, 460)
	max.Parent = panel

	local title = Instance.new("TextLabel")
	title.BackgroundTransparency = 1
	title.Size = UDim2.new(1, -20, 0, 40)
	title.Position = UDim2.fromOffset(10, 8)
	title.Text = "Your garage"
	title.TextScaled = true
	title.Font = Enum.Font.GothamBold
	title.TextColor3 = Color3.new(1, 1, 1)
	title.Parent = panel

	list = Instance.new("ScrollingFrame")
	list.BackgroundTransparency = 1
	list.Position = UDim2.fromOffset(10, 56)
	list.Size = UDim2.new(1, -20, 1, -126)
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.ScrollBarThickness = 6
	list.Parent = panel
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.Parent = list

	local closeButton = textButton(panel, "Close", 52, Color3.fromRGB(90, 40, 60))
	closeButton.Name = "Close"
	closeButton.Size = UDim2.new(1, -20, 0, 52)
	closeButton.Position = UDim2.new(0, 10, 1, -62)
	closeButton.Activated:Connect(close)

	toast = Instance.new("TextLabel")
	toast.Name = "Toast"
	toast.AnchorPoint = Vector2.new(0.5, 0)
	toast.Position = UDim2.new(0.5, 0, 0, 12)
	toast.Size = UDim2.fromOffset(420, 40)
	toast.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	toast.BackgroundTransparency = 0.2
	toast.TextColor3 = Color3.new(1, 1, 1)
	toast.TextScaled = true
	toast.Font = Enum.Font.GothamBold
	toast.Visible = false
	toast.Parent = gui
	Instance.new("UICorner", toast).CornerRadius = UDim.new(0, 8)
	local toastMax = Instance.new("UISizeConstraint")
	toastMax.MaxSize = Vector2.new(420, 40)
	toastMax.Parent = toast

	gui.Parent = player:WaitForChild("PlayerGui")
end

-- Only your own dealership's garage prompt is usable; the server marks each with its owner.
local function watchPrompt(prompt: Instance)
	if not prompt:IsA("ProximityPrompt") or prompt.Name ~= "GaragePrompt" then
		return
	end
	local function refresh()
		prompt.Enabled = prompt:GetAttribute("OwnerUserId") == player.UserId
	end
	prompt:GetAttributeChangedSignal("OwnerUserId"):Connect(refresh)
	refresh()
end

function GarageController.Start()
	build()
	Remotes.OpenGarage.OnClientEvent:Connect(open)
	Remotes.Notify.OnClientEvent:Connect(showToast)
	local folder = workspace:WaitForChild("Dealerships", 30)
	if folder then
		folder.DescendantAdded:Connect(watchPrompt) -- streamed in later
		for _, d in folder:GetDescendants() do
			watchPrompt(d)
		end
	end
end

return GarageController
