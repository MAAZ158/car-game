-- TEMPORARY (Phase 1 only, removed in Phase 2): one button per CarCatalog car to spawn a test car.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local TestCarPicker = {}

function TestCarPicker.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "TestCarPicker"
	gui.ResetOnSpawn = false

	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromOffset(150, 0)
	frame.AutomaticSize = Enum.AutomaticSize.Y
	frame.Position = UDim2.new(0, 10, 0.5, 0)
	frame.AnchorPoint = Vector2.new(0, 0.5)
	frame.BackgroundTransparency = 0.4
	frame.BackgroundColor3 = Color3.fromRGB(15, 10, 25)
	frame.Parent = gui
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 4)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = frame

	local ids = {}
	for id in CarCatalog do
		table.insert(ids, id)
	end
	table.sort(ids, function(a, b)
		return CarCatalog[a].TopSpeed < CarCatalog[b].TopSpeed or (CarCatalog[a].TopSpeed == CarCatalog[b].TopSpeed and a < b)
	end)
	for i, id in ids do
		local car = CarCatalog[id]
		local button = Instance.new("TextButton")
		button.Name = id
		button.LayoutOrder = i
		button.Size = UDim2.new(1, 0, 0, 28)
		button.BackgroundColor3 = Color3.fromRGB(40, 20, 60)
		button.TextColor3 = Color3.fromRGB(0, 230, 255)
		button.Text = ("%s (%s)"):format(car.Name, car.Rarity)
		button.TextScaled = true
		button.Parent = frame
		button.Activated:Connect(function()
			Remotes.RequestTestCar:FireServer(id)
		end)
	end
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	-- Hide while driving so it doesn't cover the chassis's touch steering buttons.
	game:GetService("RunService").Heartbeat:Connect(function()
		local humanoid = Players.LocalPlayer.Character and Players.LocalPlayer.Character:FindFirstChildOfClass("Humanoid")
		gui.Enabled = not (humanoid and humanoid.SeatPart)
	end)
end

return TestCarPicker
