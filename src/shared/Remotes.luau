-- Every RemoteEvent is declared here. The server creates them; clients wait for them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local NAMES = {
	"PickBeginnerCar", -- C->S carId: first-join beginner pick
	"SpawnOwnedCar", -- C->S carUuid: take an owned car out of your garage
	"OpenGarage", -- S->C list of { uuid, carId, out, stolen, sellPrice, canSell, why, holdLeft, storedCash, collectDistance,
	-- value, listed, where, listPrice, canList, listWhy, minPrice, protectEligible, showroomFree, marketFree }
	"ListCar", -- C->S carUuid, where ("Market" | "Showroom"), price, fromPad?: put a car on a display spot (Phase 7; from
	-- anywhere since Phase 8). fromPad: refresh SORA instead of opening the garage menu
	"UnlistCar", -- C->S carUuid, fromPad?: take your listed car back to your garage
	"GetMarketListings", -- C->S: SORA Market app (PadService)
	"MarketListings", -- S->C { { id, carId, name, price, seller, where, pos, protection, protected, storedCash, yours } }
	"GetPadGarage", -- C->S: SORA Garage / My Dealership apps
	"PadGarage", -- S->C { cars = garage rows (as OpenGarage, plus listPos, shown), home = Vector3?, maxListings, dealer }
	"GetPadState", -- C->S: ask for PadState (sent on load too)
	"PadState", -- S->C { settings (clamped, defaults filled), lastSeenUpdate, guideSeen, guideHint }
	"SaveSettings", -- C->S settings table (unknown keys dropped, values clamped: Config.Settings)
	"SeenUpdates", -- C->S patch note id: the Updates app was opened (clamped to the newest note)
	"BuyUpgrade", -- C->S key ("Garage" | "Display" | "Floor" | "Staff"): the next step of a dealership upgrade
	"SetShowroom", -- C->S display number, carUuid?: put a stored car on one of your displays (nil: take it off)
	"StaffMenu", -- S->C { owner = userId, name, cars = { { slot, name, value, floor, price? } } }: a reception desk's menu
	"PickCar", -- C->S ownerUserId, display slot: a staff member walks you to that car (StaffService checks it all)
	"ShopState", -- S->C { open, uuid, name, look = { [category] = index }, owned = data.Colours, price }: the shop panel
	"BuyColour", -- C->S carUuid, category, palette index: buy the colour (once per category) and put it on the car
	"ApplyLook", -- C->S carUuid, category, index?: put an owned colour (nil: the default) on the car
	"SeenGuide", -- C->S Guides topic id (saved at its current version) or "hint" (the new-player hint was shown)
	"GetLeaderboard", -- C->S
	"GetProgress", -- C->S: the Profile, Collection and Daily Challenges apps ask on open
	"Progress", -- S->C { stats, daily = { endsAt, set = { { id, progress, done } } }, everOwned = { [carId] = t } }
	"Leaderboard", -- S->C { server = { { name, worth, you } }, global = { { rank, name, worth, you } }?, updatedAt? }
	"ListingOffer", -- S->C { id, carId, price, value, seller, protected, storedCash, yours, warn }: a listed car's prompt
	"BuyListedCar", -- C->S listingId, price: buy it (in person; the price must match)
	"ContractBoard", -- S->C { offers = { { hot, length, pay, distance } }, cars = { { uuid, carId } }, capLeft, hotCapLeft, busy }
	"TakeContract", -- C->S offer index, carUuid (the server keeps the offers; the car is one of yours, spawned at your garage)
	"ContractState", -- S->C { pay, hot, carId, from, points = { Vector3 }, next, started, outUntil?, hp?, maxHp? } or nil
	"InstantSell", -- C->S carUuid: sell a car in your dealership for Economy.InstantSellPercent of its value
	"Notify", -- S->C text, kind?: short message toast; with a kind ("contract" | "sale") it is also logged in SORA Alerts
	"CarSpawned", -- S->C { id, carId, rarity, minBid, zone: Vector3, radius }: world car alert
	"SpawnEnded", -- S->C id, reason ("sold" | "stolen" | "gone")
	"CountdownUpdate", -- S->C { id, timeLeft, topBid, topBidder }
	"PlaceBid", -- C->S spawnId, amount
	"UnlockStarted", -- S->C { id, zones, width, speed, hitsNeeded, maxPresses, timeout } (the Steal prompt starts it)
	"SubmitUnlock", -- C->S carKey, presses { seconds since start } (the server decides hits)
	"UnlockEnded", -- S->C carKey: the server ended the attempt (owner got away), close the bar without submitting
	"JackWindow", -- S->C car model, open: a driven car you can break into right now (slow, close, you on foot)
	"StealAlert", -- S->C { active, carName, thiefName }: someone is breaking into your car
	"SetHeadlights", -- C->S on: headlights of the car you drive (attribute Headlights on the car, so everyone sees them)
	"SetBraking", -- C->S on: the brake pedal of the car you drive (attribute Braking on the car, for the lamps others see)
	"FlipCar", -- C->S: roll the car you're driving back onto its wheels (the server checks tilt, speed, cooldown)
	"ChaseCutscene", -- S->C { chaseId, car, cars = { { uuid, carId } }, endsAt }: owner (picks) and thief, player-car chase
	"PickChaseCar", -- C->S chaseId, uuid: the owner's chase car
	"ChaseInvite", -- S->C { chaseId, carName, rarity, joinUntil }: a chase started near you
	"JoinChase", -- C->S chaseId
	"ChaseHit", -- S->C { chaseId, hitter, hp, phase, paid }
	"ChaseEnded", -- S->C { chaseId, outcome, text }
	"ChaseUpdate", -- S->C { chaseId, x, z, hp, maxHp, phase, timeLeft, holder, carName, radius, role, chasers, owner }
}
-- Unreliable (a lost message is replaced by the next one).
local UNRELIABLE = {
	PlayerDots = true, -- S->C buffer: per player u8 MapIndex, i16 x, i16 z (MapService, Config.Map.DotRate Hz)
	HotContracts = true, -- S->C { { x, z } }: Hot contract cars, for every mini map (Config.Contracts.MapRate Hz)
}
for name in UNRELIABLE do
	table.insert(NAMES, name)
end
-- Studio playtests only: the dev panel (DevPanelService / DevPanelController). Not created at all in a live server.
if RunService:IsStudio() then
	table.insert(NAMES, "DevCommand") -- C->S action, arg
end

local folder
if RunService:IsServer() then
	folder = ReplicatedStorage:FindFirstChild("Remotes") or Instance.new("Folder")
	folder.Name = "Remotes"
	for _, name in NAMES do
		if not folder:FindFirstChild(name) then
			local remote = Instance.new(if UNRELIABLE[name] then "UnreliableRemoteEvent" else "RemoteEvent")
			remote.Name = name
			remote.Parent = folder
		end
	end
	folder.Parent = ReplicatedStorage
else
	folder = ReplicatedStorage:WaitForChild("Remotes")
end

local Remotes = {}
for _, name in NAMES do
	Remotes[name] = folder:WaitForChild(name)
end
return Remotes
