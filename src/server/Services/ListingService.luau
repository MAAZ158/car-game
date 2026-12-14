-- Showroom trading (PHASE7_PLAN.md): list a stored car on a display spot (the marketplace building, or your own
-- showroom), and other players walk up and buy it at the listed price. Listings live only in this server's memory
-- (record.ForSale / SalePrice mirror them, and DataService clears both on load), so a listing never outlives its
-- seller's session. A listed car is an anchored display model in workspace.Listings: nobody can drive or steal it.
-- Purchase protection (owner's option B): the buyer's car can't be stolen for Economy.ProtectionDays if the price was
-- >= ProtectionMinPricePercent x value, the seller had owned it >= ProtectionMinOwnedHours, and the car hadn't been
-- protected in the last ProtectionCooldownDays (LastProtectedAt travels with the record).
local HttpService = game:GetService("HttpService")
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
local EconomyService = require(script.Parent.EconomyService)
local PadService = require(script.Parent.PadService)
local ProgressService = require(script.Parent.ProgressService)
local ShowroomService = require(script.Parent.ShowroomService)

local cfg = Config.Market
local econ = Config.Economy
local ListingService = {}

type Listing = { id: string, seller: Player, uuid: string, where: string, spot: number, price: number, model: Model,
	gui: BillboardGui }
local listings: { [string]: Listing } = {}
ListingService.Listings = listings -- read by playtest checks
local folder: Folder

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

local function carName(record): string
	local car = CarCatalog[record.ModelId]
	return car and car.Name or "car"
end

function ListingService.MinPrice(record): number
	return math.ceil(record.BaseValue * cfg.ListingMinPercent)
end

-- Why a sale of this record at this price gives the buyer no purchase protection (rule above); nil: it does.
function ListingService.NoProtectionReason(record, price: number, now: number?): string?
	now = now or os.time()
	local pct = econ.ProtectionMinPricePercent
	if price < math.ceil(record.BaseValue * pct) then
		return if pct >= 1 then "price under full value" else ("price under %d%% of value"):format(math.round(pct * 100))
	elseif now - (record.AcquiredAt or now) < econ.ProtectionMinOwnedHours * 3600 then
		return ("seller owned it less than %d h"):format(econ.ProtectionMinOwnedHours)
	elseif now - (record.LastProtectedAt or 0) < econ.ProtectionCooldownDays * 86400 then
		return ("protected in the last %d days"):format(econ.ProtectionCooldownDays)
	end
	return nil
end

function ListingService.Protects(record, price: number, now: number?): boolean
	return ListingService.NoProtectionReason(record, price, now) == nil
end

-- The protection line on the board and the Buy panel.
local function protectionText(record, price: number): (string, boolean)
	local why = ListingService.NoProtectionReason(record, price)
	if why then
		return "❌ Not protected — " .. why, false
	end
	return ("🛡️ Protected for %d days after purchase"):format(econ.ProtectionDays), true
end

local function mine(player: Player, where: string?): { Listing }
	local list = {}
	for _, l in listings do
		if l.seller == player and (where == nil or l.where == where) then
			table.insert(list, l)
		end
	end
	return list
end

local function byCar(player: Player, uuid: string): Listing?
	for _, l in listings do
		if l.seller == player and l.uuid == uuid then
			return l
		end
	end
	return nil
end

local function marketSpots(): number
	local market = workspace:FindFirstChild("Marketplace")
	local spots = market and market:FindFirstChild("Spots")
	local n = 0
	while n < cfg.Spots and spots and spots:FindFirstChild("MarketSpot" .. n + 1) do
		n += 1
	end
	return n
end

-- First free marketplace spot (number, marker). Showroom listings use their display (ShowroomService.PlaceForSale).
local function freeSpot(): (number?, BasePart?)
	local taken = {}
	for _, l in listings do
		if l.where == "Market" then
			taken[l.spot] = true
		end
	end
	local spots = workspace.Marketplace.Spots
	for i = 1, marketSpots() do
		if not taken[i] then
			return i, spots:FindFirstChild("MarketSpot" .. i) :: BasePart
		end
	end
	return nil
end

-- Free showroom displays (no car on show), free marketplace spots, displays bought.
local function freeCount(player: Player): (number, number, number)
	local data = DataService.GetData(player)
	local slots = data and data.Dealership.DisplaySlots or 0
	local shown = 0
	for _ in data and data.Dealership.Showroom or {} do
		shown += 1
	end
	local market = 0
	for _, l in listings do
		if l.where == "Market" then
			market += 1
		end
	end
	return slots - shown, marketSpots() - market, slots
end

-- Billboard text from the live record (stored cash grows while listed; the badge appears once the seller has owned
-- the car long enough).
local function refreshGui(l: Listing, record)
	local frame = l.gui:FindFirstChild("Frame")
	local text, protected = protectionText(record, l.price)
	frame.Title.Text = ("%s · %s"):format(carName(record), record.Rarity or "")
	frame.Price.Text = money(l.price)
	frame.Seller.Text = "Seller: " .. l.seller.DisplayName
	frame.Badge.Text = text
	frame.Badge.TextColor3 = if protected then Color3.fromRGB(90, 200, 255) else Color3.fromRGB(255, 140, 140)
	local stored = record.StoredCash or 0
	frame.Stored.Visible = stored > 0
	frame.Stored.Text = "+" .. money(stored) .. " stored"
	l.model:SetAttribute("Protected", protected)
end

local function makeGui(l: Listing)
	local gui = Instance.new("BillboardGui")
	gui.Name = "ListingBoard"
	gui.Size = UDim2.fromScale(12, 6) -- studs
	gui.StudsOffsetWorldSpace = Vector3.new(0, 7, 0)
	gui.MaxDistance = 90
	gui.AlwaysOnTop = l.where == "Showroom" -- the showroom glass hides it otherwise
	gui.LightInfluence = 0
	local frame = Instance.new("Frame")
	frame.Name = "Frame"
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundColor3 = Color3.fromRGB(20, 20, 28)
	frame.BackgroundTransparency = 0.2
	Instance.new("UICorner").Parent = frame
	local layout = Instance.new("UIListLayout")
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = frame
	for i, row in { { "Title", 0.2, Color3.new(1, 1, 1) }, { "Price", 0.26, Color3.fromRGB(120, 255, 140) },
		{ "Seller", 0.14, Color3.fromRGB(200, 200, 210) }, { "Badge", 0.2, Color3.fromRGB(90, 200, 255) },
		{ "Stored", 0.16, Color3.fromRGB(255, 215, 90) } } do
		local t = Instance.new("TextLabel")
		t.Name = row[1]
		t.LayoutOrder = i
		t.Size = UDim2.fromScale(0.94, row[2])
		t.BackgroundTransparency = 1
		t.TextScaled = true
		t.Font = if i <= 2 then Enum.Font.GothamBold else Enum.Font.Gotham
		t.TextColor3 = row[3]
		t.Parent = frame
	end
	frame.Parent = gui
	gui.Adornee = l.model.PrimaryPart
	gui.Parent = l.model
	l.gui = gui
end

local function remove(l: Listing)
	if listings[l.id] == l then
		listings[l.id] = nil
	end
	if l.model then
		l.model:Destroy()
	end
	local data = DataService.GetData(l.seller)
	local record = data and data.Cars[l.uuid]
	if record then
		record.ForSale, record.SalePrice = false, 0
	end
end

local function atGarage(player: Player): boolean
	local zone = DealershipService.GetGarageZone(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return zone ~= nil and root ~= nil and (root.Position - zone.Position).Magnitude <= Config.Garage.RequestRange
end

-- Garage-list columns for one car (DealershipService.ListInfo): listed state, can it be listed, the minimum price,
-- the lowest price that gives protection (nil: this car can't give it now), free spots.
local function listInfo(player: Player, uuid: string, record, stolen)
	local l = byCar(player, uuid)
	local showroomFree, marketFree, slots = freeCount(player)
	local canList, why = EconomyService.SellCheck(player, uuid, record, stolen, true)
	-- Phase 9: a shown car can only go up for sale on its own display; MaxListings counts the marketplace only.
	local data = DataService.GetData(player)
	local shown = data and DataService.ShownSlot(data, uuid)
	local marketCap = #mine(player, "Market") >= cfg.MaxListings
	if shown then
		showroomFree, marketFree = 1, 0
	elseif marketCap then
		marketFree = 0
	end
	if canList and showroomFree <= 0 and marketFree <= 0 then
		canList, why = false, if marketCap then ("%d at the Market (max), showroom full"):format(cfg.MaxListings)
			else "No free display spot"
	end
	local protectFrom = math.max(ListingService.MinPrice(record), math.ceil(record.BaseValue * econ.ProtectionMinPricePercent))
	local noProtect = ListingService.NoProtectionReason(record, protectFrom)
	return {
		protectedLeft = math.max(0, (record.ProtectedUntil or 0) - os.time()), noProtect = noProtect, value = record.BaseValue, listed = l ~= nil, where = l and l.where, listPrice = l and l.price,
		listPos = l and l.model:GetPivot().Position,
		canList = canList, listWhy = why, minPrice = ListingService.MinPrice(record),
		protectFrom = if noProtect then nil else protectFrom,
		showroomFree = showroomFree, showroomSlots = slots, marketFree = marketFree, marketSpots = marketSpots(),
		tax = econ.SalesTax, protectDays = econ.ProtectionDays }
end

-- After a list / unlist: SORA asked (fromPad), so refresh it; the garage terminal reopens the garage menu.
local function refreshMenus(player: Player, fromPad: unknown)
	if fromPad == true then
		PadService.SendGarage(player)
	elseif atGarage(player) then
		DealershipService.OpenGarage(player)
	end
end

local function onListCar(player: Player, uuid: unknown, where: unknown, price: unknown, fromPad: unknown)
	if not RateLimit.Allow(player, "ListCar", cfg.ListCooldown) then
		notify(player, "Wait a moment before listing another car.")
		return
	end
	local data = DataService.GetData(player)
	local record = data and typeof(uuid) == "string" and data.Cars[uuid]
	if not record or (where ~= "Market" and where ~= "Showroom") or typeof(price) ~= "number" then
		return
	end
	local id, place = uuid :: string, where :: string
	local amount = price :: number
	-- Phase 8: listing works from anywhere (SORA), but away from your garage only while SORA is allowed.
	if not atGarage(player) and not PadService.Allowed(player) then
		notify(player, "Can't list a car right now.")
		return
	end
	if amount ~= amount or math.floor(amount) ~= amount or amount < ListingService.MinPrice(record) or amount >= 1e9 then
		notify(player, ("Price must be a whole number from %s."):format(money(ListingService.MinPrice(record))))
		return
	end
	-- Same rules as instant sell (beginner, stolen, just-stolen hold, already listed, active car out or in use).
	local ok, why = EconomyService.SellCheck(player, id, record, DealershipService.StolenUuids(player), true)
	if not ok then
		notify(player, ("Can't list: %s."):format(why or "not now"))
		return
	end
	local shown = DataService.ShownSlot(data, id)
	if place == "Market" and shown then
		notify(player, "That car is on a display. Sell it there, or take it off first.")
		return
	end
	if place == "Market" and #mine(player, "Market") >= cfg.MaxListings then
		notify(player, ("You can list at most %d cars at the Car Market."):format(cfg.MaxListings))
		return
	end
	local spot, marker
	if place == "Showroom" then -- on its display (a stored car takes the first free one)
		local why
		spot, why = ShowroomService.PlaceForSale(player, id)
		marker = spot and ShowroomService.Marker(player, spot)
		if not spot then
			notify(player, why or "No free display.")
			return
		end
	else
		spot, marker = freeSpot()
	end
	if not spot or not marker then
		local showroomFree, marketFree, slots = freeCount(player)
		notify(player, if place == "Market" then ("Marketplace full (%d/%d)."):format(marketSpots() - marketFree, marketSpots())
			else ("Your showroom is full (%d/%d)."):format(slots - showroomFree, slots))
		return
	end
	local active = VehicleService.GetActiveCar(player)
	if active and active:GetAttribute("CarUuid") == id and not VehicleService.Despawn(active) then
		notify(player, "Can't list: not safe now.")
		return
	end
	local model = VehicleService.BuildDisplay(record.ModelId, marker.CFrame, record.Customization)
	if not model then
		return
	end
	if place == "Showroom" then
		ShowroomService.Hide(player, spot) -- the listing's model takes the display
	end
	local l: Listing = { id = HttpService:GenerateGUID(false), seller = player, uuid = id, where = place, spot = spot,
		price = amount, model = model, gui = nil :: any }
	model.Name = l.id
	model:SetAttribute("ListingId", l.id)
	model:SetAttribute("SellerUserId", player.UserId)
	model:SetAttribute("Price", amount)
	makeGui(l)
	refreshGui(l, record)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "BuyPrompt"
	prompt.ActionText = "Buy " .. money(amount) -- the seller's client shows "Unlist" (ListingController)
	prompt.ObjectText = carName(record)
	prompt.MaxActivationDistance = cfg.PromptRange
	prompt.RequiresLineOfSight = false
	prompt.Parent = model.PrimaryPart
	prompt.Triggered:Connect(function(who)
		ListingService.Offer(who, l.id)
	end)
	model.Parent = folder -- last, so clients get the model with its attributes, board and prompt at once
	listings[l.id] = l
	record.ForSale, record.SalePrice = true, amount
	task.delay(Config.Daily.ListMinTime, function() -- "sell or list": only a listing that stayed (no list/unlist farm)
		if listings[l.id] == l then
			ProgressService.Event(player, "list")
		end
	end)
	notify(player, ("Listed %s for %s %s."):format(carName(record), money(amount),
		if place == "Market" then ("at the Marketplace (spot %d)"):format(spot) else "in your showroom"))
	refreshMenus(player, fromPad)
end

local function onUnlistCar(player: Player, uuid: unknown, fromPad: unknown)
	if not RateLimit.Allow(player, "UnlistCar", cfg.UnlistCooldown) or typeof(uuid) ~= "string" then
		return
	end
	local l = byCar(player, uuid :: string)
	if not l then
		return
	end
	local data = DataService.GetData(player)
	local record = data and data.Cars[l.uuid]
	remove(l)
	if l.where == "Showroom" then
		ShowroomService.Render(player) -- back on show, not for sale (it stays on its display)
		notify(player, ("%s is on show again, not for sale."):format(record and carName(record) or "Your car"))
	else
		notify(player, ("%s is back in your garage."):format(record and carName(record) or "Your car"))
	end
	refreshMenus(player, fromPad)
end

-- SORA's Market app: every listing, for any player (buying stays in person: BuyListedCar checks BuyRange).
local function snapshot(player: Player)
	local rows = {}
	for _, l in listings do
		local data = DataService.GetData(l.seller)
		local record = data and data.Cars[l.uuid]
		if record and l.model.Parent then
			local protection, protected = protectionText(record, l.price)
			table.insert(rows, { id = l.id, carId = record.ModelId, name = carName(record), rarity = record.Rarity,
				price = l.price, seller = l.seller.DisplayName, protection = protection, protected = protected,
				where = if l.where == "Market" then ("Marketplace spot %d"):format(l.spot) else l.seller.DisplayName .. "'s showroom",
				pos = l.model:GetPivot().Position, storedCash = record.StoredCash or 0, yours = l.seller == player })
		end
	end
	return rows
end

-- The buy prompt (or the seller's own: unlist). Sends the details the confirm panel shows.
function ListingService.Offer(player: Player, id: string)
	local l = listings[id]
	if not l or not RateLimit.Allow(player, "ListingOffer", cfg.OfferCooldown) then
		return
	end
	local data = DataService.GetData(l.seller)
	local record = data and data.Cars[l.uuid]
	local buyer = DataService.GetData(player)
	if not record or not buyer then
		return
	end
	local yours = player == l.seller
	local warn = if yours then nil
		elseif not DealershipService.GarageHasRoom(player) then "Your garage is full."
		elseif buyer.Cash < l.price then "Not enough cash."
		else nil
	local protection, protected = protectionText(record, l.price)
	Remotes.ListingOffer:FireClient(player, { id = l.id, carId = record.ModelId, name = carName(record),
		rarity = record.Rarity, price = l.price, seller = l.seller.DisplayName, protected = protected, protection = protection,
		protectDays = econ.ProtectionDays, storedCash = record.StoredCash or 0, value = record.BaseValue, yours = yours,
		uuid = if yours then l.uuid else nil, warn = warn })
end

local function onBuyListedCar(player: Player, id: unknown, price: unknown)
	if not RateLimit.Allow(player, "BuyListedCar", cfg.BuyCooldown) then
		notify(player, "Wait a moment.")
		return
	end
	if typeof(id) ~= "string" or typeof(price) ~= "number" then
		return
	end
	local l = listings[id :: string]
	if not l then
		notify(player, "Already sold.")
		return
	end
	if l.price ~= price then
		notify(player, "The price changed. Look again.")
		return
	end
	if l.seller == player then
		notify(player, "That's your own car.")
		return
	end
	local sellerData = DataService.GetData(l.seller)
	local record = sellerData and sellerData.Cars[l.uuid]
	if not l.seller.Parent or not record or not record.ForSale or record.SalePrice ~= l.price then
		remove(l)
		notify(player, "That car isn't for sale any more.")
		return
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or not l.model.Parent or (root.Position - l.model:GetPivot().Position).Magnitude > cfg.BuyRange then
		notify(player, "Walk up to the car to buy it.")
		return
	end
	local buyerData = DataService.GetData(player)
	if not buyerData then
		return
	end
	if not DealershipService.GarageHasRoom(player) then
		notify(player, "Your garage is full.")
		return
	end
	if buyerData.Cash < l.price then
		notify(player, "Not enough cash.")
		return
	end

	-- No yield from here on: Luau runs one handler at a time, so the whole trade happens at once. Removing the listing
	-- first is the lock (a second buyer finds nothing); a failed step puts everything back.
	local cost, seller = l.price, l.seller
	local protect = ListingService.Protects(record, cost)
	listings[l.id] = nil
	if not DataService.AddCash(player, -cost) then
		listings[l.id] = l
		notify(player, "Purchase failed.")
		return
	end
	local newUuid = DataService.TransferRecord(player, record, protect)
	if not newUuid then
		DataService.AddCash(player, cost)
		listings[l.id] = l
		notify(player, "Purchase failed.")
		return
	end
	sellerData.Cars[l.uuid] = nil
	ShowroomService.Render(seller) -- its display empties (Derive drops the sold car)
	local tax = math.floor(cost * econ.SalesTax)
	DataService.AddCash(seller, cost - tax)
	local now = os.time()
	DataService.LogTrade(player, { t = now, car = record.ModelId, price = cost, other = seller.UserId, side = "buy" })
	DataService.LogTrade(seller, { t = now, car = record.ModelId, price = cost, other = player.UserId, side = "sell" })
	l.model:Destroy()
	local name = carName(record)
	notify(player, ("You bought %s for %s."):format(name, money(cost)), "sale")
	if protect then
		notify(player, ("Your %s is protected for %d days"):format(name, econ.ProtectionDays))
	end
	notify(seller, ("%s bought your %s: +%s (%s tax)."):format(player.DisplayName, name, money(cost - tax), money(tax)), "sale")
	ProgressService.Event(seller, "sell")
	ProgressService.Event(player, "buy")
	-- shortcut: two separate profile saves, so a server crash between them could lose or double one trade (the same
	-- window as stolen-car delivery); move trades to a MessagingService/DataStore transaction if that ever shows up.
	task.spawn(DataService.Save, player)
	task.spawn(DataService.Save, seller)
end

function ListingService.Init()
	folder = workspace:FindFirstChild("Listings") or Instance.new("Folder")
	folder.Name = "Listings"
	folder.Parent = workspace
	ShowroomService.IsListed = function(player: Player, slot: number): (string?, number?)
		for _, l in listings do
			if l.seller == player and l.where == "Showroom" and l.spot == slot then
				return l.uuid, l.price
			end
		end
		return nil, nil
	end
	if marketSpots() == 0 then
		warn("[ListingService] workspace.Marketplace missing: run tools/BuildMarketplace.luau in edit mode")
	end
	DealershipService.ListInfo = listInfo
	PadService.MarketRows = snapshot
	Remotes.ListCar.OnServerEvent:Connect(onListCar)
	Remotes.UnlistCar.OnServerEvent:Connect(onUnlistCar)
	Remotes.BuyListedCar.OnServerEvent:Connect(onBuyListedCar)
	Players.PlayerRemoving:Connect(function(player)
		for _, l in mine(player) do
			remove(l)
		end
	end)
end

-- 1 Hz: drop listings whose seller or car is gone (left, dev reset, record changed); refresh the boards.
function ListingService.Start()
	while true do
		task.wait(1)
		for _, l in listings do
			local data = l.seller.Parent and DataService.GetData(l.seller)
			local record = data and data.Cars[l.uuid]
			if not record or not record.ForSale or record.SalePrice ~= l.price or not l.model.Parent then
				remove(l)
			else
				refreshGui(l, record)
			end
		end
	end
end

return ListingService
