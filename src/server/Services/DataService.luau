-- Loads/saves player data with ProfileStore (session-locked, so data can't duplicate across servers).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileStore = require(ServerScriptService.Packages.ProfileStore)
local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local HttpService = game:GetService("HttpService")

-- Design doc section 16 schema
local TEMPLATE = {
	Cash = Config.StartingCash,
	Cars = {}, -- [carUuid] = { ModelId, Rarity, BaseValue, IsBeginner, Customization, Tuning, LockedUntil, ProtectedUntil, AcquiredAt, ForSale, SalePrice }
	Dealership = { Level = 1, DisplaySlots = 2, GarageSize = 5, Upgrades = {} },
	Freeze = { ExpiresAt = 0, LastUsed = 0 },
	RaceStats = { DailyPrizeEarned = 0, LastReset = 0, Wins = 0 },
	HasPickedBeginner = false,
}

-- Studio playtests use their own store so tests never touch live player data.
local STORE_NAME = if RunService:IsStudio() then "PlayerData_Studio" else "PlayerData_v1"
local store = ProfileStore.New(STORE_NAME, TEMPLATE)
local profiles: { [Player]: any } = {}

local DataService = {}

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
	local car = CarCatalog[carId]
	if not data or not car then
		return nil
	end
	local uuid = HttpService:GenerateGUID(false)
	data.Cars[uuid] = {
		ModelId = carId, Rarity = car.Rarity, BaseValue = car.BaseValue, IsBeginner = isBeginner == true,
		Customization = {}, Tuning = {}, LockedUntil = 0, ProtectedUntil = 0, AcquiredAt = os.time(),
		ForSale = false, SalePrice = 0,
	}
	return uuid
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
