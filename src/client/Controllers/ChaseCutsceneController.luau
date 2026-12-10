-- Player-car chase cutscene (PHASE5_PLAN.md section 3): CutsceneTime s of camera around the stolen car for its owner
-- and the thief, with letterbox bars. The owner gets the car-choice screen over it (big touch-friendly cards and an
-- "auto-pick in Ns" countdown). It ends when the server releases the hold (ChaseHold cleared: the owner picked, or
-- the server auto-picked) and the camera goes back to normal.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local ChaseCutsceneController = {}

local RARITY_COLOR = {
	Stock = Color3.fromRGB(200, 200, 200), Street = Color3.fromRGB(80, 200, 255), Sport = Color3.fromRGB(120, 255, 120),
	Super = Color3.fromRGB(200, 120, 255), Hyper = Color3.fromRGB(255, 190, 40),
}
local ORBIT_RADIUS, ORBIT_HEIGHT, ORBIT_DEGREES = 24, 9, 160

local running: { chaseId: number }? = nil

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function carOf(id: number): Model?
	local cars = workspace:FindFirstChild("Cars")
	for _, m in cars and cars:GetChildren() or {} do
		if m:GetAttribute("ChaseId") == id then
			return m
		end
	end
	return nil
end

local function text(parent: Instance, font: Enum.Font, size: UDim2, pos: UDim2): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.TextColor3 = Color3.new(1, 1, 1)
	l.Font = font
	l.TextScaled = true
	l.Size, l.Position = size, pos
	l.Parent = parent
	return l
end

-- The owner's choice cards, best car first (that's the one auto-picked).
local function choices(gui: ScreenGui, info, onPick: (string) -> ())
	local panel = Instance.new("Frame")
	panel.Name = "Choice"
	panel.AnchorPoint = Vector2.new(0.5, 1)
	panel.Position = UDim2.new(0.5, 0, 0.88, -6)
	panel.Size = UDim2.new(0.94, 0, 0, 170)
	panel.BackgroundColor3 = Color3.fromRGB(12, 10, 20)
	panel.BackgroundTransparency = 0.15
	panel.Parent = gui
	Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(760, 170)
	max.Parent = panel
	local title = text(panel, Enum.Font.GothamBold, UDim2.new(1, -20, 0, 24), UDim2.fromOffset(10, 6))
	title.Name = "Title"

	local scroll = Instance.new("ScrollingFrame")
	scroll.BackgroundTransparency = 1
	scroll.Position = UDim2.fromOffset(8, 36)
	scroll.Size = UDim2.new(1, -16, 1, -42)
	scroll.CanvasSize = UDim2.new()
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.X
	scroll.ScrollingDirection = Enum.ScrollingDirection.X
	scroll.ScrollBarThickness = 4
	scroll.Parent = panel
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.Padding = UDim.new(0, 8)
	layout.Parent = scroll

	local cars = table.clone(info.cars)
	table.sort(cars, function(a, b)
		local ca, cb = CarCatalog[a.carId], CarCatalog[b.carId]
		return (ca and ca.BaseValue or 0) > (cb and cb.BaseValue or 0)
	end)
	for i, c in cars do
		local car = CarCatalog[c.carId]
		local card = Instance.new("TextButton")
		card.Name = c.uuid
		card.Size = UDim2.new(0, 160, 1, -12) -- ~110 px tall: easy to tap
		card.BackgroundColor3 = Color3.fromRGB(35, 30, 50)
		card.Text = ""
		card.Parent = scroll
		Instance.new("UICorner", card).CornerRadius = UDim.new(0, 10)
		local stroke = Instance.new("UIStroke")
		stroke.Color = RARITY_COLOR[car and car.Rarity or "Stock"] or Color3.new(1, 1, 1)
		stroke.Thickness = if i == 1 then 3 else 1.5
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		stroke.Parent = card
		local name = text(card, Enum.Font.GothamBold, UDim2.new(1, -12, 0.42, 0), UDim2.new(0, 6, 0.08, 0))
		name.Text = car and car.Name or c.carId
		local sub = text(card, Enum.Font.Gotham, UDim2.new(1, -12, 0.26, 0), UDim2.new(0, 6, 0.52, 0))
		sub.Text = ("%s · %s"):format(car and car.Rarity or "?", money(car and car.BaseValue or 0))
		sub.TextColor3 = stroke.Color
		if i == 1 then
			local auto = text(card, Enum.Font.GothamBlack, UDim2.new(1, -12, 0.18, 0), UDim2.new(0, 6, 0.79, 0))
			auto.Text = "AUTO-PICK"
			auto.TextColor3 = Color3.fromRGB(255, 200, 40)
		end
		card.Activated:Connect(function()
			onPick(c.uuid)
		end)
	end
	return panel, title
