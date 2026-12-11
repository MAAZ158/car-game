-- The unlock bar minigame (design doc section 6) and the stolen-car HUD.
-- The server starts an attempt (Steal prompt) and sends the target zones; this draws the bouncing marker, records the
-- time of each press (Space, click or tap on STOP) and sends the times. The server replays them (shared/UnlockBar)
-- and decides. A press is timed with the same clock sample that drew the marker now on screen (drawT), so a press
-- that looks inside the zone is judged inside it (input is handled before the next frame is drawn). Cancel and
-- timeout also send the presses: every attempt ends on the server, and a failed one starts Steal.RetryCooldown; the
-- server can also end it (UnlockEnded: the owner got away). The HUD shows the 1-minute delivery lock and the abandon
-- timer for your Hot car. Also decides which Steal / Drive prompts this player sees.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local CarReach = require(ReplicatedStorage.Shared.CarReach)
local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local UnlockBar = require(ReplicatedStorage.Shared.UnlockBar)

local player = Players.LocalPlayer
local UnlockBarController = {}

local gui: ScreenGui
local frame: Frame
local zoneFrame: Frame
local marker: Frame
local status: TextLabel
local hud: TextLabel

type Run = { id: number, zones: { number }, width: number, speed: number, hitsNeeded: number, maxPresses: number,
	timeout: number, start: number, presses: { number }, progress: number, drawT: number }
local run: Run? = nil

local function close(submit: boolean)
	local r = run
	if submit and r then
		Remotes.SubmitUnlock:FireServer(r.id, r.presses)
	end
	run = nil
	frame.Visible = false
	ContextActionService:UnbindAction("UnlockPress")
end

local ZONE_COLOR = Color3.fromRGB(0, 200, 230)
local function flashZone(color: Color3)
	zoneFrame.BackgroundColor3 = color
	task.delay(0.15, function()
		zoneFrame.BackgroundColor3 = ZONE_COLOR
	end)
end

local function placeZone()
	if run then
		local c = run.zones[run.progress + 1]
		zoneFrame.Position = UDim2.fromScale(c - run.width / 2, 0)
		zoneFrame.Size = UDim2.fromScale(run.width, 1)
	end
end

