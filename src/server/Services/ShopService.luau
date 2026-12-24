-- Car paint (PHASE9_PLAN.md §5; moved from its own shop building into the garage, 2026-12-25). The owner parks one of
-- their cars in their garage and presses Customize: body paint, rims, underglow, headlights, 16 colours each
-- (Config.Customize.Palette). A colour is bought once per category and then works on all their cars; applying an
-- owned colour (or the default) is free. Every request needs the owner's own active car, standing in their own
-- garage, with them by it (DealershipService.CarInGarage). The look is saved on the car record (Customization) and
-- shown on every copy of the car (VehicleService). It never changes speed, earnings or value.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarLook = require(ReplicatedStorage.Shared.CarLook)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)
local PadService = require(script.Parent.PadService)

local cfg = Config.Customize
local ShopService = {}

local NAMES = { Paint = "body paint", Rims = "rims", Underglow = "underglow", Headlight = "headlights" }

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function notify(player: Player, text: string)
	Remotes.Notify:FireClient(player, text)
end

-- The player's car they can customize right now, and its record. uuid: the car the client means (nil when opening).
-- Returns nil and why if there is none.
local function carIn(player: Player, uuid: string?): (Model?, any, string?)
	local data = DataService.GetData(player)
	if not data or not PadService.Allowed(player) then
		return nil, nil, "Not during a chase or a Hot contract."
	end
	local car, why = DealershipService.CarInGarage(player)
	if not car then
		return nil, nil, why
	end
	local carUuid = car:GetAttribute("CarUuid")
	if uuid ~= nil and carUuid ~= uuid then
		return nil, nil, "That car isn't in your garage."
	end
	return car, data.Cars[carUuid], nil
end
ShopService.CarIn = carIn

local function send(player: Player, car: Model, record, open: boolean)
	local data = DataService.GetData(player)
	local car_ = CarCatalog[record.ModelId]
	Remotes.ShopState:FireClient(player, { open = open, uuid = car:GetAttribute("CarUuid"),
		name = car_ and car_.Name or "Car", look = record.Customization, owned = data.Colours, price = cfg.ColourPrice })
end

-- The garage's Customize prompt (DealershipService checks that it's the owner).
function ShopService.Open(who: Player)
	if not RateLimit.Allow(who, "ShopOpen", 1) then
		return
	end
	local car, record, why = carIn(who, nil)
	if not car then
		notify(who, why :: string)
		return
	end
	send(who, car, record, true)
end

-- C->S BuyColour(uuid, category, index): pays for the colour (once per category) and puts it on the car.
local function onBuy(player: Player, uuid: unknown, category: unknown, index: unknown)
	if not RateLimit.Allow(player, "BuyColour", cfg.BuyCooldown) or typeof(uuid) ~= "string"
		or not CarLook.Valid(category, index) then
		return
	end
	local cat, i = category :: string, index :: number
	local car, record, why = carIn(player, uuid :: string)
	if not car then
		notify(player, why :: string)
		return
	end
	local data = DataService.GetData(player)
	local owned = data.Colours[cat]
	local key = tostring(i)
	if not owned[key] then
		if data.Cash < cfg.ColourPrice then
			notify(player, ("You need %s for this colour."):format(money(cfg.ColourPrice)))
			return
		end
		-- No yield from here: the money and the unlock change together.
		if not DataService.AddCash(player, -cfg.ColourPrice) then
			notify(player, "Purchase failed.")
			return
		end
		owned[key] = true
		notify(player, ("Bought %s %s for %s! It works on all your cars."):format(cfg.Palette[i].Name, NAMES[cat],
			money(cfg.ColourPrice)))
	end
	record.Customization[cat] = i
	VehicleService.ApplyLook(car, record.Customization)
	send(player, car, record, false)
end

-- C->S ApplyLook(uuid, category, index?): puts an owned colour (or the default, index nil) on the car. Free.
local function onApply(player: Player, uuid: unknown, category: unknown, index: unknown)
	if not RateLimit.Allow(player, "ApplyLook", cfg.ApplyCooldown) or typeof(uuid) ~= "string"
		or typeof(category) ~= "string" or not table.find(CarLook.Categories, category)
		or (index ~= nil and not CarLook.Valid(category, index)) then
		return
	end
	local cat, i = category :: string, index :: number?
	local car, record, why = carIn(player, uuid :: string)
	if not car then
		notify(player, why :: string)
		return
	end
	local data = DataService.GetData(player)
	if i and not data.Colours[cat][tostring(i)] then
		notify(player, "Buy this colour first.")
		return
	end
	record.Customization[cat] = i
	VehicleService.ApplyLook(car, record.Customization)
	send(player, car, record, false)
end

function ShopService.Init()
	Remotes.BuyColour.OnServerEvent:Connect(onBuy)
	Remotes.ApplyLook.OnServerEvent:Connect(onApply)
	DealershipService.OpenCustomize = ShopService.Open
end

return ShopService
