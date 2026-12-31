-- Headlights are the driver's choice (owner, 31 Dec): off when a car comes out, on and off with L, D-pad down or the button.
-- The server puts it on the car (attribute Headlights), LightingController lights the lamps on every screen.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Settings = require(script.Parent.Parent.Settings)

local HeadlightController = {}

local ACTION = "Headlights"
local ON, OFF = Color3.fromRGB(255, 214, 150), Color3.fromRGB(150, 150, 160)
local player = Players.LocalPlayer
local button: TextButton
local car: Model? = nil
local watch: RBXScriptConnection? = nil

local function myCar(): Model?
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	local cars = workspace:FindFirstChild("Cars")
	if not seat or not seat:IsA("VehicleSeat") or not cars then
		return nil
	end
	local node: Instance? = seat
	while node and node.Parent ~= cars do
		node = node.Parent
	end
	return node :: Model?
end

local function show()
	local on = car ~= nil and car:GetAttribute("Headlights") == true
	local hint = Settings.Get("KeyHints") and UserInputService.KeyboardEnabled and not Settings.Touch()
	button.Text = (if on then "LIGHTS ON" else "LIGHTS OFF") .. (if hint then "  [L]" else "")
	button.TextColor3 = if on then ON else OFF
	button.Visible = car ~= nil
	-- Next to the drift label (DriftController): right of it and of the spawn messages (at most 520 wide) on a PC;
	-- on a phone at the right edge above SORA, big enough for a thumb
	if Settings.Touch() then
		button.AnchorPoint, button.Position = Vector2.new(1, 0.5), UDim2.new(1, -12, 0.5, -60)
		button.Size = UDim2.fromOffset(112, 44)
	else
		button.AnchorPoint, button.Position = Vector2.zero, UDim2.new(0.5, 268, 0, 60)
		button.Size = UDim2.fromOffset(140, 30)
	end
end

local function toggle()
	if car then
		Remotes.SetHeadlights:FireServer(car:GetAttribute("Headlights") ~= true)
	end
end

local function enter(new: Model?)
	if watch then
		watch:Disconnect()
		watch = nil
	end
	ContextActionService:UnbindAction(ACTION)
	car = new
	if new then
		watch = new:GetAttributeChangedSignal("Headlights"):Connect(show)
		ContextActionService:BindAction(ACTION, function(_, state)
			if state == Enum.UserInputState.Begin then
				toggle()
			end
			return Enum.ContextActionResult.Sink
		end, false, Enum.KeyCode.L, Enum.KeyCode.DPadDown)
	end
	show()
end

function HeadlightController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn = "HeadlightHUD", false
	button = Instance.new("TextButton")
	button.Name = "HeadlightButton"
	button.Font, button.TextSize = Enum.Font.GothamBold, 15
	button.BackgroundColor3, button.BackgroundTransparency = Color3.fromRGB(15, 10, 25), 0.35
	button.Visible = false
	button.Selectable = false -- never catches the gamepad while driving
	Instance.new("UICorner", button).CornerRadius = UDim.new(0, 8)
	button.Activated:Connect(toggle)
	button.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	Settings.OnChanged(show)
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.2 then
			return
		end
		acc = 0
		local now = myCar()
		if now ~= car then
			enter(now)
		end
	end)
end

return HeadlightController
