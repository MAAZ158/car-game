-- SORA Guide app content (PHASE9_PLAN.md §1): one topic per page, very simple English for every age.
-- Numbers are never typed into the text: {Path:format} tokens are filled from Config (or {Cars.Id.Field} from
-- CarCatalog, or {Value.Name} from CarValue) when a page opens, so retuning Config updates the guides. Formats: money, time (seconds -> "2 minutes"),
-- clock (seconds -> "2:00"), hours, days, pct (0.025 -> "2.5%"), x (5 -> "5x"), n (1,234); none = as is.
-- Bump a topic's Version when its text changes: players see "New" on it until they open it again.
-- Diagram: drawn by the client (Pad/Guide.luau). Soon: a teaser line; the page shows "Coming soon".
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarValue = require(ReplicatedStorage.Shared.CarValue)

local NEW = Config.Dealership.New
local Guides = {}

Guides.Tabs = {
	{ Id = "Start", Name = "Start", Icon = "⭐" },
	{ Id = "Cars", Name = "Cars", Icon = "🚗" },
	{ Id = "Chases", Name = "Chases", Icon = "🚨" },
	{ Id = "Money", Name = "Money", Icon = "💰" },
	{ Id = "Dealership", Name = "Dealer", Icon = "🏢" },
	{ Id = "Soon", Name = "Soon", Icon = "🔜" },
}

export type Topic = { Id: string, Version: number, Tab: string, Icon: string, Title: string, Color: Color3?,
	Steps: { string }?, Diagram: string?, Soon: string? }

local CYAN, PINK, GREEN, GOLD, PURPLE, RED =
	Color3.fromRGB(0, 200, 255), Color3.fromRGB(255, 80, 200), Color3.fromRGB(120, 255, 120),
	Color3.fromRGB(255, 190, 40), Color3.fromRGB(200, 120, 255), Color3.fromRGB(255, 80, 90)

