-- Car values for player-facing texts. Players never see a car's rarity (owner, 2026-12-25), only what it is worth; the
-- amounts come from CarCatalog when the game starts, so new cars and prices update every text.
local CarCatalog = require(script.Parent.CarCatalog)
local Config = require(script.Parent.Config)

local CarValue = {}

function CarValue.Money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

-- The cheapest car of these rarities.
local function least(rarities: { [string]: any }): number
	local n = math.huge
	for _, car in CarCatalog do
		if rarities[car.Rarity] then
			n = math.min(n, car.BaseValue)
		end
	end
	return n
end

CarValue.Good = least({ Sport = true, Super = true, Hyper = true }) -- the "steal a car worth" challenge
CarValue.Expensive = least(Config.Chase.Rarities) -- stealing one always starts a chase, with the longer deadline

-- The kinds of cars, cheapest first: key = the Config key (never shown), text = "$6,000+", count = how many cars.
function CarValue.Bands(): { { key: string, text: string, from: number, count: number } }
	local bands = {}
	for key in Config.RarityWeights do
		local count = 0
		for _, car in CarCatalog do
			count += if car.Rarity == key then 1 else 0
		end
		if count > 0 then
			local from = least({ [key] = true })
			table.insert(bands, { key = key, text = CarValue.Money(from) .. "+", from = from, count = count })
		end
	end
	table.sort(bands, function(a, b)
		return a.from < b.from
	end)
	return bands
end

return CarValue
