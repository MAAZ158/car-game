-- SORA, the in-game pad (PHASE8_PLAN.md): when it may be used, and the data its Market, Garage and My Dealership
-- apps ask for. Every pad request is refused during a chase (InChase, ChaseService) or a Hot contract (HotContract,
-- ContractService); the client closes SORA then too. Listing itself is ListingService (ListCar / UnlistCar).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DealershipService = require(script.Parent.DealershipService)

local PadService = {}

-- Set by ListingService: the Market app's rows for this player.
PadService.MarketRows = nil :: ((player: Player) -> { any })?

function PadService.Allowed(player: Player): boolean
	return not player:GetAttribute("InChase") and not player:GetAttribute("HotContract")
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

function PadService.Init()
	request("GetPadGarage", PadService.SendGarage)
	request("GetMarketListings", function(player)
		if PadService.MarketRows then
			Remotes.MarketListings:FireClient(player, PadService.MarketRows(player))
		end
	end)
end

return PadService
