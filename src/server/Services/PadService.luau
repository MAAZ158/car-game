-- SORA, the in-game pad (PHASE8_PLAN.md): when it may be used, and the data its Market, Garage and My Dealership
-- apps ask for. Every pad request is refused during a chase (InChase, ChaseService) or a Hot contract (HotContract,
-- ContractService); the client closes SORA then too. Listing itself is ListingService (ListCar / UnlistCar).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local PatchNotes = require(ReplicatedStorage.Shared.PatchNotes)

local PadService = {}

-- Set by ListingService: the Market app's rows for this player.
PadService.MarketRows = nil :: ((player: Player) -> { any })?

function PadService.Allowed(player: Player): boolean
	return not player:GetAttribute("InChase") and not player:GetAttribute("HotContract")
end

-- Keeps only Config.Settings keys, each of the right type and in range; anything else gets the default.
function PadService.CleanSettings(input: unknown): { [string]: any }
	local given = if typeof(input) == "table" then input :: { [any]: any } else {}
	local out = {}
	for key, spec in Config.Settings do
		local v = given[key]
		if typeof(spec) == "boolean" then
			out[key] = if typeof(v) == "boolean" then v else spec
		elseif typeof(spec[1]) == "number" then
			out[key] = if typeof(v) == "number" and v == v then math.clamp(v, spec[2], spec[3]) else spec[1]
		else
			out[key] = if typeof(v) == "string" and table.find(spec, v, 2) then v else spec[1]
		end
	end
	return out
end

function PadService.SendState(player: Player)
	local data = DataService.GetData(player)
	if data then
		Remotes.PadState:FireClient(player, { settings = PadService.CleanSettings(data.Settings),
			lastSeenUpdate = data.LastSeenUpdate })
	end
end

function PadService.SendGarage(player: Player)
	local rows = DealershipService.GarageRows(player)
	local zone = DealershipService.GetGarageZone(player)
	if rows then
		Remotes.PadGarage:FireClient(player, { cars = rows, home = zone and zone.Position,
			maxListings = Config.Market.MaxListings })
	end
end

local function request(name: string, handler: (Player) -> ())
	Remotes[name].OnServerEvent:Connect(function(player: Player)
		if RateLimit.Allow(player, name, Config.Pad.RequestCooldown) and PadService.Allowed(player) then
			handler(player)
		end
	end)
end

local function newest(): number
	return PatchNotes[1] and PatchNotes[1].Id or 0
end

function PadService.Init()
	-- Settings and seen updates are harmless, so they work in a chase too (not Allowed-gated).
	Remotes.GetPadState.OnServerEvent:Connect(function(player)
		if RateLimit.Allow(player, "GetPadState", Config.Pad.RequestCooldown) then
			PadService.SendState(player)
		end
	end)
	Remotes.SaveSettings.OnServerEvent:Connect(function(player, settings)
		local data = DataService.GetData(player)
		if data and RateLimit.Allow(player, "SaveSettings", Config.SettingsCooldown) then
			data.Settings = PadService.CleanSettings(settings)
			PadService.SendState(player) -- the client takes the clamped values
		end
	end)
	Remotes.SeenUpdates.OnServerEvent:Connect(function(player, id)
		local data = DataService.GetData(player)
		if data and typeof(id) == "number" and id == id and RateLimit.Allow(player, "SeenUpdates", 2) then
			data.LastSeenUpdate = math.clamp(math.floor(id), data.LastSeenUpdate, newest())
			PadService.SendState(player)
		end
	end)
	-- On load: the client may have asked before its profile was ready.
	task.spawn(function()
		local sent: { [Player]: boolean } = setmetatable({}, { __mode = "k" }) :: any
		while true do
			task.wait(1)
			for _, p in game:GetService("Players"):GetPlayers() do
				if not sent[p] and DataService.GetData(p) then
					sent[p] = true
					PadService.SendState(p)
				end
			end
		end
	end)

	request("GetPadGarage", PadService.SendGarage)
	request("GetMarketListings", function(player)
		if PadService.MarketRows then
			Remotes.MarketListings:FireClient(player, PadService.MarketRows(player))
		end
	end)
end

return PadService
