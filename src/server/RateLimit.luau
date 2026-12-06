-- Minimum time between requests, per player and per key (usually the remote's name). Every remote handler calls Allow first.
local Players = game:GetService("Players")

local last: { [Player]: { [string]: number } } = {}

Players.PlayerRemoving:Connect(function(player)
	last[player] = nil
end)

local RateLimit = {}

function RateLimit.Allow(player: Player, key: string, interval: number): boolean
	local now = os.clock()
	local times = last[player]
	if not times then
		times = {}
		last[player] = times
	end
	if times[key] and now - times[key] < interval then
		return false
	end
	times[key] = now
	return true
end

return RateLimit
