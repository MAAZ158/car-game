-- Showroom labels (ShowBoard, and ListingBoard on a showroom display) are drawn AlwaysOnTop so the half see-through
-- showroom glass doesn't hide them. That also drew them through walls and floors, so each client checks line of
-- sight: a ray from the camera to each label in range, Config.LabelSight.Rate times a second. Parts with the
-- "SeeThrough" attribute (glass, set by the server), invisible parts, cars on show and characters let it through;
-- anything else (walls, slabs, roofs, other buildings, terrain) hides the label. Labels fade instead of popping.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)

local LabelSightController = {}

local cfg = Config.LabelSight
type Item = { obj: GuiObject, prop: string, base: number }
type Board = { gui: BillboardGui, items: { Item }, alpha: number, want: number }
local boards: { [BillboardGui]: Board } = {}

local PROPS = { "BackgroundTransparency", "TextTransparency", "TextStrokeTransparency", "ImageTransparency" }

local function track(gui: Instance)
	if not gui:IsA("BillboardGui") or (gui.Name ~= "ShowBoard" and gui.Name ~= "ListingBoard") or boards[gui] then
		return
	end
	local items = {}
	for _, obj in gui:GetDescendants() do
		if obj:IsA("GuiObject") then
			for _, prop in PROPS do
				local ok, v = pcall(function()
					return (obj :: any)[prop]
				end)
				if ok then
					table.insert(items, { obj = obj, prop = prop, base = v })
				end
			end
		end
	end
	gui.Enabled = false -- hidden until the first check says it's in sight
	boards[gui] = { gui = gui, items = items, alpha = 0, want = 0 }
end

local function apply(b: Board)
	for _, it in b.items do
		(it.obj :: any)[it.prop] = it.base + (1 - it.base) * (1 - b.alpha)
	end
	b.gui.Enabled = b.alpha > 0
end

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.IgnoreWater = true

local function passes(part: BasePart): boolean
	return part:GetAttribute("SeeThrough") == true or part.Transparency >= 0.95
end

-- True if nothing but see-through parts lies between the camera and the label.
local function inSight(from: Vector3, to: Vector3, base: { Instance }): boolean
	local skip = table.clone(base)
	local origin = from
	for _ = 1, cfg.MaxPassThrough do
		params.FilterDescendantsInstances = skip
		local hit = workspace:Raycast(origin, to - origin, params)
		if not hit then
			return true
		elseif hit.Instance:IsA("Terrain") or not passes(hit.Instance :: BasePart) then
			return false
		end
		table.insert(skip, hit.Instance)
		origin = hit.Position
	end
	return false
end

local function check()
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local from = cam.CFrame.Position
	local base: { Instance } = {}
	for _, name in { "Showrooms", "Listings", "Cars" } do -- cars never hide a label
		local f = workspace:FindFirstChild(name)
		if f then
			table.insert(base, f)
		end
	end
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(base, p.Character)
		end
	end
	local staff = workspace:FindFirstChild("Staff")
	if staff then
		table.insert(base, staff)
	end
	for gui, b in boards do
		local adornee = gui.Adornee :: BasePart?
		if not gui:IsDescendantOf(workspace) or not adornee then
			if not gui.Parent then
				boards[gui] = nil
			end
			continue
		end
		if not gui.AlwaysOnTop then -- the engine already hides it behind geometry (Car Market listings)
			b.want = 1
			continue
		end
		local at = adornee.Position + gui.StudsOffsetWorldSpace
		local far = (at - from).Magnitude > gui.MaxDistance
		b.want = if not far and inSight(from, at, base) then 1 else 0
	end
end

function LabelSightController.Start()
	for _, name in { "Showrooms", "Listings" } do
		task.spawn(function()
			local folder = workspace:WaitForChild(name)
			for _, d in folder:GetDescendants() do
				track(d)
			end
			folder.DescendantAdded:Connect(function(d)
				-- The board is filled in before it's parented, but give it a frame anyway.
				task.defer(track, d)
			end)
		end)
	end
	RunService.RenderStepped:Connect(function(dt)
		local step = dt / cfg.FadeTime
		for _, b in boards do
			if b.alpha ~= b.want then
				b.alpha = if b.want > b.alpha then math.min(b.want, b.alpha + step) else math.max(b.want, b.alpha - step)
				apply(b)
			end
		end
	end)
	while true do
		check()
		task.wait(1 / cfg.Rate)
	end
end

return LabelSightController
