-- Chase UI (PHASE5_PLAN.md section 6): the invite banner (Join button / J), the HUD for participants (phase, holder,
-- HP bar, time left), an HP bar over the chased car, "-10" / "+$50" pops, the end banner and the zone ring.
-- Everything is drawn from ChaseInvite / ChaseUpdate / ChaseHit / ChaseEnded; the server decides all of it.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Settings = require(script.Parent.Parent.Settings)

local player = Players.LocalPlayer
local ChaseController = {}

local RED = Color3.fromRGB(230, 40, 50)
local RING_SEGMENTS = 48
local STALE = 2 -- s without a ChaseUpdate before a chase is no longer drawn

type Seen = { info: any, at: number, ring: { BasePart }, centre: Vector3?, billboard: BillboardGui?, model: Model? }
ChaseController.Seen = {} :: { [number]: Seen } -- read by MapController for the markers
local seen = ChaseController.Seen

local gui: ScreenGui
local hud: Frame
local hudTitle: TextLabel
local hudInfo: TextLabel
local hpFill: Frame
local hpText: TextLabel
local invite: Frame
local inviteText: TextLabel
local endBanner: TextLabel
local invited: { chaseId: number, carName: string, joinUntil: number }?
local ringFolder: Folder

local function label(parent: Instance, font: Enum.Font): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.TextColor3 = Color3.new(1, 1, 1)
	l.Font = font
	l.TextScaled = true
	l.Parent = parent
	return l
end