local function setStatus()
	if run then
		status.Text = ("Hits %d / %d   ·   tries left %d"):format(run.progress, run.hitsNeeded, run.maxPresses - #run.presses)
	end
end

local function press()
	local r = run
	if not r then
		return
	end
	local t = r.drawT -- the marker the player is looking at, not the later clock time of the input event
	local last = r.presses[#r.presses]
	if last and t - last < Config.Steal.MinPressGap then
		-- Not counted (the server would refuse the whole attempt), but say so instead of ignoring it.
		status.Text = "Too fast!"
		flashZone(Color3.fromRGB(255, 160, 0))
		task.delay(0.4, setStatus)
		return
	end
	table.insert(r.presses, t)
	local hit = UnlockBar.IsHit(t, r.speed, r.zones[r.progress + 1], r.width)
	r.progress = if hit then r.progress + 1 else 0
	flashZone(if hit then Color3.fromRGB(60, 230, 90) else Color3.fromRGB(230, 60, 60))
	if r.progress >= r.hitsNeeded or #r.presses >= r.maxPresses then
		close(true)
		return
	end
	placeZone()
	setStatus()
end

local function onStarted(data)
	run = {
		id = data.id, zones = data.zones, width = data.width, speed = data.speed, hitsNeeded = data.hitsNeeded,
		maxPresses = data.maxPresses, timeout = data.timeout, start = os.clock(), presses = {}, progress = 0, drawT = 0,
	}
	frame.Visible = true
	placeZone()
	setStatus()
	ContextActionService:BindAction("UnlockPress", function(_, state)
		if state == Enum.UserInputState.Begin then
			press()
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.KeyCode.Space)
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "UnlockBar"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 8

	frame = Instance.new("Frame")
	frame.Name = "Panel"
	frame.AnchorPoint = Vector2.new(0.5, 1)
	frame.Position = UDim2.new(0.5, 0, 1, -16)
	frame.Size = UDim2.fromScale(0.8, 0.42)
	frame.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	frame.BackgroundTransparency = 0.1
	frame.Visible = false
	frame.Parent = gui
	Instance.new("UICorner", frame).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(620, 260)
	max.Parent = frame

	status = Instance.new("TextLabel")
	status.BackgroundTransparency = 1
	status.Position = UDim2.fromScale(0.04, 0.04)
	status.Size = UDim2.fromScale(0.8, 0.18)
	status.TextScaled = true
	status.Font = Enum.Font.GothamBold
	status.TextColor3 = Color3.new(1, 1, 1)
	status.Parent = frame

	local cancel = Instance.new("TextButton")
	cancel.Name = "Cancel"
	cancel.Position = UDim2.fromScale(0.86, 0.04)
	cancel.Size = UDim2.fromScale(0.1, 0.18)
	cancel.Text = "X"
	cancel.TextScaled = true
	cancel.Font = Enum.Font.GothamBold
	cancel.TextColor3 = Color3.new(1, 1, 1)
	cancel.BackgroundColor3 = Color3.fromRGB(90, 40, 60)
	cancel.Parent = frame
	Instance.new("UICorner", cancel).CornerRadius = UDim.new(0, 6)
	cancel.Activated:Connect(function()
		close(true)
	end)

	local bar = Instance.new("Frame")
	bar.Name = "Bar"
	bar.Position = UDim2.fromScale(0.04, 0.28)
	bar.Size = UDim2.fromScale(0.92, 0.22)
	bar.BackgroundColor3 = Color3.fromRGB(45, 35, 70)
	bar.ClipsDescendants = true
	bar.Parent = frame

	zoneFrame = Instance.new("Frame")
	zoneFrame.Name = "Zone"
	zoneFrame.BackgroundColor3 = ZONE_COLOR
	zoneFrame.BorderSizePixel = 0
	zoneFrame.Parent = bar

	marker = Instance.new("Frame")
	marker.Name = "Marker"
	marker.AnchorPoint = Vector2.new(0.5, 0)
	marker.Size = UDim2.new(0, 4, 1, 0)
	marker.BackgroundColor3 = Color3.new(1, 1, 1)
	marker.BorderSizePixel = 0
	marker.ZIndex = 2
	marker.Parent = bar

	local stop = Instance.new("TextButton")
	stop.Name = "Stop"
	stop.Position = UDim2.fromScale(0.04, 0.58)
	stop.Size = UDim2.fromScale(0.92, 0.36)
	stop.Text = "STOP  (Space / tap)"
	stop.TextScaled = true
	stop.Font = Enum.Font.GothamBold
	stop.TextColor3 = Color3.new(1, 1, 1)
	stop.BackgroundColor3 = Color3.fromRGB(0, 150, 190)
	stop.Parent = frame
	Instance.new("UICorner", stop).CornerRadius = UDim.new(0, 10)
	stop.MouseButton1Down:Connect(press) -- on press, not release, so timing feels exact (touch fires it too)

	hud = Instance.new("TextLabel")
	hud.Name = "HotHUD"
	hud.AnchorPoint = Vector2.new(0.5, 0)
	hud.Position = UDim2.new(0.5, 0, 0, 100)
	hud.BackgroundColor3 = Color3.fromRGB(120, 20, 30)
	hud.BackgroundTransparency = 0.15
	hud.TextColor3 = Color3.new(1, 1, 1)
	hud.Font = Enum.Font.GothamBold
	hud.TextScaled = true
	hud.Visible = false
	hud.Parent = gui
	Instance.new("UICorner", hud).CornerRadius = UDim.new(0, 8)
	hud.Size = UDim2.new(0.9, 0, 0, 34)
	local hmax = Instance.new("UISizeConstraint")
	hmax.MaxSize = Vector2.new(460, 34)
	hmax.Parent = hud

	gui.Parent = player:WaitForChild("PlayerGui")
end

local function myHotCar(): Model?
	local cars = workspace:FindFirstChild("Cars")
	for _, m in cars and cars:GetChildren() or {} do
		if m:GetAttribute("State") == "Hot" and m:GetAttribute("OwnerUserId") == player.UserId
			and not m:GetAttribute("ContractId") then -- a Hot contract job car has its own HUD (ContractController)
			return m
		end
	end
	return nil
end

local function updateHud()
	local car = myHotCar()
	if not car then
		hud.Visible = false
		return
	end
	local now = workspace:GetServerTimeNow()
	local abandonAt = car:GetAttribute("AbandonAt")
	local wait = Config.Steal.DealershipLockTime - (now - (car:GetAttribute("StolenAt") or now))
	if abandonAt then
		hud.Text = ("Get back in the stolen car! Gone in %ds"):format(math.max(0, math.ceil(abandonAt - now)))
	elseif wait > 0 then
		local s = math.ceil(wait)
		hud.Text = ("STOLEN: wait %d:%02d before storing"):format(s // 60, s % 60)
	else
		hud.Text = "STOLEN: drive it into your garage to keep it"
	end
	hud.Visible = true
end

-- Driven cars you may break into right now (the server's jack window: slow, close, you on foot).
-- (Not a weak table: Instance keys there can be collected while the car still exists.)
local jackOpen: { [Model]: boolean } = {}
-- Steal prompts shown to you, and their attachment. Each frame the attachment moves to the point of the car nearest
-- you (local only): a prompt shows only while that point is on screen and within reach, and on the seat (the car's
-- middle) it was often off screen beside the car, and 12 studs off a bumper was out of range.
local stealPoints: { [Model]: Attachment } = {}

-- Which prompts this player sees (local only; the server checks everything again):
-- Steal: a world spawn, or a stealable car that isn't yours and is parked or in your jack window, while you're on
-- foot; with the retry cooldown of the car you just failed. Drive: only on your own car.
local function updateStealPrompt()
	local id = player:GetAttribute("StealCooldownId")
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	local onFoot = humanoid ~= nil and humanoid.SeatPart == nil
	for m in jackOpen do
		if not m.Parent then
			jackOpen[m] = nil
		end
	end
	local cars = workspace:FindFirstChild("Cars")
	for _, m in cars and cars:GetChildren() or {} do
		local mine = m:GetAttribute("OwnerUserId") == player.UserId
		local seat = m:FindFirstChildWhichIsA("VehicleSeat", true)
		local drive = m:FindFirstChild("DrivePrompt", true) :: ProximityPrompt?
		if drive then
			drive.Enabled = mine and seat ~= nil and seat.Occupant == nil
		end
		local prompt = m:FindFirstChild("StealPrompt", true) :: ProximityPrompt?
		if prompt then
			local spawnCar = m:GetAttribute("SpawnId") ~= nil
			local driven = seat ~= nil and seat.Occupant ~= nil
			prompt.Enabled = onFoot and (spawnCar
				or (m:GetAttribute("Stealable") == true and not mine and (not driven or jackOpen[m] == true)))
			stealPoints[m] = if prompt.Enabled and prompt.Parent:IsA("Attachment") then prompt.Parent else nil
			prompt.MaxActivationDistance = if spawnCar then Config.Spawn.InteractRange else Config.Steal.JackRange
			local left = if m:GetAttribute("CarKey") == id
				then (player:GetAttribute("StealCooldownUntil") or 0) - workspace:GetServerTimeNow() else 0
			local verb = if m:GetAttribute("OriginalOwnerUserId") == player.UserId then "Take back" else "Steal"
			prompt.ActionText = if left > 0 then ("%s in %ds"):format(verb, math.ceil(left)) else verb
		end
	end
end

-- Test hook for playtest measurements: the same press as Space / STOP.
UnlockBarController.Press = press

function UnlockBarController.Start()
	build()
	Remotes.UnlockStarted.OnClientEvent:Connect(onStarted)
	Remotes.UnlockEnded.OnClientEvent:Connect(function(key)
		if run and run.id == key then
			close(false) -- the server already ended it (the owner got away)
		end
	end)
	Remotes.JackWindow.OnClientEvent:Connect(function(model, open)
		if typeof(model) == "Instance" and model:IsA("Model") then
			jackOpen[model] = if open then true else nil
			updateStealPrompt()
		end
	end)
	local acc = 0
	RunService.RenderStepped:Connect(function(dt)
		local r = run
		if r then
			local t = os.clock() - r.start
			r.drawT = t -- one sample for both the drawn marker and the next press
			marker.Position = UDim2.fromScale(UnlockBar.MarkerAt(t, r.speed), 0)
			if t > r.timeout then
				close(true)
			end
		end
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		for m, point in stealPoints do
			if not m.Parent or not point.Parent then
				stealPoints[m] = nil
			elseif root then
				point.WorldPosition = CarReach.Closest(m, root.Position)
			end
		end
		acc += dt
		if acc >= 0.25 then
			acc = 0
			updateHud()
			updateStealPrompt()
		end
	end)
end

return UnlockBarController