Guides.Topics = {
	-- ⭐ Start
	{ Id = "Controls", Version = 1, Tab = "Start", Icon = "🎮", Title = "Controls", Color = CYAN, Diagram = "keys", Steps = {
		"Drive with W and S. Steer with A and D.",
		"Hold Shift to drift. Drift for {Drift.MinDriftTime:time} to get a speed boost!",
		"Car upside down? Press R to flip it back.",
		"Press {Pad.Key} for SORA, {Map.BigMapKey} for the big map, and G at your garage for contracts.",
		"On a phone or tablet, use the buttons on the screen.",
	} },
	{ Id = "Sora", Version = 1, Tab = "Start", Icon = "📱", Title = "SORA apps", Color = CYAN, Steps = {
		"Press {Pad.Key} or tap the 📱 SORA button to open SORA.",
		"Tap an app to open it. Tap ‹ Back to go home.",
		"Market shows cars for sale. Garage shows your cars. My Dealership sells cars from anywhere.",
		"A red number or \"New\" means something is waiting for you.",
		"SORA closes during a chase or a Hot contract.",
	} },
	{ Id = "Daily", Version = 1, Tab = "Start", Icon = "✅", Title = "Daily challenges", Color = GREEN, Diagram = "daily", Steps = {
		"Every day you get {Daily.Count:n} challenges.",
		"Open SORA → Daily Challenges to see them.",
		"Finish one and you get paid right away.",
		"New challenges come {Daily.Length:time} after you got the last ones.",
	} },
	{ Id = "Collection", Version = 2, Tab = "Start", Icon = "🏆", Title = "Car Collection", Color = GOLD, Diagram = "values", Steps = {
		"Every car you have ever owned goes into your collection.",
		"Cars you haven't owned yet are a dark shape with ???.",
		"Win a bid, steal, buy or wreck a Hot car to get new ones.",
		"Expensive cars are harder to find. Can you collect them all?",
	} },

	-- 🚗 Cars
	{ Id = "Spawns", Version = 1, Tab = "Cars", Icon = "📍", Title = "Spawned cars & bidding", Color = CYAN, Diagram = "chances", Steps = {
		"Sometimes a car appears in the city. You get an alert and a circle on the map.",
		"Go into the circle and find the car.",
		"The first player there starts a {Spawn.Countdown:time} countdown.",
		"Bid with your cash. Each new bid must be at least {Spawn.MinBidStep:money} more.",
		"The top bid wins and only the winner pays. Or... steal it!",
	} },
	{ Id = "Stealing", Version = 2, Tab = "Cars", Icon = "🔓", Title = "Stealing", Color = PINK, Diagram = "unlock", Steps = {
		"Walk up to a car and press F to steal it.",
		"A bar appears. Press when the marker is in the green zone. You need {Steal.UnlockHitsNeeded:n} hits in {Steal.MaxUnlockPresses:n} tries.",
		"Expensive cars have a smaller green zone. The most expensive ones are really hard!",
		"Someone driving? Stay close on foot. When they go slow for {Steal.JackHoldTime:time}, you can break in.",
		"Missed? Wait {Steal.RetryCooldown:time} to try that car again.",
	} },
	{ Id = "Stolen", Version = 1, Tab = "Cars", Icon = "🚨", Title = "Your car being stolen", Color = RED, Steps = {
		"If someone breaks into your car, an alarm rings and you see who it is.",
		"Drive away fast to stop them!",
		"If they get it, a chase starts. Ram them to win it back.",
		"Find your stolen car standing still? Press Take back to get it at once.",
		"If the thief doesn't deliver it in time, it comes back to your garage.",
	} },
	{ Id = "Delivering", Version = 2, Tab = "Cars", Icon = "🏁", Title = "Delivering", Color = GREEN, Steps = {
		"A stolen car is Hot. Everyone can see it on the map.",
		"Drive it into your own garage to keep it.",
		"Your garage takes it only {Steal.DealershipLockTime:time} after you stole it.",
		"A player's car must arrive within {Steal.DeliverTime:time} ({Steal.DeliverTimeRare:time} if it's worth {Value.Expensive:money}+), or it goes home.",
		"You can't sell a stolen car for {Economy.StolenSellHold:time} after you deliver it.",
	} },
	{ Id = "Protection", Version = 1, Tab = "Cars", Icon = "🛡️", Title = "Purchase protection", Color = CYAN, Steps = {
		"Buy a car from a player for at least {Economy.ProtectionMinPricePercent:pct} of its value...",
		"...and nobody can steal it for {Economy.ProtectionDays:days}!",
		"The seller must have owned it for {Economy.ProtectionMinOwnedHours:hours} or more.",
		"A car can be protected only once every {Economy.ProtectionCooldownDays:days}.",
		"Look for the 🛡️ badge before you buy.",
	} },

	-- 🚨 Chases
	{ Id = "Chases", Version = 2, Tab = "Chases", Icon = "🚓", Title = "Chases", Color = RED, Diagram = "chase", Steps = {
		"Stealing a player's car (or any car worth {Value.Expensive:money}+) starts a chase. The owner picks a car and joins.",
		"Players nearby can join for {Chase.JoinWindow:time}. Press J to join.",
		"The stolen car has {Chase.StolenCarHP:n} HP. Each hard ram takes {Chase.DamagePerHit:n} HP.",
		"At 0 HP the top rammer gets the car. Then the owner has a last chance: {Chase.OwnerHitsToRecover:n} rams wins it back!",
		"Chasers have {Chase.MaxDuration:time}. Expensive cars ({Value.Expensive:money}+) give the owner {Steal.DeliverTimeRare:time} to chase.",
	} },
	{ Id = "Contracts", Version = 1, Tab = "Chases", Icon = "📦", Title = "Contracts", Color = GOLD, Diagram = "contracts", Steps = {
		"Press G at your garage to see the contracts.",
		"Pick a job and one of your cars. Drive through {Contracts.Checkpoints:n} checkpoints in order.",
		"Normal contracts are safe. Hot contracts pay {Contracts.HotMultiplier:x} more, but anyone can ram you!",
		"A Hot car has {Contracts.HotHP:n} HP. At 0, the top rammer takes your car.",
		"Out of your car for {Contracts.AbandonTime:time}? The contract fails.",
	} },

	-- 💰 Money
	{ Id = "Earnings", Version = 2, Tab = "Money", Icon = "💵", Title = "Car earnings", Color = GREEN, Diagram = "earnings", Steps = {
		"Your cars make cash while you play, even in your garage.",
		"Expensive cars make more. Every {CarEarnings.Tick:time} they add a bit.",
		"To collect, drive that car far in one go. A bar above the car shows how far.",
		"Each car can only hold so much, so collect often!",
		"If your car is stolen, its cash goes with it.",
	} },
	{ Id = "Selling", Version = 1, Tab = "Money", Icon = "💰", Title = "Selling & net worth", Color = GOLD, Steps = {
		"Sell a car at your garage for {Economy.InstantSellPercent:pct} of its value, right away.",
		"Want more? Put it up for sale for other players (see Car Market).",
		"Net worth = your cash + the value of your cars (not your first free car).",
		"SORA's Leaderboard ranks players by net worth.",
	} },
	{ Id = "Market", Version = 2, Tab = "Money", Icon = "🏪", Title = "Car Market & For sale", Color = PURPLE, Diagram = "sale", Steps = {
		"List a car at your garage or in SORA → My Dealership.",
		"It stands in the Car Market or in your showroom. Players walk up and buy it.",
		"Your price must be at least {Market.ListingMinPercent:pct} of the car's value.",
		"When it sells, you pay {Economy.SalesTax:pct} tax. Up to {Market.MaxListings:n} cars at the Car Market; your showroom has no limit.",
		"Your cars come off sale when you leave the game.",
	} },

	-- 🏢 Dealership (Phase 9)
	-- Version 2: garage sizes and floor-1 displays (step B). Version 3: floors and escalators (step C). Version 4: staff
	-- (step D). Version 5: split in two (floors and staff moved to "Floors").
	{ Id = "Dealership", Version = 5, Tab = "Dealership", Icon = "🏢", Title = "Garage & displays",
		Color = CYAN, Diagram = "displays", Steps = {
		"Open SORA → My Dealership → Upgrades to grow your dealership.",
		"Make your garage bigger, one step at a time: up to {Upgrades.Garage.Sizes.6:n} cars!",
		"Show off your cars on displays. You get {Upgrades.StartDisplays:n} free, then buy more one by one.",
		"Cars on display are safe from thieves, but locked. Take one off to drive it.",
		"Tap For sale on a displayed car to sell it right in your showroom.",
	} },
	-- Version 2: the new dealerships (Config.Dealership.New): escalators both ways, the reception is always there.
	{ Id = "Floors", Version = if NEW then 2 else 1, Tab = "Dealership", Icon = "🏬", Title = "Floors & staff", Color = PURPLE, Steps = {
		"Filled a floor's {Upgrades.DisplaysPerFloor:n} displays? Build the next floor, up to {Upgrades.MaxFloors:n} floors!",
		if NEW then "Ride the escalators: one goes up, the one next to it goes down."
			else "Ride the glass escalators up. Take the stairs next to them to go down.",
		if NEW then "Hire staff in Upgrades: {Staff.Count:n} staff members for your reception."
			else "Hire staff in Upgrades: a reception desk and {Staff.Count:n} staff members.",
		"Visitors press Pick a car at your desk. A staff member walks them to the car, even upstairs!",
	} },
	-- Version 3: painting moved from its own shop into the garage.
	{ Id = "Shop", Version = 3, Tab = "Dealership", Icon = "🎨", Title = "Paint your car", Color = PINK, Steps = {
		"Park one of your cars in your garage. Press Customize to paint it, or Store to put it away.",
		"A new car has no underglow. Pick a glow colour to turn it on.",
		"Pick a colour for the body, rims, underglow or headlights. You see it on your car first!",
		"Each colour costs {Customize.ColourPrice:money}, just once. Then use it on all your cars for free.",
		"Looks only: no extra speed or value. A sold or stolen car goes back to its normal look.",
	} },

	-- Required by the licences of the car models and the map data: keep it while either is in the game.
	{ Id = "Credits", Version = 1, Tab = "Start", Icon = "📜", Title = "Credits", Color = PURPLE, Steps = {
		"Car models: 3D models generated with Meshy, edited by us. Licence: CC BY 4.0, creativecommons.org/licenses/by/4.0",
		"Map data: © OpenStreetMap contributors. Licence: ODbL, openstreetmap.org/copyright",
		"Thank you to everyone who made these. All cars in the game have made-up names.",
	} },

	-- 🔜 Soon
	{ Id = "Racing", Version = 1, Tab = "Soon", Icon = "🏎️", Title = "Racing", Color = GOLD, Soon = "Race other players across the city." },
	{ Id = "Travel", Version = 1, Tab = "Soon", Icon = "🧭", Title = "Travel", Color = CYAN, Soon = "Get around the city fast." },
	{ Id = "Tuning", Version = 1, Tab = "Soon", Icon = "🔧", Title = "Tuning", Color = GREEN, Soon = "Work on your cars in your own way." },
	{ Id = "Wraps", Version = 1, Tab = "Soon", Icon = "🖼️", Title = "Wraps", Color = PINK, Soon = "Cool designs all over your car." },
	{ Id = "Robux", Version = 1, Tab = "Soon", Icon = "💎", Title = "Robux features", Color = PURPLE, Soon = "Extra fun things you can get with Robux." },
} :: { Topic }