end

local function play(info)
	if typeof(info) ~= "table" or typeof(info.chaseId) ~= "number" or typeof(info.endsAt) ~= "number"
		or typeof(info.cars) ~= "table" or running then
		return
	end
	local me = { chaseId = info.chaseId }
	running = me
	local camera = workspace.CurrentCamera
	local isOwner = false
	local car = CarCatalog[info.car]
	local model = carOf(info.chaseId)
	isOwner = model ~= nil and model:GetAttribute("OriginalOwnerUserId") == player.UserId
	if not model then
		-- Not streamed in (the owner is far away): only the owner is ever sent this without the car nearby.
		isOwner = true
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "ChaseCutscene"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 20
	for _, top in { true, false } do
		local bar = Instance.new("Frame")
		bar.BackgroundColor3 = Color3.new(0, 0, 0)
		bar.BorderSizePixel = 0
		bar.Size = UDim2.fromScale(1, 0.12)
		bar.Position = if top then UDim2.new() else UDim2.fromScale(0, 0.88)
		bar.Parent = gui
	end
	-- Right of the Roblox menu buttons (top left), which sit over the letterbox on phones.
	local headline = text(gui, Enum.Font.GothamBlack, UDim2.fromScale(0.68, 0.07), UDim2.fromScale(0.3, 0.025))
	headline.Name = "Headline"
	headline.TextColor3 = Color3.fromRGB(255, 70, 70)
	local carName = car and car.Name or "car"
	headline.Text = if isOwner then ("YOUR %s IS BEING STOLEN!"):format(carName:upper())
		else ("YOU STOLE THE %s — GET READY"):format(carName:upper())

	local picked = false
	local countdown: TextLabel
	if isOwner then
		local _, title = choices(gui, info, function(uuid)
			if not picked then
				picked = true
				Remotes.PickChaseCar:FireServer(info.chaseId, uuid)
			end
		end)
		countdown = title
	else
		countdown = text(gui, Enum.Font.GothamBold, UDim2.fromScale(0.6, 0.05), UDim2.fromScale(0.2, 0.9))
	end
	gui.Parent = player:WaitForChild("PlayerGui")

	local savedType = camera.CameraType
	camera.CameraType = Enum.CameraType.Scriptable
	local start = os.clock()
	local conn
	local function finish()
		if running ~= me then
			return
		end
		running = nil
		conn:Disconnect()
		gui:Destroy()
		camera.CameraType = if savedType == Enum.CameraType.Scriptable then Enum.CameraType.Custom else savedType
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			camera.CameraSubject = humanoid
		end
	end
	conn = RunService.RenderStepped:Connect(function()
		local left = info.endsAt - workspace:GetServerTimeNow()
		local live = carOf(info.chaseId)
		-- Over when the server releases the hold (pick or auto-pick), the chase is gone, or as a fallback 2 s late.
		if (live and not live:GetAttribute("ChaseHold") and (live:GetAttribute("ChasePhase") or 0) >= 1)
			or (live == nil and model ~= nil) or left < -2 then
			finish()
			return
		end
		local secs = math.max(0, math.ceil(left))
		if isOwner then
			countdown.Text = if picked then "Spawning your car…" else ("Pick your chase car — auto-pick in %ds"):format(secs)
		else
			countdown.Text = ("The owner is coming after you… %ds"):format(secs)
		end
		local focus = live and live.PrimaryPart
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local centre = if focus then focus.Position elseif root then root.Position else camera.CFrame.Position
		local a = math.rad(ORBIT_DEGREES * math.clamp((os.clock() - start) / 7, 0, 1) + 30)
		local eye = centre + Vector3.new(math.cos(a) * ORBIT_RADIUS, ORBIT_HEIGHT, math.sin(a) * ORBIT_RADIUS)
		camera.CFrame = CFrame.lookAt(eye, centre + Vector3.new(0, 1.5, 0))
	end)
end

function ChaseCutsceneController.Start()
	Remotes.ChaseCutscene.OnClientEvent:Connect(play)
end

return ChaseCutsceneController
