-- Changing lights of the two towers. Stores the name of each tower's current colour set (Config.TowerLights.Sets) as a
-- workspace attribute, "SkyTowerLights" / "LatticeTowerLights"; TowerLightController colours the parts on each device.
-- By day the DaySet; at night a random set at nightfall and again after every ChangeEvery wait, never the same twice in a row.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config).TowerLights

local TowerLightService = {}

local function run(tower: string, sets)
	local nightSets = {}
	for name in sets do
		if name ~= Config.DaySet then
			table.insert(nightSets, name)
		end
	end
	local last: string? -- kept over the day, so a new night doesn't start with the set the last one ended with
	local timer: thread?

	local function step()
		timer = nil
		if not workspace:GetAttribute("IsNight") then
			workspace:SetAttribute(tower .. "Lights", Config.DaySet)
			return
		end
		local pick
		repeat
			pick = nightSets[math.random(#nightSets)]
		until pick ~= last
		last = pick
		workspace:SetAttribute(tower .. "Lights", pick)
		local wait = Config.ChangeEvery
		timer = task.delay(wait[1] + math.random() * (wait[2] - wait[1]), step)
	end

	workspace:GetAttributeChangedSignal("IsNight"):Connect(function()
		if timer then
			task.cancel(timer)
		end
		step()
	end)
	step()
end

function TowerLightService.Start()
	for tower, sets in Config.Sets do
		run(tower, sets)
	end
end

return TowerLightService
