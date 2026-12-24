-- First join: full-screen pick of 1 of the 3 beginner cars (with their stats). Shown while the player attribute
-- HasPickedBeginner (set by DataService on load) is false; closes when the server saves the pick.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarValue = require(ReplicatedStorage.Shared.CarValue)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local BeginnerPickController = {}

local function label(parent, text, size, position, bold)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.Size = size
	l.Position = position
	l.Text = text
	l.TextScaled = true
	l.TextColor3 = Color3.new(1, 1, 1)
	l.Font = bold and Enum.Font.GothamBold or Enum.Font.Gotham
	l.Parent = parent
	return l
end

local function build(): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = "BeginnerPick"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 10

	local dim = Instance.new("Frame")
	dim.Size = UDim2.fromScale(1, 1)
	dim.BackgroundColor3 = Color3.fromRGB(10, 5, 20)
	dim.BackgroundTransparency = 0.25
	dim.Parent = gui
	label(dim, "Pick your first car", UDim2.fromScale(0.8, 0.09), UDim2.fromScale(0.1, 0.05), true)

	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Size = UDim2.fromScale(0.92, 0.76)
	row.Position = UDim2.fromScale(0.04, 0.18)
	row.Parent = dim
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Padding = UDim.new(0.02, 0)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = row

	local beginners = {}
	for _, car in CarCatalog do
		if car.IsBeginner then
			table.insert(beginners, car)
		end
	end
	table.sort(beginners, function(a, b)
		return a.BaseValue < b.BaseValue
	end)

	local buttons = {}
	local busy = false
	for i, car in beginners do
		local card = Instance.new("Frame")
		card.Name = car.Id
		card.LayoutOrder = i
		card.Size = UDim2.fromScale(0.31, 1)
		card.BackgroundColor3 = Color3.fromRGB(35, 20, 55)
		card.Parent = row
		Instance.new("UICorner", card).CornerRadius = UDim.new(0.04, 0)

		label(card, car.Name, UDim2.fromScale(0.9, 0.12), UDim2.fromScale(0.05, 0.04), true)
		label(card, "Value: " .. CarValue.Money(car.BaseValue), UDim2.fromScale(0.9, 0.07), UDim2.fromScale(0.05, 0.16)).TextColor3 = Color3.fromRGB(170, 170, 190)
		local stats = label(card, ("Top speed: %d km/h\n0-100: %.1f s\nHandling: %d/10\nBraking: %d/10\nWeight: %d kg\nDrift: %d/10"):format(
			car.TopSpeed, car.Acceleration, car.Handling, car.Braking, car.Weight, car.DriftAbility),
			UDim2.fromScale(0.86, 0.5), UDim2.fromScale(0.07, 0.26))
		stats.TextXAlignment = Enum.TextXAlignment.Left

		local pick = Instance.new("TextButton")
		pick.Name = "Pick"
		pick.Size = UDim2.fromScale(0.8, 0.14)
		pick.Position = UDim2.fromScale(0.1, 0.81)
		pick.BackgroundColor3 = Color3.fromRGB(0, 170, 210)
		pick.TextColor3 = Color3.new(1, 1, 1)
		pick.Font = Enum.Font.GothamBold
		pick.TextScaled = true
		pick.Text = "Pick"
		pick.Parent = card
		Instance.new("UICorner", pick).CornerRadius = UDim.new(0.2, 0)
		local minSize = Instance.new("UISizeConstraint") -- big enough to tap on a phone
		minSize.MinSize = Vector2.new(0, 44)
		minSize.Parent = pick
		table.insert(buttons, pick)

		pick.Activated:Connect(function()
			if busy then
				return
			end
			busy = true
			for _, b in buttons do
				b.Text = b == pick and "Saving..." or ""
			end
			Remotes.PickBeginnerCar:FireServer(car.Id)
			task.delay(5, function() -- server didn't save (e.g. data not loaded yet): allow another try
				if gui.Parent then
					busy = false
					for _, b in buttons do
						b.Text = "Pick"
					end
				end
			end)
		end)
	end
	return gui
end

function BeginnerPickController.Start()
	-- Loops so the pick shows again after a Studio data reset (dev panel) sets the attribute back to false.
	while true do
		while player:GetAttribute("HasPickedBeginner") ~= false do -- nil until the data finishes loading
			player:GetAttributeChangedSignal("HasPickedBeginner"):Wait()
		end
		local gui = build()
		gui.Parent = player:WaitForChild("PlayerGui")
		player:GetAttributeChangedSignal("HasPickedBeginner"):Wait()
		gui:Destroy()
	end
end

return BeginnerPickController
