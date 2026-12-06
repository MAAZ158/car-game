-- Switches tagged neon signs, streetlights and headlights on at night and off by day, on this device only.
-- Works with streaming: parts that stream in later get the current state from the tag-added signal.
local CollectionService = game:GetService("CollectionService")

local TAGS = { "NeonSign", "StreetLight", "Headlight" }
local DAY_DIM = 0.55

local LightingController = {}

local function apply(inst: Instance, night: boolean)
	if not inst:IsA("BasePart") then
		return
	end
	local color = inst:GetAttribute("NeonColor")
	if typeof(color) == "Color3" then
		inst.Material = night and Enum.Material.Neon or Enum.Material.SmoothPlastic
		inst.Color = night and color or color:Lerp(Color3.new(0, 0, 0), DAY_DIM)
	end
	for _, child in inst:GetChildren() do
		if child:IsA("Light") then
			child.Enabled = night
		end
	end
end

local function applyAll()
	local night = workspace:GetAttribute("IsNight") == true
	for _, tag in TAGS do
		for _, inst in CollectionService:GetTagged(tag) do
			apply(inst, night)
		end
	end
end

function LightingController.Start()
	for _, tag in TAGS do
		CollectionService:GetInstanceAddedSignal(tag):Connect(function(inst)
			apply(inst, workspace:GetAttribute("IsNight") == true)
		end)
	end
	workspace:GetAttributeChangedSignal("IsNight"):Connect(applyAll)
	applyAll()
end

return LightingController
