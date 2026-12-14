-- One-time hint for new players (PHASE9_PLAN.md §1): "New here? Open SORA → Guide", beside the SORA button, once
-- the beginner car is picked, only if the player has never opened a guide and never seen the hint (data GuideHint).
-- Tapping it opens SORA on the Guide app. Shown once per player ever: SeenGuide("hint") saves it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Settings = require(script.Parent.Parent.Settings)
local Ui = require(script.Parent.Parent.Pad.Ui)
local PadController = require(script.Parent.PadController)

local SHOW_FOR = 12 -- s

local GuideHintController = {}
local player = Players.LocalPlayer

local function show()
	local pad = player:WaitForChild("PlayerGui"):WaitForChild("Pad", 30)
	local button = pad and pad:WaitForChild("OpenSora", 10) :: GuiObject?
	if not button then
		return
	end
	Settings.GuideHint = true
	Remotes.SeenGuide:FireServer("hint")

	local hint = Ui.button(pad, "New here? Open SORA → 📖 Guide", Color3.fromRGB(80, 30, 110), 20)
	hint.Name = "GuideHint"
	hint.Size = UDim2.fromOffset(260, 54)
	local stroke = Instance.new("UIStroke")
	stroke.Color = Ui.ACCENT
	stroke.Thickness = 2
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Parent = hint
	-- Beside the button, on the side facing the middle of the screen (the left-handed setting moves the button).
	local function place()
		local left = button.AbsolutePosition.X < pad.AbsoluteSize.X / 2
		local y = button.AbsolutePosition.Y + button.AbsoluteSize.Y / 2
		hint.AnchorPoint = Vector2.new(if left then 0 else 1, 0.5)
		hint.Position = if left then UDim2.fromOffset(button.AbsolutePosition.X + button.AbsoluteSize.X + 10, y)
			else UDim2.fromOffset(button.AbsolutePosition.X - 10, y)
	end
	place()
	local moved = button:GetPropertyChangedSignal("AbsolutePosition"):Connect(place)
	local function done()
		moved:Disconnect()
		hint:Destroy()
	end
	hint.Activated:Connect(function()
		done()
		PadController.OpenApp("Guide")
	end)
	task.delay(SHOW_FOR, function()
		if hint.Parent then
			done()
		end
	end)
end

function GuideHintController.Start()
	while player:GetAttribute("HasPickedBeginner") ~= true do -- nil while loading, false until the pick
		player:GetAttributeChangedSignal("HasPickedBeginner"):Wait()
	end
	while not Settings.Loaded do
		task.wait(0.5)
	end
	if not Settings.GuideHint and next(Settings.GuideSeen) == nil then
		task.wait(3) -- let the arrival settle first
		show()
	end
end

return GuideHintController
