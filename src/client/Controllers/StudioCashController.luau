-- Studio playtests only: a small "+$10,000" test cash button. Never created in a live game.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local StudioCashController = {}

function StudioCashController.Start()
	if not RunService:IsStudio() then
		return
	end
	local Config = require(ReplicatedStorage.Shared.Config)
	local Remotes = require(ReplicatedStorage.Shared.Remotes)

	local gui = Instance.new("ScreenGui")
	gui.Name = "StudioCash"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 20
	local b = Instance.new("TextButton")
	b.Name = "AddCash"
	b.AnchorPoint = Vector2.new(1, 0)
	b.Position = UDim2.new(1, -10, 0, 60)
	b.Size = UDim2.fromOffset(110, 30)
	b.BackgroundColor3 = Color3.fromRGB(30, 90, 40)
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = ("+$%d (Studio)"):format(Config.Studio.TestCashAmount)
	b.Parent = gui
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 6)
	b.Activated:Connect(function()
		Remotes.StudioAddCash:FireServer()
	end)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

return StudioCashController
