-- Thief feedback for driven cars (Phase 4 playtest): on foot within Steal.JackRange of someone's driven, stealable car,
-- a billboard over it says "Too fast - make it slow down to steal" while it's faster than JackSpeedThreshold, then
-- fills a ring for JackHoldTime while it's slow. When the server opens the jack window the hint hides and the Steal
-- prompt shows (UnlockBarController). Local only: the ring is this client's guess, the server's timer decides.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local CarReach = require(ReplicatedStorage.Shared.CarReach)
local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local JackHintController = {}

local board: BillboardGui
local label: TextLabel
local ring: Frame
local halves: { UIGradient } = {}
local jackOpen: { [Model]: boolean } = {} -- not weak: Instance keys there can be collected while the car exists
local target: Model? = nil
local slowSince: number? = nil

-- A ring of two clipped halves; each half's stroke gradient hides part of it, rotated to show `p` of the circle
-- clockwise from the top.
local function makeRing(parent: Instance): Frame
	local holder = Instance.new("Frame")
	holder.BackgroundTransparency = 1
	holder.Size = UDim2.fromOffset(44, 44)
	holder.AnchorPoint = Vector2.new(0.5, 1)
	holder.Position = UDim2.fromScale(0.5, 1)
	holder.Parent = parent
	for i, side in { "Right", "Left" } do
		local clip = Instance.new("Frame")
		clip.Name = side
		clip.BackgroundTransparency = 1
		clip.ClipsDescendants = true
		clip.Size = UDim2.fromScale(0.5, 1)
		clip.Position = UDim2.fromScale(if side == "Right" then 0.5 else 0, 0)
		clip.Parent = holder
		local circle = Instance.new("Frame")
		circle.BackgroundTransparency = 1
		circle.Size = UDim2.fromScale(2, 1)
		circle.Position = UDim2.fromScale(if side == "Right" then -1 else 0, 0)
		circle.Parent = clip
		Instance.new("UICorner", circle).CornerRadius = UDim.new(0.5, 0)
		local stroke = Instance.new("UIStroke")
		stroke.Thickness = 6
		stroke.Color = Color3.fromRGB(0, 220, 120)
		stroke.Parent = circle
		local gradient = Instance.new("UIGradient")
		gradient.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.5, 0),
			NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1),
		})
		gradient.Parent = stroke
		halves[i] = gradient
	end
	return holder
end

local function setRing(p: number)
	-- The visible half-plane turns clockwise: right half covers 0..50 %, left half 50..100 %.
	halves[1].Rotation = math.clamp(p, 0, 0.5) * 360
	halves[2].Rotation = 180 + math.clamp(p - 0.5, 0, 0.5) * 360
end

local function build()
	board = Instance.new("BillboardGui")
	board.Name = "JackHint"
	board.Size = UDim2.fromOffset(280, 96)
	board.StudsOffset = Vector3.new(0, 6, 0)
	board.AlwaysOnTop = true
	board.ResetOnSpawn = false
	board.Enabled = false
	label = Instance.new("TextLabel")
	label.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	label.BackgroundTransparency = 0.2
	label.Size = UDim2.new(1, 0, 0, 40)
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Parent = board
	Instance.new("UICorner", label).CornerRadius = UDim.new(0, 8)
	ring = makeRing(board)
	board.Parent = player:WaitForChild("PlayerGui")
end

-- The nearest car worth a hint: driven by someone else, stealable, not a world spawn, within JackRange of you.
local function findTarget(root: BasePart): Model?
	local best, bestDist = nil, Config.Steal.JackRange
	local cars = workspace:FindFirstChild("Cars")
	for _, m in cars and cars:GetChildren() or {} do
		local primary = m:IsA("Model") and m.PrimaryPart
		local seat = primary and m:FindFirstChildWhichIsA("VehicleSeat", true)
		if seat and seat.Occupant and m:GetAttribute("Stealable") == true and m:GetAttribute("SpawnId") == nil
			and m:GetAttribute("OwnerUserId") ~= player.UserId then
			local d = CarReach.Distance(m, root.Position)
			if d <= bestDist then
				best, bestDist = m, d
			end
		end
	end
	return best
end

local function update()
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local m = humanoid and root and humanoid.SeatPart == nil and findTarget(root) or nil
	if m ~= target then
		target, slowSince = m, nil
	end
	if not m or jackOpen[m] then
		board.Enabled = false
		return
	end
	board.Adornee = m.PrimaryPart
	board.Enabled = true
	local now = os.clock()
	if (m.PrimaryPart :: BasePart).AssemblyLinearVelocity.Magnitude > Config.Steal.JackSpeedThreshold then
		slowSince = nil
		label.Text = "Too fast - make it slow down to steal"
		ring.Visible = false
	else
		slowSince = slowSince or now
		label.Text = "Stay close..."
		ring.Visible = true
		setRing((now - (slowSince :: number)) / Config.Steal.JackHoldTime)
	end
end

function JackHintController.Start()
	build()
	Remotes.JackWindow.OnClientEvent:Connect(function(model, open)
		if typeof(model) == "Instance" and model:IsA("Model") then
			jackOpen[model] = if open then true else nil
		end
	end)
	local acc = 0
	RunService.RenderStepped:Connect(function(dt)
		acc += dt
		if acc >= 0.05 then
			acc = 0
			for m in jackOpen do
				if not m.Parent then
					jackOpen[m] = nil
				end
			end
			update()
		end
	end)
end

return JackHintController
