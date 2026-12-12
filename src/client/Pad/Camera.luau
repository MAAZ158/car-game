-- SORA Camera app (PHASE8_PLAN.md §12): photo mode, on this client only. The camera orbits your car (or you, on
-- foot) within Config.Photo.MaxDistance studs, every HUD is hidden, and a filter can be picked; players take the
-- screenshot with their own device. Drag (mouse, touch or the right stick) to orbit; wheel / pinch to zoom. A tap
-- shows the hidden controls again. Not during a chase or a Hot contract (one starting ends photo mode), and only
-- below Config.Photo.MaxSpeed studs/s. Exit (button, gamepad B, or opening another menu) puts everything back.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local Menus = require(script.Parent.Parent.Menus)
local Ui = require(script.Parent.Ui)

local cfg = Config.Photo
local player = Players.LocalPlayer
local Camera = { Name = "Camera", Icon = "📷" }

local FILTERS = {
	{ name = "None" },
	{ name = "Warm", tint = Color3.fromRGB(255, 232, 205), sat = 0.15, contrast = 0.05 },
	{ name = "Cool", tint = Color3.fromRGB(205, 225, 255), sat = 0, contrast = 0.05 },
	{ name = "Black & white", sat = -1, contrast = 0.15 },
	{ name = "Vivid", sat = 0.5, contrast = 0.2 },
}

local ctx
local active: any = nil -- photo mode state while on

-- What the camera orbits: the car you're in, else your character.
local function target(): BasePart?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	local cars = workspace:FindFirstChild("Cars")
	local model = seat and seat:FindFirstAncestorWhichIsA("Model")
	while model and model.Parent ~= cars do
		model = model:FindFirstAncestorWhichIsA("Model")
	end
	if model and model.PrimaryPart then
		return model.PrimaryPart
	end
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

function Camera.Blocked(): string?
	if player:GetAttribute("InChase") then
		return "No photo mode during a chase."
	elseif player:GetAttribute("HotContract") then
		return "No photo mode during a Hot contract."
	end
	local part = target()
	if not part then
		return "Nothing to take a photo of right now."
	elseif part.AssemblyLinearVelocity.Magnitude > cfg.MaxSpeed then
		return ("Stop first (photo mode needs under %d studs/s)."):format(cfg.MaxSpeed)
	end
	return nil
end

local stop

local function applyFilter()
	local f = FILTERS[active.filter]
	local effect = active.effect :: ColorCorrectionEffect
	effect.Enabled = f.name ~= "None"
	effect.TintColor = f.tint or Color3.new(1, 1, 1)
	effect.Saturation = f.sat or 0
	effect.Contrast = f.contrast or 0
	active.filterButton.Text = "Filter: " .. f.name
end

local function buildGui()
	local gui = Instance.new("ScreenGui")
	gui.Name = "PhotoMode"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 40
	local bar = Instance.new("Frame")
	bar.Name = "Bar"
	bar.AnchorPoint = Vector2.new(0.5, 1)
	bar.Position = UDim2.new(0.5, 0, 1, -16)
	bar.Size = UDim2.new(0.9, 0, 0, 96)
	bar.BackgroundColor3 = Ui.BG
	bar.BackgroundTransparency = 0.25
	bar.Parent = gui
	Instance.new("UICorner", bar).CornerRadius = UDim.new(0, 12)
	local size = Instance.new("UISizeConstraint")
	size.MaxSize = Vector2.new(760, 96)
	size.Parent = bar
	local hint = Ui.label(bar, "Drag to orbit · wheel or pinch to zoom · screenshot with your device", 16)
	hint.Name = "Hint"
	hint.Font = Enum.Font.Gotham
	hint.Size = UDim2.new(1, -16, 0.36, 0)
	hint.Position = UDim2.new(0, 8, 0, 4)
	local buttons = {
		{ "Filter", "Filter: None", Ui.CARD },
		{ "Hide", "Hide controls", Ui.CARD },
		{ "Exit", "Exit photo mode", Color3.fromRGB(110, 40, 60) },
	}
	local made = {}
	for i, b in buttons do
		local button = Ui.button(bar, b[2], b[3], 20)
		button.Name = b[1]
		button.Size = UDim2.new(1 / 3, -12, 0.5, 0)
		button.Position = UDim2.new((i - 1) / 3, 6, 0.44, 0)
		made[b[1]] = button
	end
	gui.Parent = player:WaitForChild("PlayerGui")
	return gui, bar, made
end

