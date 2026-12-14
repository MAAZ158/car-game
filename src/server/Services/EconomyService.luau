-- Instant sell at the garage terminal (InstantSellPercent of the car's value) and net worth (cash + owned cars,
-- beginner cars excluded), shown first in the player list. Design doc §9, §14; PHASE6_PLAN.md §1-§3.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local VehicleService = require(script.Parent.VehicleService)
local DealershipService = require(script.Parent.DealershipService)
local EarningsService = require(script.Parent.EarningsService)
local ProgressService = require(script.Parent.ProgressService)

local cfg = Config.Economy
local EconomyService = {}

local function notify(player: Player, text: string, kind: string?)
	Remotes.Notify:FireClient(player, text, kind)
end

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

function EconomyService.SellPrice(record: { [string]: any }): number
	return math.floor(record.BaseValue * cfg.InstantSellPercent)
end

-- A car stolen from you is still a record in your data until it's delivered or handed over when its chase ends,
-- so it keeps counting for you until then. A stolen world spawn counts for nobody until it's delivered.
function EconomyService.GetNetWorth(player: Player): number?
	local data = DataService.GetData(player)
	if not data then
		return nil
	end
	local total = data.Cash
	for _, record in data.Cars do
		if not record.IsBeginner then
			total += record.BaseValue
		end
	end
	return total
end

local function refresh(player: Player)
	local stats = player:FindFirstChild("leaderstats")
	local value = stats and stats:FindFirstChild("NetWorth") :: IntValue?
	local worth = value and EconomyService.GetNetWorth(player)
	if value and worth and value.Value ~= worth then
		value.Value = worth
	end
end

-- Whether a car can be instant-sold right now. The garage list and the sale both use this, so they always agree.
-- Returns canSell, why (short refusal text), holdLeft (seconds left of the stolen-car hold).
-- forListing (Phase 8, listing from SORA): the active car parked out in the city can be listed too, if no other
-- player is within Pad.CityListRange of it (else listing then unlisting would whisk it away from a thief).
local function sellInfo(player: Player, uuid: string, record: { [string]: any }, stolen: { [string]: boolean },
	forListing: boolean?): (boolean, string?, number?)
	if record.IsBeginner then
		return false, "Beginner car"
	end
	if stolen[uuid] then
		return false, "Stolen"
	end
	local active = VehicleService.GetActiveCar(player)
	if active and active:GetAttribute("CarUuid") == uuid then
		local seat = active:FindFirstChildWhichIsA("VehicleSeat", true)
		if active:GetAttribute("InChase") then
			return false, "In a chase"
		elseif VehicleService.IsProtected(active) then
			return false, "Not safe now"
		elseif active:GetAttribute("ContractId") then
			return false, "On a contract"
		elseif not active:GetAttribute("InDealership") then
			if not forListing then
				return false, "Out in the city"
			end
			local pos = active:GetPivot().Position
			for _, other in Players:GetPlayers() do
				local root = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
				if root and (root.Position - pos).Magnitude <= Config.Pad.CityListRange then
					return false, "Drive it to your dealership first"
				end
			end
			if seat and seat.Occupant then
				return false, "Get out first"
			end
		elseif seat and seat.Occupant then
			return false, "Get out first"
		end
	end
	if record.ForSale then
		return false, "Listed for sale"
	end
	local data = DataService.GetData(player)
	if not forListing and data and DataService.ShownSlot(data, uuid) then -- locked; it can still go up for sale there
		return false, "On display"
	end
	local holdLeft = (record.StolenDeliveredAt or 0) + cfg.StolenSellHold - os.time()
	if holdLeft > 0 then
		return false, ("Just stolen, wait %d:%02d"):format(holdLeft // 60, holdLeft % 60), holdLeft
	end
	return true
end

-- Extra columns for each garage-list row (DealershipService.OpenGarage).
local function rowInfo(player: Player, uuid: string, record: { [string]: any }, stolen: { [string]: boolean })
	local canSell, why, holdLeft = sellInfo(player, uuid, record, stolen)
	return { sellPrice = EconomyService.SellPrice(record), canSell = canSell, why = why, holdLeft = holdLeft,
		storedCash = record.StoredCash or 0, collectDistance = EarningsService.CollectDistance(record) }
end

local function onInstantSell(player: Player, uuid: unknown)
	if not RateLimit.Allow(player, "InstantSell", cfg.SellCooldown) then
		notify(player, "Wait a moment before selling another car.")
		return
	end
	local data = DataService.GetData(player)
	local record = data and typeof(uuid) == "string" and data.Cars[uuid]
	if not record then
		return
	end
	local zone = DealershipService.GetGarageZone(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not zone or not root or (root.Position - zone.Position).Magnitude > Config.Garage.RequestRange then
		notify(player, "Go to your garage to sell a car.")
		return
	end
	local ok, why = sellInfo(player, uuid :: string, record, DealershipService.StolenUuids(player))
	if not ok then
		notify(player, ("Can't sell: %s."):format(why or "not now"))
		return
	end
	local active = VehicleService.GetActiveCar(player)
	if active and active:GetAttribute("CarUuid") == uuid and not VehicleService.Despawn(active) then
		notify(player, "Can't sell: not safe now.")
		return
	end
	-- No yield between removing the car and paying, so a sale is all-or-nothing.
	local price = EconomyService.SellPrice(record)
	data.Cars[uuid :: string] = nil
	DataService.AddCash(player, price)
	refresh(player)
	DealershipService.OpenGarage(player)
	local car = CarCatalog[record.ModelId]
	notify(player, ("Sold %s for %s"):format(car and car.Name or "car", money(price)), "sale")
	ProgressService.Event(player, "sell")
end

EconomyService.SellCheck = sellInfo -- ListingService: listing follows the same rules

function EconomyService.Init()
	DealershipService.SellInfo = rowInfo
	Remotes.InstantSell.OnServerEvent:Connect(onInstantSell)
end

function EconomyService.Start()
	-- Cash and cars change in many places (bids, chase pay, steals, deliveries, offline messages); polling can't miss one.
	while true do
		for _, player in Players:GetPlayers() do
			refresh(player)
		end
		task.wait(1)
	end
end

return EconomyService
