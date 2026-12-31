-- Switches tagged neon signs, streetlights and headlights on at night and off by day, on this device only.
-- Works with streaming: parts that stream in later get the current state from the tag-added signal.
-- Sign parts: NeonColor = glowing neon part; TextColor = dark panel whose SurfaceGui text glows at night.
-- Headlights: only on while the car's Headlights attribute is true, day or night: the driver's choice (HeadlightController).
-- NeonEffect = "Flicker" (drops out briefly now and then) or "Cycle" (hue drifts slowly), night only.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local TAGS = { "NeonSign", "StreetLight", "Headlight" }
local DAY_DIM = 0.55
local CYCLE_SPEED = 0.025 -- hue turns per second
local EFFECT_RATE = 1 / 20 -- effect updates per second cap

local LightingController = {}

local effects: { [BasePart]: { phase: number, offUntil: number, nextFlicker: number } } = {}

local function isNight()
	return workspace:GetAttribute("IsNight") == true
end

local function setColor(inst: BasePart, color: Color3)
	if inst:GetAttribute("NeonColor") then
		inst.Color = color
	end
	for _, gui in inst:GetChildren() do
		if gui:IsA("SurfaceGui") then
			for _, label in gui:GetChildren() do
				if label:IsA("TextLabel") then
					label.TextColor3 = color
				end
			end
		end
	end
end

local function apply(inst: Instance, night: boolean)
	if not inst:IsA("BasePart") then
		return
	end
	if inst.Name:match("^Headlight") then
		local car = inst:FindFirstAncestorWhichIsA("Model")
		while car and car:GetAttribute("CarId") == nil do
			car = car:FindFirstAncestorWhichIsA("Model")
		end
		night = car ~= nil and car:GetAttribute("Headlights") == true
	end
	night = night and not inst.Name:match("^Taillight") -- red only while braking or reversing (CarLightsController)
	local neon = inst:GetAttribute("NeonColor")
	local text = inst:GetAttribute("TextColor")
	local color = typeof(neon) == "Color3" and neon or text
	if typeof(neon) == "Color3" then
		inst.Material = night and Enum.Material.Neon or Enum.Material.SmoothPlastic
	end
	if typeof(color) == "Color3" then
		setColor(inst, night and color or color:Lerp(Color3.new(0, 0, 0), DAY_DIM))
	end
	for _, child in inst:GetChildren() do
		if child:IsA("Light") then
			child.Enabled = night
		elseif child:IsA("SurfaceGui") then
			child.LightInfluence = night and 0 or 1
			child.Brightness = night and 1.3 or 1
		end
	end
	if inst:GetAttribute("NeonEffect") then
		effects[inst] = effects[inst] or { phase = math.random(), offUntil = 0, nextFlicker = os.clock() + math.random() * 6 }
	end
end

local function applyAll()
	local night = isNight()
	for _, tag in TAGS do
		for _, inst in CollectionService:GetTagged(tag) do
			apply(inst, night)
		end
	end
end

local acc = 0
local function stepEffects(dt: number)
	acc += dt
	if acc < EFFECT_RATE or not isNight() then
		return
	end
	acc = 0
	local now = os.clock()
	for part, state in effects do
		if not part.Parent then
			effects[part] = nil
			continue
		end
		local base = part:GetAttribute("NeonColor") or part:GetAttribute("TextColor")
		local kind = part:GetAttribute("NeonEffect")
		if kind == "Cycle" then
			local h, s, v = base:ToHSV()
			setColor(part, Color3.fromHSV((h + state.phase + now * CYCLE_SPEED) % 1, s, v))
		elseif kind == "Flicker" then
			if now >= state.nextFlicker then
				state.offUntil = now + 0.05 + math.random() * 0.12
				-- mostly steady, sometimes a quick double flicker
				state.nextFlicker = now + (math.random() < 0.3 and 0.2 or 2 + math.random() * 6)
			end
			setColor(part, now < state.offUntil and base:Lerp(Color3.new(0, 0, 0), 0.8) or base)
		end
	end
end

function LightingController.Start()
	local watched: { [Instance]: boolean } = setmetatable({}, { __mode = "k" }) :: any
	local function track(inst: Instance)
		apply(inst, isNight())
		local node: Instance? = if inst.Name:match("^Headlight") then inst.Parent else nil
		while node and node:GetAttribute("CarId") == nil do
			node = node.Parent
		end
		if node and not watched[inst] then
			node:GetAttributeChangedSignal("Headlights"):Connect(function()
				apply(inst, isNight())
			end)
		end
		if not watched[inst] then -- a car's underglow / headlight colour changes when painted
			watched[inst] = true
			inst:GetAttributeChangedSignal("NeonColor"):Connect(function()
				apply(inst, isNight())
			end)
		end
	end
	for _, tag in TAGS do
		CollectionService:GetInstanceAddedSignal(tag):Connect(track)
		for _, inst in CollectionService:GetTagged(tag) do
			track(inst)
		end
		CollectionService:GetInstanceRemovedSignal(tag):Connect(function(inst)
			effects[inst] = nil
		end)
	end
	workspace:GetAttributeChangedSignal("IsNight"):Connect(applyAll)
	applyAll()
	RunService.Heartbeat:Connect(stepEffects)
end

return LightingController
