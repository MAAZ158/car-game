-- Step lines on the dealership escalators (moving) and stairs (still). FloorService tags each tread "EscalatorTread"
-- with an EscalatorSpeed attribute. Only treads within Escalator.AnimateRange of the camera get lines, and only those
-- move, so far-away plots cost nothing. Purely visual: the server's tread velocity does the carrying.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)

local EscalatorController = {}

local STEP = 1.25 -- studs between step lines
local LINE = 0.15 -- line thickness, studs
type Lines = { gui: SurfaceGui, belt: Frame, len: number, speed: number }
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

function EscalatorController.Start()
	RunService.RenderStepped:Connect(function()
		local now = os.clock()
		for _, a in active do
			if a.speed > 0 then
				-- Lines move toward the top end and wrap every STEP studs.
				a.belt.Position = UDim2.fromScale(0, ((now * a.speed) % STEP - STEP) / a.len)
			end
		end
	end)
	local range = Config.Escalator.AnimateRange
	while true do
		local cam = workspace.CurrentCamera.CFrame.Position
		for _, tread in CollectionService:GetTagged("EscalatorTread") do
			local near = tread:IsDescendantOf(workspace) and (tread.Position - cam).Magnitude < range
			if near and not active[tread] then
				active[tread] = make(tread)
			elseif not near and active[tread] then
				active[tread].gui:Destroy()
				active[tread] = nil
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
