-- Studio playtests only: the "+$10,000" test cash button (client/Controllers/StudioCashController).
-- Outside Studio this does nothing, and Remotes doesn't even create the StudioAddCash remote.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local StudioTestService = {}

function StudioTestService.Init()
	if not RunService:IsStudio() then
		return
	end
	local Config = require(ReplicatedStorage.Shared.Config)
	local Remotes = require(ReplicatedStorage.Shared.Remotes)
	local RateLimit = require(ServerScriptService.Util.RateLimit)
	local DataService = require(script.Parent.DataService)
	Remotes.StudioAddCash.OnServerEvent:Connect(function(player)
		if RunService:IsStudio() and RateLimit.Allow(player, "StudioAddCash", 0.5) then
			DataService.AddCash(player, Config.Studio.TestCashAmount)
		end
	end)
end

return StudioTestService
