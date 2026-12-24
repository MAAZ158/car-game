-- SORA Updates app (PHASE8_PLAN.md §7). The owner edits this list: newest note FIRST, each with a new, higher Id.
-- Players see a "New" badge until they open the app once after a note with a higher Id than they've seen is added.
local Config = require(script.Parent.Config)

local notes = {
	{
		Id = 3,
		Date = "2026-12-14",
		Title = "Meet the Kaze RS",
		Lines = {
			"The Bolt Mini has been replaced by the Kaze RS; if you owned one, it's now a Kaze RS.",
			"Your Kaze RS keeps its colours, value and history. It is one of the three starter cars.",
		},
	},
	{
		Id = 2,
		Date = "2026-12-14",
		Title = "Grow your dealership!",
		Lines = {
			"Upgrades: open SORA → My Dealership → Upgrades to make your garage bigger and add more displays.",
			"Build up to 4 floors in your showroom, with glass escalators to ride up.",
			"Hire staff: a reception desk where visitors pick a car, and a staff member walks them to it.",
			"New customization shop: drive in and paint your body, rims, underglow and headlights. Buy a colour once, use it on all your cars.",
			"New Guide app in SORA: short how-to pages for everything in the game.",
		},
	},
	{
		Id = 1,
		Date = "2026-12-13",
		Title = "Welcome to the city!",
		Lines = {
			"Spot world car spawns on the alert banner, race there and bid on them, or break in and steal them.",
			"Steal other players' cars: break in with the unlock bar, then deliver the car to your garage before the timer runs out.",
			"Chases: when a car is stolen, its owner and nearby players can ram it. Win it back, or take it yourself.",
			"Your dealership: a garage for your cars, a showroom, and the contract board. Normal and Hot contracts pay cash.",
			"Car earnings: every car you own saves up cash. Drive it far enough in one go to collect.",
			"Sell instantly at your garage, or list cars in the Marketplace or your showroom for other players to buy.",
			"Bought cars can come with theft protection for a few days.",
			"Drift to get a speed boost. Use the mini map, or press M for the big map.",
			"New: SORA, your in-game pad (I, gamepad Y, or the SORA button). Use it for the Market, your garage and dealership, the leaderboard, alerts and settings.",
		},
	},
}

-- Only while the new dealerships are on. Once they stay on for good, this note moves to the top of the list.
if Config.Dealership.New then
	table.insert(notes, 1, {
		Id = 4,
		Date = "2026-12-25",
		Title = "Brand-new dealerships!",
		Lines = {
			"Every dealership has a new building that fits its district, with your name on the roof.",
			"Your cars stand on platforms: up to 16 on four floors.",
			"Ride the escalators up and down. Staff at the round reception walk visitors to any car.",
			"Your cars, upgrades and cash are all still yours.",
		},
	})
end

return notes
