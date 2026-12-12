-- SORA step C (PHASE8_PLAN.md §8, §9, §11): Profile stats, daily challenges and the Car Collection, all on the server.
-- Other services call ProgressService.Event(player, name, info) at the real moment something happens:
--   steal {rarity, key = victim, value, carId}  deliver {escaped}  contract {hot}  contractWreck  collect {amount}
--   chaseJoin  chaseHit  topRammer  recover  chaseWon  chaseLost  sell  list  buy  income {amount}
-- and this service samples drive/drift itself (5 Hz, TrustedStep: a teleport or speed hack counts 0) and Car Market
-- visits (1 Hz). No client remote ever changes progress: GetProgress only reads.
-- Daily: Config.Daily.Count different challenges from shared/Challenges every Length s per player (counted from when
-- the set was given; offline time counts). Completing one pays its reward once, with a "Challenge complete!"
-- notification (Alerts kind "challenge"). Unfinished challenges vanish with the next set.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Challenges = require(ReplicatedStorage.Shared.Challenges)
local DriftLogic = require(ReplicatedStorage.Shared.DriftLogic)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local TrustedStep = require(ServerScriptService.Util.TrustedStep)
local DataService = require(script.Parent.DataService)

local cfg = Config.Daily
local ProgressService = {}

local dirty: { [Player]: boolean } = {}
local started: { [Player]: boolean } = {} -- session start handled (Session challenges reset)
local samples: { [Player]: { model: Model, pos: Vector3, t: number } } = {}
local rng = Random.new()

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

