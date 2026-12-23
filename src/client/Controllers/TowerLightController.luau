-- Colours the lit parts of the two towers, on this device only. The server picks the set (TowerLightService).
-- Parts: tag "TowerLight", attributes Tower ("SkyTower" / "LatticeTower") and Zone ("A" / "B" / "C").
-- Not tagged NeonSign: LightingController would recolour them too.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config).TowerLights

local TAG = "TowerLight"
local FADE = TweenInfo.new(Config.FadeTime, Enum.EasingStyle.Linear)

local TowerLightController = {}

local function colorOf(part: Instance): Color3?
	local sets = Config.Sets[part:GetAttribute("Tower")]
	local set = sets and sets[workspace:GetAttribute(part:GetAttribute("Tower") .. "Lights")]
	return set and set[part:GetAttribute("Zone")]
end

-- A part that streams in (or is there when the player joins) gets the current colour at once.
local function show(part: Instance)
	local color = colorOf(part)
	if color then
		(part :: BasePart).Color = color
	end
end

function TowerLightController.Start()
	for tower in Config.Sets do
		workspace:GetAttributeChangedSignal(tower .. "Lights"):Connect(function()
			for _, part in CollectionService:GetTagged(TAG) do
				local color = part:GetAttribute("Tower") == tower and colorOf(part)
				if color then
					TweenService:Create(part, FADE, { Color = color }):Play()
				end
			end
		end)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(show)
	for _, part in CollectionService:GetTagged(TAG) do
		show(part)
	end
end

return TowerLightController
