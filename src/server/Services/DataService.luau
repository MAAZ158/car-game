-- Loads/saves player data with ProfileStore (session-locked, so data can't duplicate across servers).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileStore = require(ServerScriptService.Packages.ProfileStore)
local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarLook = require(ReplicatedStorage.Shared.CarLook)
local HttpService = game:GetService("HttpService")

-- Design doc section 16 schema
local TEMPLATE = {
	Cash = Config.StartingCash,
	-- StoredCash?: car earnings not yet collected (EarningsService); it goes with the car when it's stolen.
	-- ForSale / SalePrice: listed right now (Phase 7); cleared on every load, since listings only live while you're online.
	-- LastProtectedAt?: last purchase protection; it travels with the car, so a car gets it at most once per cooldown.
	Cars = {}, -- [carUuid] = { ModelId, Rarity, BaseValue, IsBeginner, Customization, Tuning, LockedUntil, ProtectedUntil, AcquiredAt, ForSale, SalePrice, StolenDeliveredAt?, StoredCash?, LastProtectedAt? }
	-- GarageSize / DisplaySlots are worked out from Upgrades on every load and purchase (DataService.Derive).
	-- Showroom: [tostring(display)] = car uuid on show (a shown car is locked: no spawn, sale or contract).
	Dealership = { Level = 1, DisplaySlots = 2, GarageSize = 5,
		Upgrades = { Garage = 0, Displays = Config.Upgrades.StartDisplays, Floors = 1, Staff = false, Shop = false },
		Showroom = {} },
	Freeze = { ExpiresAt = 0, LastUsed = 0 },
	RaceStats = { DailyPrizeEarned = 0, LastReset = 0, Wins = 0 },
	HasPickedBeginner = false,
	ContractLog = {}, -- { { t = os.time(), a = amount paid, h = hot } } within Contracts.CapWindow (hourly caps)
	LastContractRoute = "", -- destination key of the last contract taken (the next one must differ)
	TradeLog = {}, -- { { t, car, price, other = UserId, side = "buy" | "sell" } }, the last Market.TradeLogSize sales
	Settings = {}, -- SORA settings (keys of Config.Settings; PadService clamps them, missing keys use the defaults)
	LastSeenUpdate = 0, -- newest PatchNotes id the player has opened (SORA Updates "New" badge)
	GuideSeen = {}, -- [Guides topic id] = version last opened (SORA Guide "New" pills)
	GuideHint = false, -- the one-time "New here? Open SORA → Guide" hint was shown
	-- SORA step C (ProgressService): Profile stats, the daily challenge set, and every car model ever owned.
	Stats = { Stolen = 0, ChasesWon = 0, ChasesLost = 0, ChaseHits = 0, Contracts = 0, Sold = 0, Bought = 0,
		BiggestSteal = 0, BiggestStealCar = "", TimePlayed = 0 },
	Daily = { GivenAt = 0, Set = {}, Seen = {} }, -- Set = { { Id, Progress, Done } }; Seen[slot][key] = true (dedupe)
	EverOwned = {}, -- [ModelId] = os.time() first owned (Car Collection)
	-- Car colours bought (ShopService), per category: [tostring(palette index)] = true (string keys: a DataStore
	-- can't save an array with holes). A car's look is its record's Customization = { [category] = index }.
	Colours = { Paint = {}, Rims = {}, Underglow = {}, Headlight = {} },
}

-- Studio playtests use their own store so tests never touch live player data.
local STORE_NAME = if RunService:IsStudio() then "PlayerData_Studio" else "PlayerData_v1"
local store = ProfileStore.New(STORE_NAME, TEMPLATE)
local TEST_SAVE = Config.Dealership.TestSave and game.PlaceId == 101347881120570 -- CarGame_MapV2
if TEST_SAVE then
	store = store.Mock -- in memory only
end
local profiles: { [Player]: any } = {}

local DataService = { TestSave = TEST_SAVE }

-- Cars taken out of the game -> the car that replaced them (owner: 2026-12-14 and 2026-12-26).
local RETIRED = { BoltMini = "KazeRS", PacerHatch = "Shinobi", RookWagon = "Kuro", VantaCoupe = "KuroRyu",
	KestrelGT = "Raikou", NyxSpectre = "Kitsune", AurexZenith = "Shiden" }

-- Rewrites retired car ids in a profile: car records (uuid, look, value fields and history kept), Collection,
-- Profile stats and the trade log. Idempotent (safe on every load). Returns how many car records changed.
function DataService.RemapRetired(data): number
	local n = 0
	for _, record in data.Cars do
		local new = RETIRED[record.ModelId]
		if new then
			record.ModelId = new
			n += 1
		end
	end
	for old, new in RETIRED do
		local t = data.EverOwned[old]
		if t then
			data.EverOwned[new] = math.min(data.EverOwned[new] or t, t)
			data.EverOwned[old] = nil
		end
		if data.Stats.BiggestStealCar == old then
			data.Stats.BiggestStealCar = new
		end
		for _, entry in data.TradeLog do
			if entry.car == old then
				entry.car = new
			end
		end
	end
	return n
end

-- Car Collection: the first time this player owns a model.
local function markOwned(data, carId: string)
	data.EverOwned[carId] = data.EverOwned[carId] or os.time()
end

-- A new car's record (design doc section 16).
local function carRecord(carId: string, isBeginner: boolean): { [string]: any }
	local car = CarCatalog[carId]
	return {
		ModelId = carId, Rarity = car.Rarity, BaseValue = car.BaseValue, IsBeginner = isBeginner == true,
		Customization = {}, Tuning = {}, LockedUntil = 0, ProtectedUntil = 0, AcquiredAt = os.time(),
		ForSale = false, SalePrice = 0,
	}
end

-- Config.Dealership.TestSave: every upgrade and a car on every display.
local function fillTestSave(data)
	local u, ids = Config.Upgrades, {}
	for id in CarCatalog do
		table.insert(ids, id)
	end
	table.sort(ids)
	data.Cash, data.HasPickedBeginner = 10_000_000, true
	data.Dealership.Upgrades = { Garage = #u.Garage.Sizes - 1, Floors = u.MaxFloors, Displays = u.MaxFloors * u.DisplaysPerFloor, Staff = true }
	local displays = u.MaxFloors * u.DisplaysPerFloor
	for i = 1, math.max(displays, #ids) do -- more cars than displays: the rest is in the garage
		local uuid = HttpService:GenerateGUID(false)
		data.Cars[uuid] = carRecord(ids[(i - 1) % #ids + 1], false)
		data.Cars[uuid].Customization = { Paint = i % 8 + 1, Rims = (i + 2) % 8 + 1 }
		if i <= displays then
			data.Dealership.Showroom[tostring(i)] = uuid
		end
	end
end

local function onPlayerAdded(player: Player)
	local profile = store:StartSessionAsync(tostring(player.UserId), {
		Cancel = function()
			return player.Parent ~= Players
		end,
	})
	if not profile then
		player:Kick("Could not load your data. Please rejoin.")
		return
	end

	profile:AddUserId(player.UserId)
	profile:Reconcile()
	if TEST_SAVE and next(profile.Data.Cars) == nil then
		fillTestSave(profile.Data)
	end
	local remapped = DataService.RemapRetired(profile.Data)
	if remapped > 0 then
		print(("[DataService] %d retired car(s) remapped for %d"):format(remapped, player.UserId))
	end
	DataService.Derive(profile.Data)
	for _, category in CarLook.Categories do
		local owned = profile.Data.Colours[category]
		for key in owned do
			if not CarLook.Valid(category, tonumber(key)) then
				owned[key] = nil
			end
		end
	end
	for _, record in profile.Data.Cars do -- a listing never outlives the session (a crash could have saved one)
		record.ForSale, record.SalePrice = false, 0
		local look = if type(record.Customization) == "table" then record.Customization else {}
		for category, index in look do -- colours outside the palette are dropped
			if not CarLook.Valid(category, index) then
				look[category] = nil
			end
		end
		record.Customization = look
		profile.Data.EverOwned[record.ModelId] = profile.Data.EverOwned[record.ModelId] or os.time() -- back-fill
	end
	-- Cars delivered by a thief while this player was away (or playing in another server). The handler runs right
	-- here for messages already waiting (before the profile is usable, so the car can't be spawned), and again
	-- whenever a new message arrives during the session.
	profile:MessageHandler(function(message, processed)
		if type(message) == "table" and message.Type == "CarStolen" and type(message.CarUuid) == "string" then
			message.CarId = RETIRED[message.CarId] or message.CarId -- sent before a car was retired
			profile.Data.Cars[message.CarUuid] = nil
			if DataService.OnCarTaken then
				task.spawn(DataService.OnCarTaken, player, message)
			end
		end
		processed()
	end)
	profile.OnSessionEnd:Connect(function()
		profiles[player] = nil
		player:Kick("Your data was loaded on another server. Please rejoin.")
	end)

	if player.Parent ~= Players then
		profile:EndSession() -- left while loading
		return
	end
	profiles[player] = profile

	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"
	-- First stat = the player list's sort column. EconomyService keeps it up to date.
	local netWorth = Instance.new("IntValue")
	netWorth.Name = "NetWorth"
	netWorth.Parent = leaderstats
	local cash = Instance.new("IntValue")
	cash.Name = "Cash"
	cash.Value = profile.Data.Cash
	cash.Parent = leaderstats
	leaderstats.Parent = player
	player:SetAttribute("HasPickedBeginner", profile.Data.HasPickedBeginner) -- client shows the beginner pick when false
end

local function onPlayerRemoving(player: Player)
	local profile = profiles[player]
	if profile then
		profile:EndSession()
	end
end

-- Clamps the dealership upgrades and works out GarageSize / DisplaySlots from them; drops showroom entries for cars
-- no longer owned (and displays not bought). Run on load and after every purchase.
function DataService.Derive(data)
	local u, up = Config.Upgrades, data.Dealership.Upgrades
	up.Garage = math.clamp(math.floor(tonumber(up.Garage) or 0), 0, #u.Garage.Sizes - 1)
	up.Floors = math.clamp(math.floor(tonumber(up.Floors) or 1), 1, u.MaxFloors)
	up.Displays = math.clamp(math.floor(tonumber(up.Displays) or u.StartDisplays), u.StartDisplays, up.Floors * u.DisplaysPerFloor)
	up.Staff = up.Staff == true
	data.Dealership.GarageSize = u.Garage.Sizes[up.Garage + 1]
	data.Dealership.DisplaySlots = up.Displays
	local seen = {}
	for key, uuid in data.Dealership.Showroom do
		local slot = tonumber(key)
		if not slot or slot < 1 or slot > up.Displays or not data.Cars[uuid] or seen[uuid] then
			data.Dealership.Showroom[key] = nil
		else
			seen[uuid] = true
		end
	end
end

-- The display a car is on (Phase 9 showroom), or nil.
function DataService.ShownSlot(data, uuid: string): number?
	for key, shown in data.Dealership.Showroom do
		if shown == uuid then
			return tonumber(key)
		end
	end
	return nil
end

-- Returns the live data table, or nil if the profile isn't loaded.
function DataService.GetData(player: Player)
	local profile = profiles[player]
	return profile and profile.Data
end

-- ALL cash changes must go through AddCash (never write data.Cash directly) so leaderstats stays in sync.
-- Adds (or with a negative amount, removes) cash. Returns false if not loaded or it would go below 0.
function DataService.AddCash(player: Player, amount: number): boolean
	local data = DataService.GetData(player)
	if not data or amount ~= amount or math.floor(amount) ~= amount then
		return false
	end
	local newCash = data.Cash + amount
	if newCash < 0 then
		return false
	end
	data.Cash = newCash
	local stats = player:FindFirstChild("leaderstats")
	if stats then
		stats.Cash.Value = newCash
	end
	return true
end

-- Adds a CarCatalog car to the player's Cars (design doc section 16 record). Returns its new uuid, or nil.
-- isBeginner: true only for the first-join pick (beginner cars can never be stolen); a Stock car won or stolen
-- from a world spawn is a normal car even if its model is also offered as a beginner pick.
function DataService.AddCar(player: Player, carId: string, isBeginner: boolean): string?
	local data = DataService.GetData(player)
	if not data or not CarCatalog[carId] then
		return nil
	end
	local uuid = HttpService:GenerateGUID(false)
	data.Cars[uuid] = carRecord(carId, isBeginner)
	markOwned(data, carId)
	return uuid
end

-- Set by StealService: called after a CarStolen message removed a car from this player's data.
DataService.OnCarTaken = nil :: ((player: Player, message: { [string]: any }) -> ())?

-- Gives the player a copy of another player's car record (a delivered stolen car) under a new uuid. Value and tuning
-- are kept; the look goes back to default (owner, answer 4: colours stay with the player who bought them); sale, lock
-- and protection state are reset. Returns the new uuid, or nil.
function DataService.AddRecord(player: Player, record: { [string]: any }): string?
	local data = DataService.GetData(player)
	if not data or not CarCatalog[record.ModelId] then
		return nil
	end
	local copy = table.clone(record)
	copy.Customization = {}
	copy.Tuning = table.clone(record.Tuning or {})
	copy.IsBeginner, copy.ForSale, copy.SalePrice = false, false, 0
	copy.LockedUntil, copy.ProtectedUntil, copy.AcquiredAt = 0, 0, os.time()
	copy.StolenDeliveredAt = os.time() -- only stolen cars arrive this way; starts Economy.StolenSellHold
	local uuid = HttpService:GenerateGUID(false)
	data.Cars[uuid] = copy
	markOwned(data, copy.ModelId)
	return uuid
end

-- Gives the player a sold car (Phase 7 showroom trade) under a new uuid: value, tuning, stored cash and LastProtectedAt
-- go with it; the look goes back to default (answer 4); no stolen sell hold. protect: purchase protection for
-- Economy.ProtectionDays.
function DataService.TransferRecord(player: Player, record: { [string]: any }, protect: boolean): string?
	local data = DataService.GetData(player)
	if not data or not CarCatalog[record.ModelId] then
		return nil
	end
	local now = os.time()
	local copy = table.clone(record)
	copy.Customization = {}
	copy.Tuning = table.clone(record.Tuning or {})
	copy.IsBeginner, copy.ForSale, copy.SalePrice, copy.LockedUntil = false, false, 0, 0
	copy.AcquiredAt, copy.StolenDeliveredAt = now, nil
	copy.ProtectedUntil = if protect then now + Config.Economy.ProtectionDays * 86400 else 0
	if protect then
		copy.LastProtectedAt = now
	end
	local uuid = HttpService:GenerateGUID(false)
	data.Cars[uuid] = copy
	markOwned(data, copy.ModelId)
	return uuid
end

-- Adds one line to the player's TradeLog (newest last, Market.TradeLogSize kept).
function DataService.LogTrade(player: Player, entry: { [string]: any })
	local data = DataService.GetData(player)
	if data then
		table.insert(data.TradeLog, entry)
		while #data.TradeLog > Config.Market.TradeLogSize do
			table.remove(data.TradeLog, 1)
		end
	end
end

-- Saves the profile now (after a trade, so both sides reach the DataStore close together).
function DataService.Save(player: Player)
	local profile = profiles[player]
	if profile and profile:IsActive() then
		pcall(profile.Save, profile)
	end
end

-- Marks a car as just stolen (a delivered world spawn): it can't be sold until Economy.StolenSellHold has passed.
function DataService.MarkStolen(player: Player, uuid: string)
	local data = DataService.GetData(player)
	local record = data and data.Cars[uuid]
	if record then
		record.StolenDeliveredAt = os.time()
	end
end

-- Removes a car from a player who isn't in this server: queued in their save (ProfileStore message), applied the
-- next time their profile loads, or right away by the server they're playing on. Yields (DataStore). Returns success.
function DataService.SendCarStolen(userId: number, carUuid: string, carId: string, thiefName: string): boolean
	local ok, sent = pcall(store.MessageAsync, store, tostring(userId),
		{ Type = "CarStolen", CarUuid = carUuid, CarId = carId, ThiefName = thiefName })
	if not ok then
		warn("[DataService] CarStolen message failed:", sent)
	end
	return ok and sent == true
end

-- Wipes the player's saved data back to a fresh player (TEMPLATE). Only the Studio dev panel calls this.
function DataService.ResetData(player: Player): boolean
	local profile = profiles[player]
	if not profile then
		return false
	end
	table.clear(profile.Data)
	profile:Reconcile() -- refills every key from TEMPLATE (tables deep-copied)
	local stats = player:FindFirstChild("leaderstats")
	if stats then
		stats.Cash.Value = profile.Data.Cash
	end
	player:SetAttribute("HasPickedBeginner", false)
	return true
end

function DataService.Init()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

return DataService