Guides.ById = {}
for _, t in Guides.Topics do
	Guides.ById[t.Id] = t
end

local function commas(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return s
end

local function plural(n: number, word: string): string
	local s = if n == math.floor(n) then tostring(n) else ("%.1f"):format(n)
	return s .. " " .. word .. (if n == 1 then "" else "s")
end

local FORMATS: { [string]: (number) -> string } = {
	money = function(v) return "$" .. commas(v) end,
	n = commas,
	pct = function(v)
		local p = v * 100
		return (if p == math.floor(p) then tostring(p) else ("%.1f"):format(p)) .. "%"
	end,
	x = function(v) return tostring(v) .. "x" end,
	hours = function(v) return plural(v, "hour") end,
	days = function(v) return plural(v, "day") end,
	time = function(v)
		if v >= 3600 and v % 3600 == 0 then
			return plural(v / 3600, "hour")
		elseif v >= 60 and v % 30 == 0 then
			return plural(v / 60, "minute")
		end
		return plural(v, "second")
	end,
	clock = function(v) return ("%d:%02d"):format(v // 60, v % 60) end,
}

-- The value at "A.B.C" in Config ("Cars.Id.Field": CarCatalog, "Value.Name": CarValue), or nil.
function Guides.Value(path: string): any
	local node: any = Config
	local parts = path:split(".")
	if parts[1] == "Cars" or parts[1] == "Value" then
		node = if parts[1] == "Cars" then CarCatalog else CarValue
		table.remove(parts, 1)
	end
	for _, key in parts do
		if typeof(node) ~= "table" then
			return nil
		end
		local child = node[key]
		if child == nil and tonumber(key) then -- list entries: {Upgrades.Garage.Sizes.6}
			child = node[tonumber(key)]
		end
		node = child
	end
	return node
end

-- Fills every {Path:format} token. A broken token shows as "?" (Guides.Check reports it).
function Guides.Fill(text: string): string
	return (text:gsub("{([%w%.]+):?(%a*)}", function(path, fmt)
		local v = Guides.Value(path)
		if fmt == "" then
			return if v == nil then "?" else tostring(v)
		end
		local f = FORMATS[fmt]
		return if f and typeof(v) == "number" then f(v) else "?"
	end))
end

-- Self-check: every topic is complete and every token resolves to a value of the right type. Returns problems.
function Guides.Check(): { string }
	local problems = {}
	local tabs = {}
	for _, tab in Guides.Tabs do
		tabs[tab.Id] = true
	end
	for _, t in Guides.Topics do
		if not tabs[t.Tab] then
			table.insert(problems, t.Id .. ": unknown tab " .. t.Tab)
		end
		if not t.Soon and not (t.Steps and #t.Steps >= 3 and #t.Steps <= 5) then
			table.insert(problems, t.Id .. ": needs 3-5 steps")
		end
		for _, step in t.Steps or {} do
			for path, fmt in step:gmatch("{([%w%.]+):?(%a*)}") do
				local v = Guides.Value(path)
				if v == nil or (fmt ~= "" and (not FORMATS[fmt] or typeof(v) ~= "number")) then
					table.insert(problems, ("%s: bad token {%s:%s}"):format(t.Id, path, fmt))
				end
			end
			if Guides.Fill(step):find("[{}]") then
				table.insert(problems, t.Id .. ": unfilled token in \"" .. step .. "\"")
			end
		end
	end
	assert(Guides.Fill("{Chase.MaxDuration:time}") == FORMATS.time(Config.Chase.MaxDuration))
	assert(FORMATS.time(120) == "2 minutes" and FORMATS.time(60) == "1 minute" and FORMATS.time(15) == "15 seconds")
	assert(FORMATS.pct(0.025) == "2.5%" and FORMATS.pct(0.5) == "50%" and FORMATS.clock(300) == "5:00")
	assert(Guides.Fill("{No.Such:n}") == "?")
	return problems
end

return Guides