local function start()
	local part = target()
	local cam = workspace.CurrentCamera
	if not part or not cam then
		return
	end
	local focus = part.Position + Vector3.new(0, 2, 0)
	local offset = cam.CFrame.Position - focus
	if offset.Magnitude < 0.1 then
		offset = Vector3.new(0, 4, 12)
	end
	active = {
		part = part, camType = cam.CameraType, subject = cam.CameraSubject, fov = cam.FieldOfView, guis = {},
		filter = 1, dist = math.clamp(offset.Magnitude, cfg.MinDistance, cfg.MaxDistance),
		yaw = math.atan2(offset.X, offset.Z), pitch = math.clamp(math.asin(offset.Unit.Y), -0.15, 1.3),
		conns = {}, drag = nil, stick = Vector2.zero,
	}
	for _, g in player.PlayerGui:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled then
			g.Enabled = false
			table.insert(active.guis, g)
		end
	end
	active.touch = GuiService.TouchControlsEnabled
	GuiService.TouchControlsEnabled = false -- thumbstick and jump button
	active.core = StarterGui:GetCoreGuiEnabled(Enum.CoreGuiType.All)
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, false)
	local gui, bar, buttons = buildGui()
	active.gui, active.bar, active.filterButton = gui, bar, buttons.Filter
	active.effect = Instance.new("ColorCorrectionEffect")
	active.effect.Name = "PhotoFilter"
	active.effect.Parent = cam -- on this client only
	applyFilter()
	buttons.Filter.Activated:Connect(function()
		active.filter = active.filter % #FILTERS + 1
		applyFilter()
	end)
	buttons.Hide.Activated:Connect(function()
		bar.Visible = false
	end)
	buttons.Exit.Activated:Connect(function()
		stop()
	end)

	cam.CameraType = Enum.CameraType.Scriptable
	RunService:BindToRenderStep("SoraPhoto", Enum.RenderPriority.Camera.Value + 1, function(dt)
		if not active.part.Parent then
			stop()
			return
		end
		active.yaw -= active.stick.X * dt * 2.5
		active.pitch = math.clamp(active.pitch + active.stick.Y * dt * 2, -0.15, 1.3)
		local f = active.part.Position + Vector3.new(0, 2, 0)
		local dir = Vector3.new(math.sin(active.yaw) * math.cos(active.pitch), math.sin(active.pitch),
			math.cos(active.yaw) * math.cos(active.pitch))
		cam.CFrame = CFrame.lookAt(f + dir * active.dist, f)
	end)

	local conns = active.conns
	-- HUDs that appear while photo mode is on (touch controls after a device change, a menu built late) stay hidden too.
	table.insert(conns, player.PlayerGui.ChildAdded:Connect(function(g)
		if g:IsA("ScreenGui") and g ~= gui and g.Enabled then
			g.Enabled = false
			table.insert(active.guis, g)
		end
	end))
	local function zoom(by: number)
		active.dist = math.clamp(active.dist + by, cfg.MinDistance, cfg.MaxDistance)
	end
	-- Orbit by the change in pointer position since the last event (not input.Delta, which not every source fills).
	local function dragTo(input: InputObject)
		local drag = active.drag
		if not drag or (input.UserInputType == Enum.UserInputType.Touch and input ~= drag.input) then
			return
		end
		local delta = input.Position - drag.last
		drag.last = input.Position
		active.yaw -= delta.X * 0.008
		active.pitch = math.clamp(active.pitch + delta.Y * 0.006, -0.15, 1.3)
		drag.moved += Vector2.new(delta.X, delta.Y).Magnitude
	end
	table.insert(conns, UserInputService.InputBegan:Connect(function(input, processed)
		local t = input.UserInputType
		if not processed and (t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.MouseButton2
			or t == Enum.UserInputType.Touch) then
			active.drag = { input = input, moved = 0, last = input.Position }
		elseif t == Enum.UserInputType.MouseMovement then
			dragTo(input) -- some input sources report mouse moves as a begin, not a change
		end
	end))
	table.insert(conns, UserInputService.InputChanged:Connect(function(input)
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseWheel then
			zoom(-input.Position.Z * 3)
		elseif t == Enum.UserInputType.Gamepad1 and input.KeyCode == Enum.KeyCode.Thumbstick2 then
			local v = Vector2.new(input.Position.X, input.Position.Y)
			active.stick = if v.Magnitude > 0.15 then v else Vector2.zero
		elseif t == Enum.UserInputType.MouseMovement or t == Enum.UserInputType.Touch then
			dragTo(input)
		end
	end))
	table.insert(conns, UserInputService.InputEnded:Connect(function(input)
		local drag = active.drag
		if drag and (input == drag.input or input.UserInputType == drag.input.UserInputType) then
			active.drag = nil
			if drag.moved < 8 then
				bar.Visible = true -- a tap shows the controls again
			end
		end
	end))
	table.insert(conns, UserInputService.TouchPinch:Connect(function(_, scale, velocity, state)
		if state == Enum.UserInputState.Change then
			zoom(-velocity * 2)
		end
	end))
	for _, attr in { "InChase", "HotContract" } do
		table.insert(conns, player:GetAttributeChangedSignal(attr):Connect(function()
			if player:GetAttribute(attr) then
				stop()
			end
		end))
	end
	ContextActionService:BindActionAtPriority("SoraPhotoExit", function(_, state)
		if state == Enum.UserInputState.Begin then
			stop()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value, Enum.KeyCode.ButtonB)
	Menus.Open("Photo", function()
		stop()
	end)
end

function stop()
	if not active then
		return
	end
	local state = active
	active = nil
	Menus.Close("Photo")
	RunService:UnbindFromRenderStep("SoraPhoto")
	ContextActionService:UnbindAction("SoraPhotoExit")
	for _, c in state.conns do
		c:Disconnect()
	end
	local cam = workspace.CurrentCamera
	if cam then
		cam.CameraType = state.camType
		cam.CameraSubject = state.subject
		cam.FieldOfView = state.fov
	end
	state.effect:Destroy()
	state.gui:Destroy()
	for _, g in state.guis do
		if g.Parent then
			g.Enabled = true
		end
	end
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, state.core)
	GuiService.TouchControlsEnabled = state.touch
end
Camera.Stop = stop

function Camera.IsOn(): boolean
	return active ~= nil
end

function Camera.Init(c)
	ctx = c
end

function Camera.Show()
	Ui.clear(ctx.page)
	local no = Camera.Blocked()
	if no then
		local l = Ui.label(ctx.page, no, 22)
		l.Name = "Blocked"
		l.Size = UDim2.new(1, -10, 0, ctx.rowHeight())
		return
	end
	ctx.close()
	start()
end

return Camera
