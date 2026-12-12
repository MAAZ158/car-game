-- Your cash in a screen corner, with a short "+$X" / "-$X" pop when it changes. Reads leaderstats.Cash (DataService).
-- PC: top left (the mini map is bottom left). Touch (phone, tablet): under the mini map (top left); the drift hint
-- uses the spot right of the map and DriftController's touch button sits below this.
-- Menus (DisplayOrder 7) and the mini map (5) draw over it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local Settings = require(script.Parent.Parent.Settings)

local player = Players.LocalPlayer
local CashController = {}

local function money(n: number): string
	local s = tostring(math.floor(math.abs(n)))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

function CashController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Cash"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 4

	local box = Instance.new("TextLabel")
	box.Name = "Counter"
	box.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	box.BackgroundTransparency = 0.2
	box.TextColor3 = Color3.fromRGB(120, 255, 140)
	box.Font = Enum.Font.GothamBlack
	box.TextScaled = true
	box.Parent = gui
	Instance.new("UICorner", box).CornerRadius = UDim.new(0, 8)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 8), UDim.new(0, 8)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 4), UDim.new(0, 4)
	pad.Parent = box
	gui.Parent = player:WaitForChild("PlayerGui")

	local function place()
		local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
		local map = Settings.MapSize()
		box.Size = UDim2.fromOffset(if touch then math.max(map, 120) else 160, if touch then 26 else 36)
		box.Position = UDim2.fromOffset(if touch then 8 else 12, if touch then map + 14 else 8)
	end
	Settings.OnChanged(place)
	UserInputService:GetPropertyChangedSignal("TouchEnabled"):Connect(place) -- same triggers as the mini map
	UserInputService:GetPropertyChangedSignal("KeyboardEnabled"):Connect(place)

	local cash = player:WaitForChild("leaderstats"):WaitForChild("Cash") :: IntValue
	local last = cash.Value
	box.Text = money(last)
	cash.Changed:Connect(function(value)
		local diff = value - last
		last = value
		box.Text = money(value)
		if diff == 0 then
			return
		end
		-- The pop: beside the counter, floats up and fades.
		local popLabel = box:Clone()
		popLabel.Name = "Pop"
		popLabel.BackgroundTransparency = 1
		popLabel.Text = (if diff > 0 then "+" else "-") .. money(diff)
		popLabel.TextColor3 = if diff > 0 then Color3.fromRGB(120, 255, 140) else Color3.fromRGB(255, 90, 90)
		popLabel.TextStrokeTransparency = 0.4
		popLabel.Position = box.Position + UDim2.fromOffset(box.Size.X.Offset + 4, 0)
		popLabel.Parent = gui
		local tween = TweenService:Create(popLabel, TweenInfo.new(1.4), { Position = popLabel.Position - UDim2.fromOffset(0, 6),
			TextTransparency = 1, TextStrokeTransparency = 1 })
		tween.Completed:Connect(function()
			popLabel:Destroy()
		end)
		tween:Play()
	end)
end

return CashController
