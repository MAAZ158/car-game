-- Studio playtests only: the dev panel (server side: DevPanelService). Never created in a live game.
-- Open with Config.Studio.DevPanelKey (F4) or the "DEV" button (phones). Every action except fly is a DevCommand
-- request that the server checks again. Fly + noclip runs here: the client owns its character's physics.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local DevPanelController = {}

local RARITY_ORDER = { "Stock", "Street", "Sport", "Super", "Hyper" }

function DevPanelController.Start()
	if not RunService:IsStudio() then
		return
	end
	local Config = require(ReplicatedStorage.Shared.Config)
	local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
	local Remotes = require(ReplicatedStorage.Shared.Remotes)
	local cfg = Config.Studio

	local function send(action: string, arg: any?)
		Remotes.DevCommand:FireServer(action, arg)
	end

	local cars = {}
	for id, car in CarCatalog do
		table.insert(cars, { text = ("%s (%s)"):format(car.Name, car.Rarity), value = id, sort = car.BaseValue })
	end
	table.sort(cars, function(a, b) return a.sort < b.sort end)

	-- ── UI helpers ──────────────────────────────────────────────────────────
	local gui = Instance.new("ScreenGui")
	gui.Name = "DevPanel"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 30

	local order = 0
	local function style(o: GuiObject, color: Color3)
		order += 1
		o.LayoutOrder = order -- UIListLayout sorts by LayoutOrder; ties have no fixed order
		o.BackgroundColor3 = color
		o.BorderSizePixel = 0
		Instance.new("UICorner", o).CornerRadius = UDim.new(0, 6)
	end

	local function button(parent: Instance, text: string, width: number, onClick: () -> ()): TextButton
		local b = Instance.new("TextButton")
		b.Size = UDim2.new(0, width, 1, 0)
		b.Text = text
		b.TextScaled = true
		b.Font = Enum.Font.GothamBold
		b.TextColor3 = Color3.new(1, 1, 1)
		style(b, Color3.fromRGB(60, 50, 95))
		b.Parent = parent
		b.Activated:Connect(onClick)
		return b
	end

	local function textBox(parent: Instance, placeholder: string, width: number): TextBox
		local t = Instance.new("TextBox")
		t.Size = UDim2.new(0, width, 1, 0)
		t.Text = ""
		t.PlaceholderText = placeholder
		t.TextScaled = true
		t.Font = Enum.Font.Gotham
		t.TextColor3 = Color3.new(1, 1, 1)
		t.ClearTextOnFocus = false
		style(t, Color3.fromRGB(45, 35, 70))
		t.Parent = parent
		return t
	end

	local panel = Instance.new("ScrollingFrame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(1, 0)
	panel.Position = UDim2.new(1, -10, 0, 96)
	panel.Size = UDim2.new(0, 380, 1, -110)
	panel.CanvasSize = UDim2.new()
	panel.AutomaticCanvasSize = Enum.AutomaticSize.Y
	panel.ScrollBarThickness = 6
	panel.Visible = false
	style(panel, Color3.fromRGB(20, 12, 32))
	panel.Parent = gui
	local fit = Instance.new("UISizeConstraint")
	fit.MaxSize = Vector2.new(380, 300) -- about the height of the 8 rows; scrolls on short (phone) screens
	fit.Parent = panel
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 6), UDim.new(0, 12)
	pad.Parent = panel
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 5)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = panel

	local rows = 0
	local function row(title: string): Frame
		rows += 1
		local r = Instance.new("Frame")
		r.Name = title
		r.LayoutOrder = rows
		r.BackgroundTransparency = 1
		r.Size = UDim2.new(1, 0, 0, 30)
		r.Parent = panel
		local l = Instance.new("UIListLayout")
		l.FillDirection = Enum.FillDirection.Horizontal
		l.Padding = UDim.new(0, 4)
		l.VerticalAlignment = Enum.VerticalAlignment.Center
		l.SortOrder = Enum.SortOrder.LayoutOrder
		l.Parent = r
		local label = Instance.new("TextLabel")
		label.BackgroundTransparency = 1
		label.Size = UDim2.new(0, 62, 1, 0)
		label.Text = title
		label.TextScaled = true
		label.Font = Enum.Font.GothamBold
		label.TextColor3 = Color3.fromRGB(255, 200, 80)
		label.TextXAlignment = Enum.TextXAlignment.Left
		label.LayoutOrder = -1 -- title first
		label.Parent = r
		return r
	end

	-- Picker overlay: the open dropdown's list (over the panel, so it is never clipped by the scroll frame).
	local picker = Instance.new("ScrollingFrame")
	picker.Name = "Picker"
	picker.AnchorPoint = panel.AnchorPoint
	picker.Position = panel.Position
	picker.Size = panel.Size
	picker.CanvasSize = UDim2.new()
	picker.AutomaticCanvasSize = Enum.AutomaticSize.Y
	picker.ScrollBarThickness = 6
	picker.Visible = false
	picker.ZIndex = 5
	style(picker, Color3.fromRGB(30, 20, 50))
	picker.Parent = gui
	fit:Clone().Parent = picker
	local pickLayout = Instance.new("UIListLayout")
	pickLayout.Padding = UDim.new(0, 4)
	pickLayout.SortOrder = Enum.SortOrder.LayoutOrder
	pickLayout.Parent = picker
	pad:Clone().Parent = picker

	type Option = { text: string, value: any }
	type Dropdown = { value: any, set: (Option) -> () }
	local function dropdown(parent: Instance, width: number, options: () -> { Option }): Dropdown
		local dd: Dropdown = { value = nil, set = nil :: any }
		local b
		b = button(parent, "", width, function()
			for _, c in picker:GetChildren() do
				if c:IsA("GuiButton") then
					c:Destroy()
				end
			end
			for i, o in options() do
				local ob = Instance.new("TextButton")
				ob.LayoutOrder = i
				ob.Size = UDim2.new(1, 0, 0, 30)
				ob.Text = o.text
				ob.TextScaled = true
				ob.Font = Enum.Font.Gotham
				ob.TextColor3 = Color3.new(1, 1, 1)
				ob.ZIndex = 6
				style(ob, if o.value == dd.value then Color3.fromRGB(0, 130, 170) else Color3.fromRGB(60, 50, 95))
				ob.Parent = picker
				ob.Activated:Connect(function()
					dd.set(o)
					picker.Visible = false
				end)
			end
			picker.CanvasPosition = Vector2.zero
			picker.Visible = true
		end)
		dd.set = function(o: Option)
			dd.value = o.value
			b.Text = o.text .. "  v" -- Gotham has no arrow glyph
		end
		local first = options()[1]
		if first then
			dd.set(first)
		end
		return dd
	end

	-- ── 1. Give car ─────────────────────────────────────────────────────────
	local r = row("Give car")
	local giveDd = dropdown(r, 180, function() return cars end)
	button(r, "Give", 60, function() send("GiveCar", giveDd.value) end)

	-- ── 2. Force a world spawn (nearest free CarSpawnPoint) ────────────────
	r = row("Spawn")
	local spawnDd = dropdown(r, 180, function()
		local list = { { text = "Random (rarity roll)", value = "Random" } }
		for _, rarity in RARITY_ORDER do
			table.insert(list, { text = "Any " .. rarity, value = rarity })
		end
		for _, c in cars do
			table.insert(list, c)
		end
		return list
	end)
	button(r, "Spawn", 60, function() send("Spawn", spawnDd.value) end)

	-- ── 3. Fly + noclip ─────────────────────────────────────────────────────
	r = row("Fly")
	local flying = false
	local speed = cfg.FlySpeedDefault
	local flyParts: { Instance } = {}
	local collide: { [BasePart]: boolean } = {}
	local flyButton: TextButton

	local function humanoidAndRoot(): (Humanoid?, BasePart?)
		local h = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		return h, h and h.RootPart
	end

	local function setFly(on: boolean)
		local humanoid, root = humanoidAndRoot()
		if on and (not humanoid or not root or humanoid.SeatPart) then
			return -- not while driving (or dead)
		end
		flying = on
		flyButton.Text = if on then "Fly: ON" else "Fly: off"
		flyButton.BackgroundColor3 = if on then Color3.fromRGB(0, 150, 90) else Color3.fromRGB(60, 50, 95)
		for _, i in flyParts do
			i:Destroy()
		end
		table.clear(flyParts)
		for p, was in collide do
			if p.Parent then
				p.CanCollide = was
			end
		end
		table.clear(collide)
		if humanoid then
			humanoid.PlatformStand = on
		end
		if on and root then
			local att = Instance.new("Attachment")
			att.Name = "DevFly"
			att.Parent = root
			local lv = Instance.new("LinearVelocity")
			lv.Attachment0 = att
			lv.MaxForce = math.huge
			lv.VectorVelocity = Vector3.zero
			lv.RelativeTo = Enum.ActuatorRelativeTo.World
			lv.Parent = root
			local ao = Instance.new("AlignOrientation")
			ao.Mode = Enum.OrientationAlignmentMode.OneAttachment
			ao.Attachment0 = att
			ao.RigidityEnabled = true
			ao.CFrame = root.CFrame.Rotation
			ao.Parent = root
			flyParts = { att, lv, ao }
			for _, p in player.Character:GetDescendants() do
				if p:IsA("BasePart") then
					collide[p] = p.CanCollide
				end
			end
		end
	end
	flyButton = button(r, "Fly: off", 80, function() setFly(not flying) end)

	-- Speed slider (drag with mouse or finger).
	local speedLabel = Instance.new("TextLabel")
	local track = Instance.new("TextButton")
	track.Text = ""
	track.AutoButtonColor = false
	track.Size = UDim2.new(0, 120, 0, 12)
	style(track, Color3.fromRGB(45, 35, 70))
	track.Parent = r
	local knob = Instance.new("Frame")
	knob.AnchorPoint = Vector2.new(0.5, 0.5)
	knob.Size = UDim2.fromOffset(16, 22)
	style(knob, Color3.fromRGB(0, 200, 230))
	knob.Parent = track
	order += 1
	speedLabel.LayoutOrder = order
	speedLabel.BackgroundTransparency = 1
	speedLabel.Size = UDim2.new(0, 40, 1, 0)
	speedLabel.TextScaled = true
	speedLabel.Font = Enum.Font.Gotham
	speedLabel.TextColor3 = Color3.new(1, 1, 1)
	speedLabel.Parent = r
	local function showSpeed()
		local a = (speed - cfg.FlySpeedMin) / (cfg.FlySpeedMax - cfg.FlySpeedMin)
		knob.Position = UDim2.fromScale(a, 0.5)
		speedLabel.Text = tostring(math.floor(speed))
	end
	showSpeed()
	local dragging = false
	local function dragTo(x: number)
		local a = math.clamp((x - track.AbsolutePosition.X) / track.AbsoluteSize.X, 0, 1)
		speed = cfg.FlySpeedMin + a * (cfg.FlySpeedMax - cfg.FlySpeedMin)
		showSpeed()
	end
	track.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = true
			dragTo(input.Position.X)
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if dragging and (input.UserInputType == Enum.UserInputType.MouseMovement or input.UserInputType == Enum.UserInputType.Touch) then
			dragTo(input.Position.X)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
			dragging = false
		end
	end)

	RunService.Stepped:Connect(function()
		if flying then
			for p in collide do
				p.CanCollide = false -- noclip; the Humanoid turns collisions back on every step
			end
		end
	end)
	RunService.RenderStepped:Connect(function()
		if not flying then
			return
		end
		local humanoid, root = humanoidAndRoot()
		local lv = flyParts[2] :: LinearVelocity?
		if not humanoid or not root or humanoid.SeatPart or not lv or not lv.Parent then
			setFly(false)
			return
		end
		local cam = workspace.CurrentCamera
		-- MoveDirection: WASD or the mobile thumbstick, flat and camera-relative. Looking up/down while moving forward
		-- climbs/dives, so phones can fly up without extra buttons.
		local move = humanoid.MoveDirection
		local look = cam.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		local dir = move
		if flat.Magnitude > 0.05 and move.Magnitude > 0 then
			dir += Vector3.yAxis * (look.Y / flat.Magnitude) * move:Dot(flat.Unit)
		end
		if not UserInputService:GetFocusedTextBox() then
			if UserInputService:IsKeyDown(Enum.KeyCode.Space) then
				dir += Vector3.yAxis
			end
			if UserInputService:IsKeyDown(Enum.KeyCode.LeftControl) then
				dir -= Vector3.yAxis
			end
		end
		lv.VectorVelocity = if dir.Magnitude > 0 then dir.Unit * speed else Vector3.zero
		if flat.Magnitude > 0.01 then
			(flyParts[3] :: AlignOrientation).CFrame = CFrame.lookAt(Vector3.zero, flat)
		end
	end)
	player.CharacterAdded:Connect(function()
		setFly(false)
	end)

	-- ── 4. Teleport ─────────────────────────────────────────────────────────
	r = row("Teleport")
	local tpDd = dropdown(r, 150, function()
		local list = {
			{ text = "My plot", value = { kind = "MyPlot" } },
			{ text = "Plot # (box)", value = { kind = "Plot" } },
			{ text = "Nearest spawn car", value = { kind = "Spawn" } },
		}
		for _, p in Players:GetPlayers() do
			if p ~= player then
				table.insert(list, { text = "Player: " .. p.DisplayName, value = { kind = "Player", value = p.UserId } })
			end
		end
		return list
	end)
	local plotBox = textBox(r, "plot #", 46)
	button(r, "Go", 44, function()
		local t = tpDd.value
		if t.kind == "Plot" then
			send("Teleport", { kind = "Plot", value = tonumber(plotBox.Text) })
		else
			send("Teleport", t)
		end
	end)

	-- ── 5. Cash ─────────────────────────────────────────────────────────────
	r = row("Cash")
	button(r, ("+$%d"):format(cfg.TestCashAmount), 90, function() send("AddCash") end)
	local cashBox = textBox(r, "exact $", 100)
	button(r, "Set", 60, function()
		local n = tonumber(cashBox.Text)
		if n then
			send("SetCash", math.floor(n))
		end
	end)

	-- ── 6. Skip timers ──────────────────────────────────────────────────────
	r = row("Skip")
	button(r, "Store wait", 90, function() send("SkipStore") end)
	button(r, "Countdown", 90, function() send("SkipCountdown") end)
	button(r, "Abandon", 90, function() send("SkipAbandon") end)
	button(r, "Age my cars 25 h", 130, function() send("AgeCars") end) -- for the purchase protection rule

	-- ── 7. Time of day ──────────────────────────────────────────────────────
	r = row("Time")
	button(r, "Day", 90, function() send("Time", "Day") end)
	button(r, "Night", 90, function() send("Time", "Night") end)
	button(r, "Hit log", 90, function() send("HitLog") end) -- ram diagnostics (ChaseService.HitLog) to the output

	r = row("Rain")
	button(r, "Rain", 90, function() send("Time", "Rain") end)
	button(r, "Dry", 90, function() send("Time", "Dry") end)
	button(r, "As planned", 90, function() send("Time", "AutoRain") end)

	-- ── 7a. Free cam for recording reels (src/client/FreeCam.luau; F7 toggles too) ──────────────────────
	local FreeCam = require(script.Parent.Parent:WaitForChild("FreeCam"))
	r = row("Cam")
	local camButton = button(r, "Free cam: off", 110, function() FreeCam.Toggle() end)
	local smoothNames = { "Snappy", "Smooth", "Drone" }
	local smoothButton: TextButton
	smoothButton = button(r, "Smooth", 80, function()
		FreeCam.Smoothness = FreeCam.Smoothness % 3 + 1
		smoothButton.Text = smoothNames[FreeCam.Smoothness]
	end)
	local glideBox = textBox(r, "Glide s (6)", 80)
	glideBox.FocusLost:Connect(function()
		local n = tonumber(glideBox.Text)
		if n then
			FreeCam.GlideSeconds = math.clamp(n, 0.5, 60)
		end
		glideBox.Text = ""
		glideBox.PlaceholderText = ("Glide %gs"):format(FreeCam.GlideSeconds)
	end)
	FreeCam.OnChanged = function(isOn)
		camButton.Text = isOn and "Free cam: ON" or "Free cam: off"
		if isOn then
			panel.Visible = false -- out of the shot; F4 brings it back
		end
	end
	r = row("Cam keys")
	local help = Instance.new("TextLabel")
	help.BackgroundTransparency = 1
	help.Size = UDim2.new(1, -70, 1, 0)
	help.TextScaled = true
	help.TextWrapped = true
	help.Font = Enum.Font.Gotham
	help.TextColor3 = Color3.fromRGB(220, 220, 220)
	help.TextXAlignment = Enum.TextXAlignment.Left
	help.Text = "WASD/EQ move · right mouse look · Shift/Ctrl/wheel speed · Z/X zoom · R level · Space freeze · H hide UI · F follow car (G stop) · C cinematic view · 1/2 save points, P glide · F7 on/off"
	help.Parent = r

	-- ── 7b. Daily challenges and stats (SORA) ───────────────────────────────
	r = row("Daily")
	button(r, "New set", 70, function() send("DailyNew") end)
	for slot = 1, 3 do
		button(r, "Done " .. slot, 56, function() send("DailyDone", slot) end)
	end
	button(r, "Age 24 h", 70, function() send("DailyAge") end)
	button(r, "Reset stats", 90, function() send("ResetStats") end)

	-- ── 8. Reset data (with a confirm dialog) ───────────────────────────────
	local confirm = Instance.new("Frame")
	confirm.Name = "ConfirmReset"
	confirm.AnchorPoint = Vector2.new(0.5, 0.5)
	confirm.Position = UDim2.fromScale(0.5, 0.5)
	confirm.Size = UDim2.fromOffset(320, 130)
	confirm.Visible = false
	confirm.ZIndex = 10
	style(confirm, Color3.fromRGB(70, 15, 25))
	confirm.Parent = gui
	local msg = Instance.new("TextLabel")
	msg.BackgroundTransparency = 1
	msg.Position = UDim2.fromOffset(10, 8)
	msg.Size = UDim2.new(1, -20, 0, 60)
	msg.Text = "Reset ALL your data (cash, cars, dealership) to a fresh player?"
	msg.TextScaled = true
	msg.TextWrapped = true
	msg.Font = Enum.Font.GothamBold
	msg.TextColor3 = Color3.new(1, 1, 1)
	msg.ZIndex = 11
	msg.Parent = confirm
	local buttons = Instance.new("Frame")
	buttons.BackgroundTransparency = 1
	buttons.Position = UDim2.new(0, 10, 1, -48)
	buttons.Size = UDim2.new(1, -20, 0, 38)
	buttons.ZIndex = 11
	buttons.Parent = confirm
	local bl = Instance.new("UIListLayout")
	bl.FillDirection = Enum.FillDirection.Horizontal
	bl.Padding = UDim.new(0, 10)
	bl.HorizontalAlignment = Enum.HorizontalAlignment.Center
	bl.SortOrder = Enum.SortOrder.LayoutOrder
	bl.Parent = buttons
	local yes = button(buttons, "Yes, reset", 140, function()
		confirm.Visible = false
		send("Reset")
	end)
	yes.Name = "Yes"
	yes.BackgroundColor3 = Color3.fromRGB(190, 40, 50)
	yes.ZIndex = 12
	local no = button(buttons, "Cancel", 140, function() confirm.Visible = false end)
	no.Name = "Cancel"
	no.ZIndex = 12

	r = row("Data")
	local reset = button(r, "Reset my data...", 160, function() confirm.Visible = true end)
	reset.BackgroundColor3 = Color3.fromRGB(150, 35, 45)

	-- ── Toggle ──────────────────────────────────────────────────────────────
	local function toggle()
		panel.Visible = not panel.Visible
		picker.Visible = false
		confirm.Visible = false
	end
	local dev = Instance.new("TextButton")
	dev.Name = "DevButton"
	dev.AnchorPoint = Vector2.new(1, 0)
	dev.Position = UDim2.new(1, -10, 0, 60)
	dev.Size = UDim2.fromOffset(56, 30)
	dev.Text = "DEV"
	dev.TextScaled = true
	dev.Font = Enum.Font.GothamBold
	dev.TextColor3 = Color3.new(1, 1, 1)
	style(dev, Color3.fromRGB(30, 90, 40))
	dev.Parent = gui
	dev.Activated:Connect(toggle)
	local key = Enum.KeyCode[cfg.DevPanelKey]
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == key then
			toggle()
		end
	end)

	gui.Parent = player:WaitForChild("PlayerGui")
end

return DevPanelController
