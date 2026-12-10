-- The owner's steal alert (design doc section 5): a red banner and an alarm while someone breaks into your car.
-- The server sends StealAlert { active = true, carName, thiefName } when an attempt starts and { active = false }
-- when it ends (stolen, failed or cancelled). The sound plays only if Config.Sounds.StealAlarm is set.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local StealAlertController = {}

local banner: TextLabel
local alarm: Sound?
local shownAt = 0

local function hide()
	banner.Visible = false
	if alarm then
		alarm:Stop()
	end
end

local function onAlert(info)
	if typeof(info) ~= "table" then
		return
	end
	if not info.active then
		hide()
		return
	end
	banner.Text = ("!! %s is breaking into your %s !!"):format(tostring(info.thiefName), tostring(info.carName))
	banner.Visible = true
	if alarm then
		alarm:Play()
	end
	local at = os.clock()
	shownAt = at
	task.delay(Config.Steal.UnlockTimeout + 3, function() -- never stays up if an "off" message is lost
		if shownAt == at then
			hide()
		end
	end)
end

function StealAlertController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "StealAlert"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 9

	banner = Instance.new("TextLabel")
	banner.Name = "Banner"
	banner.AnchorPoint = Vector2.new(0.5, 0)
	banner.Position = UDim2.new(0.5, 0, 0, 60)
	banner.Size = UDim2.new(0.9, 0, 0, 44)
	banner.BackgroundColor3 = Color3.fromRGB(200, 20, 30)
	banner.TextColor3 = Color3.new(1, 1, 1)
	banner.Font = Enum.Font.GothamBold
	banner.TextScaled = true
	banner.Visible = false
	banner.Parent = gui
	Instance.new("UICorner", banner).CornerRadius = UDim.new(0, 8)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(560, 44)
	max.Parent = banner
	gui.Parent = player:WaitForChild("PlayerGui")

	if Config.Sounds.StealAlarm ~= "" then
		local sound = Instance.new("Sound")
		sound.Name = "StealAlarm"
		sound.SoundId = Config.Sounds.StealAlarm
		sound.Looped = true
		sound.Volume = 0.6
		sound.Parent = SoundService
		alarm = sound
	end

	Remotes.StealAlert.OnClientEvent:Connect(onAlert)
end

return StealAlertController
