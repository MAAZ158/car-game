-- Cinematic free camera for recording reels. Toggled with F7, in Studio also from the dev panel ("Cam" row).
-- In live servers only for the place's owner and Config.FreeCamUsers. Your character stands still while it's on, and
-- the car you sit in ignores the keys (it rolls out). Another test window can drive while you film.
--
-- Keys while on:
--   W/A/S/D move · E/Q up/down · hold right mouse to look · Shift faster · Ctrl slower · mouse wheel = speed
--   Z/X zoom in/out (FOV) · R level the camera and reset zoom · Space freeze/unfreeze
--   H hide/show ALL UI · F follow the next car (again = next car, G = stop following; wheel = distance)
--   C cinematic view: circles the followed car, else yours, else the nearest (C or any moving key ends it)
--   1 / 2 save point A / B · P glide from A to B (time set in the panel)
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local Config = require(game:GetService("ReplicatedStorage").Shared.Config)

local player = Players.LocalPlayer
local FreeCam = {}
local ALLOWED = RunService:IsStudio() or table.find(Config.FreeCamUsers, player.UserId) ~= nil
	or (game.CreatorType == Enum.CreatorType.User and game.CreatorId == player.UserId)

local ACTION = "DevFreeCam"
local KEYS = {
	Enum.KeyCode.W, Enum.KeyCode.A, Enum.KeyCode.S, Enum.KeyCode.D, Enum.KeyCode.E, Enum.KeyCode.Q,
	Enum.KeyCode.Z, Enum.KeyCode.X, Enum.KeyCode.R, Enum.KeyCode.H, Enum.KeyCode.F, Enum.KeyCode.G,
	Enum.KeyCode.Space, Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.P, Enum.KeyCode.C,
	Enum.KeyCode.LeftShift, Enum.KeyCode.LeftControl, Enum.KeyCode.Up, Enum.KeyCode.Down,
}

FreeCam.Smoothness = 2 -- 1 snappy, 2 smooth, 3 drone (panel cycles it)
FreeCam.GlideSeconds = 6
FreeCam.OnChanged = nil :: ((on: boolean) -> ())?
-- Set by CarBeautyController: one frame of its showcase camera round the model; nil model = over, blur off
FreeCam.Showcase = nil :: ((camera: Camera, model: Model?, s: { since: number, angle: number }?) -> ())?

local on = false
local held: { [Enum.KeyCode]: boolean } = {}
local pos = Vector3.zero
local yaw, pitch = 0, 0
local vel = Vector3.zero
local targetYaw, targetPitch = 0, 0
local fov, targetFov = 70, 70
local baseSpeed = 60
local frozen = false
local uiHidden = false
local hiddenGuis: { ScreenGui } = {}
local follow: Model? = nil
local followDist, followHeight = 22, 6
local points: { [number]: { cf: CFrame, fov: number } } = {}
local cine: { model: Model, since: number, angle: number }? = nil
local glide: { from: CFrame, to: CFrame, f0: number, f1: number, t: number, dur: number }? = nil
local saved: { cameraType: Enum.CameraType, fov: number, walk: number?, jump: number? }? = nil

local function rate(): number
	return ({ 18, 7, 3 })[FreeCam.Smoothness] or 7
end

local function humanoid(): Humanoid?
	local c = player.Character
	return c and c:FindFirstChildOfClass("Humanoid")
end

local function setUiHidden(hide: boolean)
	if hide == uiHidden then
		return
	end
	uiHidden = hide
	local pg = player:FindFirstChildOfClass("PlayerGui")
	if hide then
		table.clear(hiddenGuis)
		if pg then
			for _, g in pg:GetChildren() do
				if g:IsA("ScreenGui") and g.Enabled then
					g.Enabled = false
					table.insert(hiddenGuis, g)
				end
			end
		end
	else
		for _, g in hiddenGuis do
			if g.Parent then
				g.Enabled = true
			end
		end
		table.clear(hiddenGuis)
	end
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, Enum.CoreGuiType.All, not hide)
end

-- every car: a Model holding a VehicleSeat; driven cars first, then by distance to the camera
local function cars(): { Model }
	local list = {}
	for _, seat in workspace:GetDescendants() do
		if seat:IsA("VehicleSeat") then
			local m = seat:FindFirstAncestorWhichIsA("Model")
			while m and m.Parent ~= workspace and m.Parent and m.Parent:IsA("Model") do
				m = m.Parent :: Model
			end
			if m and not table.find(list, m) then
				table.insert(list, m)
			end
		end
	end
	table.sort(list, function(a, b)
		local sa = a:FindFirstChildWhichIsA("VehicleSeat", true)
		local sb = b:FindFirstChildWhichIsA("VehicleSeat", true)
		local da, db = sa and sa.Occupant ~= nil, sb and sb.Occupant ~= nil
		if da ~= db then
			return da
		end
		return (a:GetPivot().Position - pos).Magnitude < (b:GetPivot().Position - pos).Magnitude
	end)
	return list
