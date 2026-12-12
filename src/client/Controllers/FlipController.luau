-- "Flip car [R]": shown while the car you drive is tilted more than Flip.TiltDeg (or upside down) and has been nearly
-- stopped (< Flip.MaxSpeed) for Flip.ShowAfter s. Button or R asks the server (VehicleService), which checks it all
-- again, rolls the car upright and lifts it. Bigger button on touch screens.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local Settings = require(script.Parent.Parent.Settings)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local FlipController = {}

local button: TextButton
local stuckSince: number? = nil
local shown = false

local function flip()
	if shown then
		Remotes.FlipCar:FireServer()
	end
end

-- The car you're driving, if you sit in its driver seat.
local function myCar(): BasePart?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	if not seat or not seat:IsA("VehicleSeat") then
		return nil
	end
	local cars = workspace:FindFirstChild("Cars")
	local node: Instance? = seat
	while node and node.Parent ~= cars do
		node = node.Parent
	end
	return node and (node :: Model).PrimaryPart
end

local function setShown(on: boolean)
	if on == shown then
		return
	end
	shown = on
	button.Visible = on
	if on then
		ContextActionService:BindAction("FlipCar", function(_, state)
			if state == Enum.UserInputState.Begin then
				flip()
			end
			return Enum.ContextActionResult.Sink
		end, false, Enum.KeyCode.R)
	else
		ContextActionService:UnbindAction("FlipCar")
	end
end

local function update()
	local cfg = Config.Flip
	local primary = myCar()
	local stuck = primary ~= nil and primary.AssemblyLinearVelocity.Magnitude < cfg.MaxSpeed
		and primary.CFrame.UpVector.Y < math.cos(math.rad(cfg.TiltDeg))
		and not (primary.Parent :: Model):GetAttribute("Flipping")
	if not stuck then
		stuckSince = nil
	else
		stuckSince = stuckSince or os.clock()
	end
	setShown(stuckSince ~= nil and os.clock() - stuckSince >= cfg.ShowAfter)
end

function FlipController.Start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "FlipCar"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7
	local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	button = Instance.new("TextButton")
	button.Name = "Flip"
	button.AnchorPoint = Vector2.new(0.5, 1)
	button.Position = UDim2.new(0.5, 0, 0.78, 0)
	button.Size = if touch then UDim2.fromOffset(240, 96) else UDim2.fromOffset(180, 56)
	button.Text = if touch then "Flip car" else "Flip car [R]"
	button.TextScaled = true
	button.Font = Enum.Font.GothamBold
	button.TextColor3 = Color3.new(1, 1, 1)
	button.BackgroundColor3 = Color3.fromRGB(230, 130, 20)
	button.Visible = false
	button.Parent = gui
	Instance.new("UICorner", button).CornerRadius = UDim.new(0, 12)
	button.Activated:Connect(flip)
	gui.Parent = player:WaitForChild("PlayerGui")
	Settings.OnChanged(function(s)
		local scale = if touch then s.ButtonSize else 1
		button.Size = if touch then UDim2.fromOffset(240 * scale, 96 * scale) else UDim2.fromOffset(180, 56)
		button.Text = if touch or not s.KeyHints then "Flip car" else "Flip car [R]"
	end)

	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc >= 0.1 then
			acc = 0
			update()
		end
	end)
end

return FlipController
