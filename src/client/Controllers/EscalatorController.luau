-- New dealerships (tread attribute Steps): dark steps that move, in place of the plain tread, which only shows from afar.
-- Old ones: step lines on the dealership escalators (moving) and stairs (still). FloorService tags each tread "EscalatorTread"
-- with an EscalatorSpeed attribute. Only treads within Escalator.AnimateRange of the camera get lines, and only those
-- move, so far-away plots cost nothing. Purely visual: the server's tread velocity does the carrying.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)

local EscalatorController = {}

local STEP = 1.25 -- studs between step lines
local LINE = 0.15 -- line thickness, studs
type Lines = { gui: Instance, belt: Frame?, len: number, speed: number, steps: { BasePart }?, foot: CFrame?, run: number?, rise: number? }
local active: { [BasePart]: Lines } = {}

local function make(tread: BasePart): Lines
	local len = tread.Size.X
	local speed = tread:GetAttribute("EscalatorSpeed") or 0
	local n = math.ceil(len / STEP) + 1
	local gui = Instance.new("SurfaceGui")
	gui.Name = "StepLines"
	gui.Face = Enum.NormalId.Top
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 20
	gui.LightInfluence = 0 -- they glow at night
	gui.ClipsDescendants = true
	local belt = Instance.new("Frame")
	belt.Name = "Belt"
	belt.BackgroundTransparency = 1
	-- On a Top-face SurfaceGui the gui's Y runs along the part's X (0 = the low end), and its X across the tread.
	belt.Size = UDim2.fromScale(1, n * STEP / len)
	for k = 0, n - 1 do
		local line = Instance.new("Frame")
		line.BorderSizePixel = 0
		line.BackgroundColor3 = if speed > 0 then Color3.fromRGB(40, 200, 255) else Color3.fromRGB(160, 160, 180)
		line.BackgroundTransparency = 0.25
		line.Size = UDim2.fromScale(1, LINE / (n * STEP))
		line.Position = UDim2.fromScale(0, k / n)
		line.Parent = belt
	end
	belt.Parent = gui
	gui.Parent = tread -- local only
	return { gui = gui, belt = belt, len = len, speed = speed }
end

-- Moving steps: one block per stud of height, level, running along the tread. Local parts, no collision.
local function makeSteps(tread: BasePart, count: number): Lines
	local len, x = tread.Size.X, tread.CFrame.RightVector
	local flat = Vector3.new(x.X, 0, x.Z)
	local run, rise = flat.Magnitude * len, x.Y * len
	local foot = (tread.CFrame * CFrame.new(-len / 2, tread.Size.Y / 2, 0)).Position -- the low end of its top edge
	local box = Instance.new("Model")
	box.Name = "Steps"
	local steps = {}
	for i = 1, count do
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = "Step", true, false, false, false, false
		p.Size = Vector3.new(run / count, 1, tread.Size.Z - 0.1)
		p.Color, p.Material = Color3.fromRGB(38, 36, 36), Enum.Material.DiamondPlate
		p.Parent = box
		steps[i] = p
	end
	box.Parent = tread -- local only
	tread.LocalTransparencyModifier = 1
	return { gui = box, len = len, speed = tread:GetAttribute("EscalatorSpeed") or 0, steps = steps, run = run, rise = rise,
		foot = CFrame.fromMatrix(foot, flat.Unit, Vector3.yAxis) }
end

local parts, frames = {}, {} -- this frame's steps, moved in one call
local function moveSteps(a: Lines, now: number)
	local n = #a.steps
	local shift = now * a.speed / a.len * n
	for i, p in a.steps do
		local s = (i + shift) % n -- place along the ramp, in steps
		-- Its middle lies on the tread; at the top it slides in under the landing
		local y = math.min((s + 0.5) / n * a.rise, a.rise)
		table.insert(parts, p)
		table.insert(frames, a.foot * CFrame.new(math.min(s + 0.5, n - 0.5) / n * a.run, y - 0.5, 0))
	end
end

function EscalatorController.Start()
	RunService.RenderStepped:Connect(function()
		local now = os.clock()
		table.clear(parts)
		table.clear(frames)
		for _, a in active do
			if a.steps then
				moveSteps(a, now)
			elseif a.speed > 0 then
				-- Lines move toward the top end and wrap every STEP studs.
				a.belt.Position = UDim2.fromScale(0, ((now * a.speed) % STEP - STEP) / a.len)
			end
		end
		if #parts > 0 then
			workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end)
	local range = Config.Escalator.AnimateRange
	while true do
		local cam = workspace.CurrentCamera.CFrame.Position
		for _, tread in CollectionService:GetTagged("EscalatorTread") do
			local near = tread:IsDescendantOf(workspace) and (tread.Position - cam).Magnitude < range
			if near and not active[tread] then
				local steps = tread:GetAttribute("Steps")
				active[tread] = if steps then makeSteps(tread, steps) else make(tread)
			elseif not near and active[tread] then
				active[tread].gui:Destroy()
				active[tread] = nil
				tread.LocalTransparencyModifier = 0
			end
		end
		for tread, a in active do
			if not tread:IsDescendantOf(workspace) then
				a.gui:Destroy()
				active[tread] = nil
			end
		end
		task.wait(0.5)
	end
end

return EscalatorController