-- A new set when the old one is a day old (or forced by the Studio dev panel). Returns the daily table.
function ProgressService.EnsureSet(player: Player, force: boolean?)
	local data = DataService.GetData(player)
	if not data then
		return nil
	end
	local daily = data.Daily
	if force or os.time() >= daily.GivenAt + cfg.Length or #daily.Set == 0 then
		local pool = table.clone(Challenges.List)
		local set, seen = {}, {}
		for _ = 1, math.min(cfg.Count, #pool) do
			local def = table.remove(pool, rng:NextInteger(1, #pool))
			table.insert(set, { Id = def.Id, Progress = 0, Done = false })
			table.insert(seen, {})
		end
		daily.GivenAt, daily.Set, daily.Seen = os.time(), set, seen
		dirty[player] = true
	end
	return daily
end

local function complete(player: Player, def)
	local reward = cfg.Reward[def.Difficulty] or 0
	if reward > 0 and DataService.AddCash(player, reward) then
		Remotes.Notify:FireClient(player, ("Challenge complete! +%s (%s)"):format(money(reward), def.Text), "challenge")
	end
end

local function daily(player: Player, name: string, info: { [string]: any })
	local set = ProgressService.EnsureSet(player)
	if not set then
		return
	end
	for slot, entry in set.Set do
		local def = Challenges.ById[entry.Id]
		if not def or entry.Done or not def.Events[name] or (def.Filter and not def.Filter(info)) then
			continue
		end
		if def.Unique then
			local seen = set.Seen[slot]
			if typeof(info.key) ~= "string" or not seen or seen[info.key] then
				continue -- the same victim counts once per challenge
			end
			seen[info.key] = true
		end
		entry.Progress = math.min(def.Goal, entry.Progress + (if def.Amount then tonumber(info.amount) or 0 else 1))
		dirty[player] = true
		if entry.Progress >= def.Goal then
			entry.Done = true -- before paying: a challenge pays exactly once
			complete(player, def)
		end
	end
end

local STAT = { steal = "Stolen", chaseHit = "ChaseHits", contract = "Contracts", sell = "Sold", buy = "Bought",
	chaseWon = "ChasesWon", chaseLost = "ChasesLost" }

function ProgressService.Event(player: Player?, name: string, info: { [string]: any }?)
	local data = player and player.Parent == Players and DataService.GetData(player)
	if not data then
		return
	end
	local i = info or {}
	local stat = STAT[name]
	if stat then
		data.Stats[stat] += 1
		dirty[player :: Player] = true
	end
	if name == "steal" and (i.value or 0) > data.Stats.BiggestSteal then
		data.Stats.BiggestSteal, data.Stats.BiggestStealCar = i.value, i.carId or ""
	end
	daily(player :: Player, name, i)
end

-- Chase results (PHASE8_PLAN.md §11): every player who won or lost it.
function ProgressService.ChaseResult(won: { Player }, lost: { Player })
	for _, p in won do
		ProgressService.Event(p, "chaseWon")
	end
	for _, p in lost do
		ProgressService.Event(p, "chaseLost")
	end
end

function ProgressService.Send(player: Player)
	local data = DataService.GetData(player)
	local set = ProgressService.EnsureSet(player)
	if not data or not set then
		return
	end
	dirty[player] = nil
	local list = {}
	for _, e in set.Set do
		table.insert(list, { id = e.Id, progress = e.Progress, done = e.Done })
	end
	Remotes.Progress:FireClient(player, { stats = data.Stats, everOwned = data.EverOwned,
		daily = { endsAt = set.GivenAt + cfg.Length, set = list } })
end

-- Studio dev panel / tests: finish a slot through the normal path (pays once).
function ProgressService.CompleteSlot(player: Player, slot: number): boolean
	local set = ProgressService.EnsureSet(player)
	local entry = set and set.Set[slot]
	local def = entry and Challenges.ById[entry.Id]
	if not def or entry.Done then
		return false
	end
	entry.Progress, entry.Done = def.Goal, true
	dirty[player] = true
	complete(player, def)
	return true
end

-- Car Market visits: the character inside the Marketplace building's box.
local marketFrame: CFrame?, marketSize: Vector3?
local function inMarket(pos: Vector3): boolean
	if not marketFrame then
		local market = workspace:FindFirstChild("Marketplace")
		if not market or not market:IsA("Model") then
			return false
		end
		local cf, size = market:GetBoundingBox()
		marketFrame, marketSize = cf, size + Vector3.new(0, 20, 0)
	end
	local p = (marketFrame :: CFrame):PointToObjectSpace(pos)
	local half = (marketSize :: Vector3) / 2
	return math.abs(p.X) <= half.X and math.abs(p.Y) <= half.Y and math.abs(p.Z) <= half.Z
end

-- 5 Hz: distance and drift time of any car the player drives (own or Hot), from the server's view of the car.
local function sample()
	local params = TrustedStep.Params()
	local now = os.clock()
	local drift = Config.Drift
	for _, player in Players:GetPlayers() do
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		local seat = humanoid and humanoid.SeatPart
		local model = seat and seat:IsA("VehicleSeat") and seat:FindFirstAncestorWhichIsA("Model")
		while model and model.Parent ~= workspace:FindFirstChild("Cars") do
			model = model:FindFirstAncestorWhichIsA("Model")
		end
		local primary = model and model.PrimaryPart
		local last = samples[player]
		if not model or not primary then
			samples[player] = nil
			continue
		end
		samples[player] = { model = model, pos = primary.Position, t = now }
		if not last or last.model ~= model then
			continue
		end
		local dt = now - last.t
		local step = (primary.Position - last.pos) * Vector3.new(1, 0, 1)
		local moved = step.Magnitude
		if moved <= 0.05 or not TrustedStep.Counts(model:GetAttribute("CarId"), primary, moved, dt, params) then
			continue
		end
		ProgressService.Event(player, "drive", { amount = moved })
		local slip = DriftLogic.SlipAngle(primary.CFrame.LookVector, step / dt)
		if moved / dt >= drift.MinSpeed and slip >= drift.MinSlipAngle and slip <= drift.MaxSlipAngle then
			ProgressService.Event(player, "drift", { amount = dt })
		end
	end
end

-- 1 Hz: time played, Car Market visits, new sets, session start, and pushing changes to the apps.
local function tick()
	for _, player in Players:GetPlayers() do
		local data = DataService.GetData(player)
		if not data then
			continue
		end
		if not started[player] then
			started[player] = true
			local set = ProgressService.EnsureSet(player)
			for _, e in set.Set do
				local def = Challenges.ById[e.Id]
				if def and def.Session and not e.Done then
					e.Progress = 0 -- "in one session": a new session starts from 0
				end
			end
			dirty[player] = true
		end
		data.Stats.TimePlayed += 1
		ProgressService.EnsureSet(player)
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if root and inMarket(root.Position) then
			ProgressService.Event(player, "visitMarket")
		end
		if dirty[player] then
			ProgressService.Send(player)
		end
	end
end

function ProgressService.Init()
	Remotes.GetProgress.OnServerEvent:Connect(function(player)
		if RateLimit.Allow(player, "GetProgress", Config.Pad.RequestCooldown) then
			ProgressService.Send(player)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		dirty[player], started[player], samples[player] = nil, nil, nil
	end)
end

function ProgressService.Start()
	task.spawn(function()
		while true do
			task.wait(1)
			tick()
		end
	end)
	while true do
		task.wait(0.2)
		sample()
	end
end

-- Self-check of the pool against Config (runs once when the server starts).
for _, def in Challenges.List do
	assert(cfg.Reward[def.Difficulty], "no reward for " .. def.Id)
	assert(def.Goal > 0, "bad goal for " .. def.Id)
end

return ProgressService