end

local function nextFollow()
	local list = cars()
	if #list == 0 then
		return
	end
	local i = follow and table.find(list, follow) or 0
	follow = list[(i % #list) + 1]
end

local function endCine()
	if cine then
		cine, targetFov = nil, 70
		if FreeCam.Showcase then
			FreeCam.Showcase(workspace.CurrentCamera, nil)
		end
	end
end

local function startCine()
	local h = humanoid()
	local seat = h and h.SeatPart
	local model = follow or (seat and seat:IsA("VehicleSeat") and seat:FindFirstAncestorWhichIsA("Model")) or cars()[1]
	if model and model.PrimaryPart and FreeCam.Showcase then
		local from = model.PrimaryPart.CFrame:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position)
		glide = nil
		cine = { model = model, since = os.clock(), angle = math.atan2(from.X, from.Z) }
	end
end

-- The car you sit in ignores the keys while the free cam is on (A-Chassis's own switch; DriftController asks IsOn)
local function blockCar(block: boolean)
	for _, ui in player.PlayerGui:GetChildren() do
		local value = ui.Name == "A-Chassis Interface" and ui:FindFirstChild("ControlsOpen")
		if value then
			value.Value = block
		end
	end
end

local ENDS_CINE = { W = true, A = true, S = true, D = true, E = true, Q = true, F = true, G = true, P = true, R = true }

local function onKey(_: string, state: Enum.UserInputState, input: InputObject): Enum.ContextActionResult
	local k = input.KeyCode
	if state == Enum.UserInputState.Begin then
		held[k] = true
		if k == Enum.KeyCode.C then
			if cine then
				endCine()
			else
				startCine()
			end
		elseif ENDS_CINE[k.Name] then
			endCine()
		end
		if k == Enum.KeyCode.H then
			setUiHidden(not uiHidden)
		elseif k == Enum.KeyCode.Space then
			frozen = not frozen
		elseif k == Enum.KeyCode.R then
			targetPitch, targetFov = 0, 70
		elseif k == Enum.KeyCode.F then
			nextFollow()
		elseif k == Enum.KeyCode.G then
			follow = nil
		elseif k == Enum.KeyCode.One or k == Enum.KeyCode.Two then
			points[k == Enum.KeyCode.One and 1 or 2] = { cf = workspace.CurrentCamera.CFrame, fov = fov }
		elseif k == Enum.KeyCode.P and points[1] and points[2] then
			follow = nil
			glide = { from = points[1].cf, to = points[2].cf, f0 = points[1].fov, f1 = points[2].fov, t = 0,
				dur = math.max(0.5, FreeCam.GlideSeconds) }
		end
	elseif state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel then
		held[k] = nil
	end
	return Enum.ContextActionResult.Sink
end

local function down(k: Enum.KeyCode): number
	return held[k] and 1 or 0
end

local function step(dt: number)
	local cam = workspace.CurrentCamera
	local a = 1 - math.exp(-rate() * dt)
	if saved and cam.CameraType ~= Enum.CameraType.Scriptable then
		-- Switched on during the showcase camera: that gives the normal view back a frame later. Keep it for the end.
		saved.cameraType, saved.fov = cam.CameraType, cam.FieldOfView
		cam.CameraType = Enum.CameraType.Scriptable
	end

	-- look: hold right mouse
	if UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton2) then
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCurrentPosition
		local d = UserInputService:GetMouseDelta()
		local k = 0.0035 * (fov / 70)
		targetYaw -= d.X * k
		targetPitch = math.clamp(targetPitch - d.Y * k, -1.45, 1.45)
	else
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	end
	targetFov = math.clamp(targetFov + (down(Enum.KeyCode.X) - down(Enum.KeyCode.Z)) * 40 * dt, 10, 110)
	yaw += (targetYaw - yaw) * a
	pitch += (targetPitch - pitch) * a
	fov += (targetFov - fov) * a

	if cine then
		if cine.model.Parent and cine.model.PrimaryPart and FreeCam.Showcase then
			FreeCam.Showcase(cam, cine.model, cine)
			-- Flying goes on from here when it ends
			local x, y = cam.CFrame:ToOrientation()
			pos, pitch, yaw, targetPitch, targetYaw = cam.CFrame.Position, x, y, x, y
			fov, vel = cam.FieldOfView, Vector3.zero
			return
		end
		endCine()
	end

	if glide then
		glide.t += dt
		local u = math.clamp(glide.t / glide.dur, 0, 1)
		local e = u * u * (3 - 2 * u) -- ease in and out
		cam.CFrame = glide.from:Lerp(glide.to, e)
		cam.FieldOfView = glide.f0 + (glide.f1 - glide.f0) * e
		if u >= 1 then
			local x, y = glide.to:ToOrientation()
			pos, yaw, targetYaw, pitch, targetPitch = glide.to.Position, y, y, x, x
			fov, targetFov = glide.f1, glide.f1
			glide = nil
		end
		return
	end

	local rot = CFrame.fromOrientation(pitch, yaw, 0)
	if follow and follow.Parent then
		local target = follow:GetPivot().Position + Vector3.new(0, followHeight * 0.4, 0)
		followDist = math.clamp(followDist + (down(Enum.KeyCode.S) - down(Enum.KeyCode.W)) * 20 * dt, 6, 120)
		followHeight = math.clamp(followHeight + (down(Enum.KeyCode.E) - down(Enum.KeyCode.Q)) * 10 * dt, -2, 60)
		local want = target - rot.LookVector * followDist + Vector3.new(0, followHeight, 0)
		pos += (want - pos) * a
		cam.CFrame = CFrame.lookAt(pos, target)
	else
		follow = nil
		if not frozen then
			local mult = (held[Enum.KeyCode.LeftShift] and 4 or 1) * (held[Enum.KeyCode.LeftControl] and 0.25 or 1)
			local move = rot.LookVector * (down(Enum.KeyCode.W) - down(Enum.KeyCode.S))
				+ rot.RightVector * (down(Enum.KeyCode.D) - down(Enum.KeyCode.A))
				+ Vector3.yAxis * (down(Enum.KeyCode.E) - down(Enum.KeyCode.Q))
			local want = if move.Magnitude > 0 then move.Unit * baseSpeed * mult else Vector3.zero
			vel += (want - vel) * a
			pos += vel * dt
		else
			vel = Vector3.zero
		end
		cam.CFrame = CFrame.new(pos) * rot
	end
	cam.FieldOfView = fov
end

function FreeCam.IsOn(): boolean
	return on
end

function FreeCam.Set(want: boolean)
	if not ALLOWED or want == on then
		return
	end
	on = want
	local cam = workspace.CurrentCamera
	local h = humanoid()
	if on then
		saved = { cameraType = cam.CameraType, fov = cam.FieldOfView }
		if h and not h.SeatPart then
			saved.walk, saved.jump = h.WalkSpeed, h.JumpHeight
			h.WalkSpeed, h.JumpHeight = 0, 0
		end
		local cf = cam.CFrame
		local x, y = cf:ToOrientation()
		pos, pitch, yaw, targetPitch, targetYaw = cf.Position, x, y, x, y
		fov, targetFov = cam.FieldOfView, cam.FieldOfView
		vel, frozen, follow, glide = Vector3.zero, false, nil, nil
		table.clear(held)
		cam.CameraType = Enum.CameraType.Scriptable
		blockCar(true)
		ProximityPromptService.Enabled = false -- a prompt beside your character would take E (up) and open its menu
		ContextActionService:BindActionAtPriority(ACTION, onKey, false, Enum.ContextActionPriority.High.Value + 50,
			table.unpack(KEYS))
		RunService:BindToRenderStep(ACTION, Enum.RenderPriority.Camera.Value + 1, step)
	else
		RunService:UnbindFromRenderStep(ACTION)
		ContextActionService:UnbindAction(ACTION)
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		endCine()
		blockCar(false)
		setUiHidden(false)
		ProximityPromptService.Enabled = true
		table.clear(held)
		if saved then
			cam.CameraType = saved.cameraType
			cam.FieldOfView = saved.fov
			if h and saved.walk then
				h.WalkSpeed, h.JumpHeight = saved.walk, saved.jump :: number
			end
		end
		saved = nil
	end
	if FreeCam.OnChanged then
		FreeCam.OnChanged(on)
	end
end

function FreeCam.Toggle()
	FreeCam.Set(not on)
end

-- mouse wheel: speed when flying, distance when following
UserInputService.InputChanged:Connect(function(input)
	if on and input.UserInputType == Enum.UserInputType.MouseWheel then
		if follow then
			followDist = math.clamp(followDist - input.Position.Z * 3, 6, 120)
		else
			baseSpeed = math.clamp(baseSpeed * (input.Position.Z > 0 and 1.2 or 1 / 1.2), 5, 600)
		end
	end
end)

-- no gameProcessed check: Roblox's core scripts mark F7 as processed, and F7 never types into a text box
UserInputService.InputBegan:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.F7 then
		FreeCam.Toggle()
	end
end)

player.CharacterAdded:Connect(function()
	if on then
		FreeCam.Set(false)
	end
end)

return FreeCam
