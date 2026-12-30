-- SORA Leaderboard app (PHASE8_PLAN.md §4): this server's net worth ranking, and the all-servers top 10 from an
-- OrderedDataStore (Studio uses its own store). Writes: a player's value at most every Leaderboard.WriteEvery s, only
-- if it changed, plus on leave. Reads: one GetSortedAsync per Leaderboard.ReadEvery s per server, cached. Every
-- DataStore call is pcall-ed; on failure the last list stays (with its time), or the app says it's unavailable.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local UserService = game:GetService("UserService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local EconomyService = require(script.Parent.EconomyService)
local PadService = require(script.Parent.PadService)

local cfg = Config.Leaderboard
local STUDIO = RunService:IsStudio()
local LeaderboardService = {}

-- The store (a field so a Studio test can swap in a failing one).
-- pcall: an unpublished place file throws here, which stopped every service; a nil Store fails inside the pcalls below.
local storeOk, store = pcall(DataStoreService.GetOrderedDataStore, DataStoreService, if STUDIO or DataService.TestSave then "NetWorth_Studio" else "NetWorth_v1")
LeaderboardService.Store = if storeOk then store else nil

local written: { [Player]: { value: number, at: number } } = {}
local top: { { userId: number, worth: number } }? = nil -- last good read
local topAt: number? = nil -- os.time() of that read
local names: { [number]: string } = {}

local function budget(what: string)
	if STUDIO then
		print(("[Leaderboard] %s · budget: sorted writes %d, sorted reads %d"):format(what,
			DataStoreService:GetRequestBudgetForRequestType(Enum.DataStoreRequestType.SetIncrementSortedAsync),
			DataStoreService:GetRequestBudgetForRequestType(Enum.DataStoreRequestType.GetSortedAsync)))
	end
end

local function write(player: Player, force: boolean?)
	-- leaderstats (EconomyService keeps it current) outlives the profile when the player leaves.
	local stats = player:FindFirstChild("leaderstats")
	local value_ = stats and stats:FindFirstChild("NetWorth") :: IntValue?
	local worth = value_ and value_.Value
	local last = written[player]
	if not worth or (last and last.value == worth) or (not force and last and os.clock() - last.at < cfg.WriteEvery) then
		return
	end
	local value = math.max(0, math.floor(worth))
	local ok, err = pcall(function()
		LeaderboardService.Store:SetAsync(tostring(player.UserId), value)
	end)
	if ok then
		written[player] = { value = worth, at = os.clock() }
	else
		warn("[Leaderboard] write failed:", err)
	end
	budget(("write %s = %d (%s)"):format(player.Name, value, if ok then "ok" else "failed"))
end

local function nameOf(userId: number): string
	local p = Players:GetPlayerByUserId(userId)
	return if p then p.DisplayName else names[userId] or ("Player " .. userId)
end

local function read()
	local ok, result = pcall(function()
		return LeaderboardService.Store:GetSortedAsync(false, cfg.Top):GetCurrentPage()
	end)
	budget("read top " .. cfg.Top .. if ok then " (ok)" else " (failed)")
	if not ok then
		warn("[Leaderboard] read failed:", result)
		return
	end
	local list, unknown = {}, {}
	for _, entry in result do
		local id = tonumber(entry.key)
		if id then
			table.insert(list, { userId = id, worth = entry.value })
			if not names[id] and id > 0 then
				table.insert(unknown, id)
			end
		end
	end
	if #unknown > 0 then
		local got, infos = pcall(UserService.GetUserInfosByUserIdsAsync, UserService, unknown)
		for _, info in if got then infos else {} do
			names[info.Id] = info.DisplayName
		end
	end
	top, topAt = list, os.time()
end

-- Studio tests: read again now (the 5-minute cache would hide a change).
LeaderboardService.ReadNow = read

local function send(player: Player)
	local server = {}
	for _, p in Players:GetPlayers() do
		local worth = EconomyService.GetNetWorth(p)
		if worth then
			table.insert(server, { name = p.DisplayName, worth = worth, you = p == player })
		end
	end
	table.sort(server, function(a, b)
		return a.worth > b.worth
	end)
	local global = nil
	if top then
		global = {}
		for i, e in top do
			global[i] = { rank = i, name = nameOf(e.userId), worth = e.worth, you = e.userId == player.UserId }
		end
	end
	Remotes.Leaderboard:FireClient(player, { server = server, global = global, updatedAt = topAt, now = os.time() })
end

function LeaderboardService.Init()
	Remotes.GetLeaderboard.OnServerEvent:Connect(function(player)
		if RateLimit.Allow(player, "GetLeaderboard", cfg.Cooldown) and PadService.Allowed(player) then
			send(player)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		write(player, true)
		written[player] = nil
	end)
end

function LeaderboardService.Start()
	task.spawn(function()
		while true do
			read()
			task.wait(cfg.ReadEvery)
		end
	end)
	while true do
		task.wait(30)
		for _, p in Players:GetPlayers() do
			task.spawn(write, p)
		end
	end
end

return LeaderboardService