local function clock(s: number): string
	return ("%d:%02d"):format(s // 60, s % 60)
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

-- A bar (background + fill) inside parent; returns the fill.
local function bar(parent: Instance, size: UDim2, pos: UDim2): Frame
	local back = Instance.new("Frame")
	back.Size, back.Position = size, pos
	back.BackgroundColor3 = Color3.fromRGB(40, 10, 14)
	back.BorderSizePixel = 0
	back.Parent = parent
	Instance.new("UICorner", back).CornerRadius = UDim.new(0, 6)
	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(1, 1)
	fill.BackgroundColor3 = RED
	fill.BorderSizePixel = 0
	fill.Parent = back
	Instance.new("UICorner", fill).CornerRadius = UDim.new(0, 6)
	return fill
end

local function pop(text: string, color: Color3, offset: number)
	local l = label(gui, Enum.Font.GothamBlack)
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Size = UDim2.fromOffset(120, 34)
	l.Position = UDim2.new(1, -200 + offset, 0, 80)
	l.TextColor3 = color
	l.TextStrokeTransparency = 0.3
	l.Text = text
	TweenService:Create(l, TweenInfo.new(1.2), { Position = UDim2.new(1, -200 + offset, 0, 50), TextTransparency = 1,
		TextStrokeTransparency = 1 }):Play()
	task.delay(1.3, l.Destroy, l)
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "ChaseHUD"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7

	hud = Instance.new("Frame")
	hud.Name = "Hud"
	hud.AnchorPoint = Vector2.new(1, 0) -- top right: the top centre holds spawn alerts, the drift hint and the Hot HUD
	hud.Position = UDim2.new(1, -12, 0, 2) -- step() moves it left of A-Chassis's mobile Jump button on touch
	hud.Size = UDim2.new(0.45, 0, 0, 54) -- ends above the spawn alerts (y 58)
	hud.BackgroundColor3 = Color3.fromRGB(18, 8, 14)
	hud.BackgroundTransparency = 0.15
	hud.Visible = false
	hud.Parent = gui
	Instance.new("UICorner", hud).CornerRadius = UDim.new(0, 10)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(380, 54)
	max.Parent = hud
	hudTitle = label(hud, Enum.Font.GothamBlack)
	hudTitle.Size = UDim2.new(1, -16, 0, 16)
	hudTitle.Position = UDim2.fromOffset(8, 3)
	hudInfo = label(hud, Enum.Font.Gotham)
	hudInfo.Size = UDim2.new(1, -16, 0, 14)
	hudInfo.Position = UDim2.fromOffset(8, 19)
	hpFill = bar(hud, UDim2.new(1, -16, 0, 16), UDim2.fromOffset(8, 35))
	hpText = label(hpFill.Parent :: Frame, Enum.Font.GothamBold)
	hpText.Size = UDim2.fromScale(1, 1)
	hpText.ZIndex = 2

	invite = Instance.new("Frame")
	invite.Name = "Invite"
	invite.AnchorPoint = Vector2.new(1, 0.5) -- right side, under the HUD
	invite.Position = UDim2.new(1, -12, 0.42, 0)
	invite.Size = UDim2.new(0.5, 0, 0, 56)
	invite.BackgroundColor3 = Color3.fromRGB(120, 20, 30)
	invite.Visible = false
	invite.Parent = gui
	Instance.new("UICorner", invite).CornerRadius = UDim.new(0, 10)
	local imax = Instance.new("UISizeConstraint")
	imax.MaxSize = Vector2.new(480, 56)
	imax.Parent = invite
	inviteText = label(invite, Enum.Font.GothamBold)
	inviteText.Size = UDim2.new(1, -132, 1, -12)
	inviteText.Position = UDim2.fromOffset(10, 6)
	local join = Instance.new("TextButton")
	join.Name = "Join"
	join.AnchorPoint = Vector2.new(1, 0.5)
	join.Position = UDim2.new(1, -8, 0.5, 0)
	join.Size = UDim2.fromOffset(110, 44) -- 44 px: a comfortable touch target
	join.BackgroundColor3 = Color3.fromRGB(255, 200, 40)
	join.TextColor3 = Color3.fromRGB(30, 20, 0)
	join.Font = Enum.Font.GothamBlack
	join.TextScaled = true
	join.Parent = invite
	Instance.new("UICorner", join).CornerRadius = UDim.new(0, 8)
	join.Activated:Connect(function()
		ChaseController.Join()
	end)

	endBanner = label(gui, Enum.Font.GothamBlack)
	endBanner.Name = "EndBanner"
	endBanner.AnchorPoint = Vector2.new(0.5, 0.5)
	endBanner.Position = UDim2.fromScale(0.5, 0.3)
	endBanner.Size = UDim2.new(0.8, 0, 0, 50)
	endBanner.BackgroundTransparency = 0.2
	endBanner.BackgroundColor3 = Color3.fromRGB(15, 15, 20)
	endBanner.TextStrokeTransparency = 0.5
	endBanner.Visible = false
	Instance.new("UICorner", endBanner).CornerRadius = UDim.new(0, 10)
	local emax = Instance.new("UISizeConstraint")
	emax.MaxSize = Vector2.new(620, 50)
	emax.Parent = endBanner

	gui.Parent = player:WaitForChild("PlayerGui")

	ringFolder = Instance.new("Folder")
	ringFolder.Name = "ChaseRings"
	ringFolder.Parent = workspace
end

function ChaseController.Join()
	if invited and workspace:GetServerTimeNow() < invited.joinUntil then
		Remotes.JoinChase:FireServer(invited.chaseId)
		invited = nil
		invite.Visible = false
	end
end

-- Zone ring: RING_SEGMENTS see-through neon bars on the ground (local parts, no collisions or queries).
local function newRing(): { BasePart }
	local list = {}
	for _ = 1, RING_SEGMENTS do
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Material = Enum.Material.Neon
		p.Color = RED
		p.Transparency = 0.45
		p.Parent = ringFolder
		table.insert(list, p)
	end
	return list
end

local function placeRing(s: Seen)
	local c, r = s.centre :: Vector3, s.info.radius
	local len = 2 * math.pi * r / RING_SEGMENTS + 1
	local cfs = table.create(RING_SEGMENTS)
	for i, p in s.ring do
		local a = (i - 0.5) / RING_SEGMENTS * 2 * math.pi
		p.Size = Vector3.new(len, 3, 1.5)
		cfs[i] = CFrame.new(c + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)) * CFrame.Angles(0, -a - math.pi / 2, 0)
	end
	workspace:BulkMoveTo(s.ring, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

local function drop(id: number)
	local s = seen[id]
	if not s then
		return
	end
	seen[id] = nil
	for _, p in s.ring do
		p:Destroy()
	end
	if s.billboard then
		s.billboard:Destroy()
	end
end

local function onUpdate(info)
	if typeof(info) ~= "table" or typeof(info.chaseId) ~= "number" then
		return
	end
	local s = seen[info.chaseId]
	if not s then
		s = { info = info, at = 0, ring = newRing() }
		seen[info.chaseId] = s
	end
	s.info, s.at = info, os.clock()
end

local function billboard(model: Model): BillboardGui
	local b = Instance.new("BillboardGui")
	b.Name = "ChaseHP"
	b.Size = UDim2.fromOffset(140, 22)
	b.StudsOffsetWorldSpace = Vector3.new(0, 7, 0)
	b.AlwaysOnTop = true
	b.MaxDistance = 600
	b.Adornee = model.PrimaryPart
	local fill = bar(b, UDim2.fromScale(1, 1), UDim2.new())
	fill.Parent.Name = "Back"
	b.Parent = model.PrimaryPart
	return b
end

local function step()
	local now = os.clock()
	local mine: Seen? = nil
	for id, s in seen do
		if now - s.at > STALE then
			drop(id)
			continue
		end
		local info = s.info
		if info.role then
			mine = s
		end
		-- The car's live position when it's streamed in (smooth), else the last update.
		if not (s.model and s.model.Parent) then
			s.model = carOf(id)
		end
		local primary = s.model and s.model.PrimaryPart
		local target = if primary then Vector3.new(primary.Position.X, 0.5, primary.Position.Z)
			else Vector3.new(info.x, 0.5, info.z)
		s.centre = if s.centre then s.centre:Lerp(target, 0.2) else target
		placeRing(s)
		if primary and not (s.billboard and s.billboard.Parent) then
			s.billboard = billboard(s.model :: Model)
		end
		if s.billboard then
			local fill = (s.billboard :: any).Back.Fill :: Frame
			fill.Size = UDim2.fromScale(math.clamp(info.hp / info.maxHp, 0, 1), 1)
		end
	end
	hud.Visible = mine ~= nil
	local touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	hud.Position = UDim2.new(1, if touch then -96 else -12, 0, 2)
	if mine then
		local info = mine.info
		hudTitle.Text = if info.phase == 2 and info.owner then "PHASE 2 · OWNER'S LAST CHANCE" elseif info.phase == 2 then "PHASE 2 · LAST CHANCE"
			elseif info.ownerOnly then "CHASE · OWNER ONLY" else "CHASE"
		hudTitle.TextColor3 = if info.phase == 2 then Color3.fromRGB(255, 200, 40) else Color3.new(1, 1, 1)
		local who = if info.role == "holder" then "You have the " .. info.carName
			else ("%s has the %s"):format(info.holder, info.carName)
		-- The thief of a player car sees their delivery deadline; everyone else their chase time.
		hudInfo.Text = if info.deliver then ("%s  ·  deliver in %s"):format(who, clock(info.timeLeft))
			else ("%s  ·  %s left"):format(who, clock(info.timeLeft))
		hpFill.Size = UDim2.fromScale(math.clamp(info.hp / info.maxHp, 0, 1), 1)
		hpText.Text = ("HP %d / %d"):format(info.hp, info.maxHp)
	end
	if invited then
		local left = invited.joinUntil - workspace:GetServerTimeNow()
		if left <= 0 then
			invited = nil
			invite.Visible = false
		else
			inviteText.Text = ("Chase for a %s nearby! %ds to join"):format(invited.carName, math.ceil(left))
		end
	end
end

local function onInvite(info)
	if typeof(info) ~= "table" or typeof(info.chaseId) ~= "number" or typeof(info.joinUntil) ~= "number" then
		return
	end
	invited = { chaseId = info.chaseId, carName = tostring(info.carName), joinUntil = info.joinUntil }
	(invite :: any).Join.Text = if UserInputService.KeyboardEnabled then "JOIN (J)" else "JOIN"
	invite.Visible = Settings.Get("ChaseInvites") -- off: no banner, J still joins (SORA Alerts logs it)
end

local function onHit(info)
	if typeof(info) ~= "table" then
		return
	end
	local s = seen[info.chaseId]
	if s then
		s.info.hp = info.hp
	end
	pop("-10", RED, -50)
	if typeof(info.paid) == "number" and info.paid > 0 then
		pop(("+$%d"):format(info.paid), Color3.fromRGB(90, 255, 120), 50)
	end
end

local endShown = 0
local function onEnded(info)
	if typeof(info) ~= "table" then
		return
	end
	drop(info.chaseId)
	if invited and invited.chaseId == info.chaseId then
		invited = nil
		invite.Visible = false
	end
	endBanner.Text = tostring(info.text)
	endBanner.Visible = true
	local at = os.clock()
	endShown = at
	task.delay(4, function()
		if endShown == at then
			endBanner.Visible = false
		end
	end)
end

function ChaseController.Start()
	build()
	Remotes.ChaseUpdate.OnClientEvent:Connect(onUpdate)
	Remotes.ChaseInvite.OnClientEvent:Connect(onInvite)
	Remotes.ChaseHit.OnClientEvent:Connect(onHit)
	Remotes.ChaseEnded.OnClientEvent:Connect(onEnded)
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.J then
			ChaseController.Join()
		end
	end)
	RunService.RenderStepped:Connect(step)
end

return ChaseController
