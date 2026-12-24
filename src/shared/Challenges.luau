-- The Daily Challenges pool (PHASE8_PLAN.md §8, the owner's 22: Easy 7, Medium 8, Hard 7). ProgressService counts
-- them on the server only, from real game events; rewards are Config.Daily.Reward[Difficulty].
--   Events: the ProgressService events that count. Goal: how much is needed.
--   Amount: add info.amount (studs, seconds, cash) instead of 1. Unit: how the app shows an amount.
--   Filter(info): the event must also pass this. Unique: each info.key counts once (a steal's victim).
--   Session: progress starts again every session ("in one session").
local CarValue = require(script.Parent.CarValue)

local function worth(least: number)
	return function(info): boolean
		return (info.value or 0) >= least
	end
end

local Challenges = {
	-- Easy
	{ Id = "Steal2", Difficulty = "Easy", Text = "Steal 2 cars", Events = { steal = true }, Goal = 2, Unique = true },
	{ Id = "Contract1", Difficulty = "Easy", Text = "Complete a contract", Events = { contract = true }, Goal = 1 },
	{ Id = "CollectOnce", Difficulty = "Easy", Text = "Collect car earnings once", Events = { collect = true }, Goal = 1 },
	{ Id = "Drive10k", Difficulty = "Easy", Text = "Drive 10,000 studs", Events = { drive = true }, Goal = 10000,
		Amount = true, Unit = "studs" },
	{ Id = "Drift30", Difficulty = "Easy", Text = "Drift for 30 seconds in total", Events = { drift = true }, Goal = 30,
		Amount = true, Unit = "s" },
	{ Id = "JoinChase", Difficulty = "Easy", Text = "Join a chase", Events = { chaseJoin = true }, Goal = 1 },
	{ Id = "VisitMarket", Difficulty = "Easy", Text = "Visit the Car Market", Events = { visitMarket = true }, Goal = 1 },
	-- Medium
	{ Id = "StealSport", Difficulty = "Medium", Text = "Steal a car worth " .. CarValue.Money(CarValue.Good) .. "+", Events = { steal = true }, Goal = 1,
		Filter = worth(CarValue.Good), Unique = true },
	{ Id = "Hits5", Difficulty = "Medium", Text = "Land 5 chase hits", Events = { chaseHit = true }, Goal = 5 },
	{ Id = "Deliver3", Difficulty = "Medium", Text = "Deliver 3 stolen cars", Events = { deliver = true }, Goal = 3 },
	{ Id = "Contract3", Difficulty = "Medium", Text = "Complete 3 contracts", Events = { contract = true }, Goal = 3 },
	{ Id = "Collect2000", Difficulty = "Medium", Text = "Collect $2,000 in car earnings", Events = { collect = true },
		Goal = 2000, Amount = true, Unit = "$" },
	{ Id = "SellOrList", Difficulty = "Medium", Text = "Sell or list a car (listed 5 min or sold)",
		Events = { sell = true, list = true }, Goal = 1 },
	{ Id = "WinBack", Difficulty = "Medium", Text = "Win back your stolen car", Events = { recover = true }, Goal = 1 },
	{ Id = "BuyMarket", Difficulty = "Medium", Text = "Buy a car at the Car Market or a showroom", Events = { buy = true },
		Goal = 1 },
	-- Hard
	{ Id = "StealSuper", Difficulty = "Hard", Text = "Steal a car worth " .. CarValue.Money(CarValue.Expensive) .. "+", Events = { steal = true }, Goal = 1,
		Filter = worth(CarValue.Expensive), Unique = true },
	{ Id = "HotClean", Difficulty = "Hard", Text = "Finish a Hot contract without being wrecked",
		Events = { contract = true }, Goal = 1, Filter = function(info): boolean
			return info.hot == true
		end },
	{ Id = "EscapeDeliver", Difficulty = "Hard", Text = "Escape a chase and deliver the car", Events = { deliver = true },
		Goal = 1, Filter = function(info): boolean
			return info.escaped == true
		end },
	{ Id = "TopRammer", Difficulty = "Hard", Text = "Be the top rammer when a chased car hits HP 0",
		Events = { topRammer = true }, Goal = 1 },
	{ Id = "WreckHot", Difficulty = "Hard", Text = "Wreck someone's Hot contract car", Events = { contractWreck = true },
		Goal = 1 },
	{ Id = "Earn10k", Difficulty = "Hard", Text = "Earn $10,000 in one session (earnings, contracts, chases)",
		Events = { income = true }, Goal = 10000, Amount = true, Unit = "$", Session = true },
	{ Id = "Steal5", Difficulty = "Hard", Text = "Steal 5 cars in one day", Events = { steal = true }, Goal = 5,
		Unique = true },
}

local byId = {}
for _, c in Challenges do
	assert(not byId[c.Id], "duplicate challenge " .. c.Id)
	byId[c.Id] = c
end
assert(#Challenges == 22, "the owner's pool has 22 challenges")

return { List = Challenges, ById = byId }
