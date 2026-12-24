--!nocheck
-- Self-check: players never see a car's rarity (owner, 2026-12-25). Run in edit mode through execute_luau:
--   return require(game.ServerStorage.Tools.TestRarityText:Clone())
-- Errors with every place that would show it: a rarity word in a string, or a car's rarity read by a client script.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarValue = require(ReplicatedStorage.Shared.CarValue)

-- Data tables, the Studio-only dev panel and road names ("Market Street") are not player text about cars.
local SKIP = { Config = true, CarCatalog = true, MapData = true, DevPanelController = true, DevPanelService = true }
local READS_RARITY = { SpawnAlertController = true } -- picks the entrance animation, shows no word or colour

local words = { "rarity", "rarities", "rare", "rarer", "rarest" }
for name in Config.RarityWeights do
	table.insert(words, name:lower())
end

local function badWord(text: string): string?
	local spaced = " " .. text:gsub("{.-}", " "):gsub("%a+ Street", " "):lower():gsub("[^%a]+", " ") .. " "
	for _, word in words do
		if spaced:find(" " .. word .. " ", 1, true) then
			return word
		end
	end
	return nil
end

-- Every string of a script, comments left out; escaped quotes stay inside their string.
local function strings(source: string): { string }
	local found, i, n = {}, 1, #source
	while i <= n do
		local c = source:sub(i, i)
		if source:sub(i, i + 1) == "--" then
			local _, _, eq = source:find("^%-%-%[(=*)%[", i)
			local _, stop = source:find(if eq then "]" .. eq .. "]" else "\n", i, true)
			i = (stop or n) + 1
		elseif c == '"' or c == "'" or c == "`" then
			local j = i + 1
			while j <= n and source:sub(j, j) ~= c do
				j += if source:sub(j, j) == "\\" then 2 else 1
			end
			table.insert(found, source:sub(i + 1, j - 1))
			i = j + 1
		else
			i += 1
		end
	end
	return found
end

-- The checker itself: it must catch what it is for, and nothing else.
assert(badWord("Steal a Super car") and badWord("Rarity: All") and badWord("(Hyper)"))
assert(not badWord("Market Street") and not badWord("Superb {Value.Sport:money}") and not badWord("Transport"))
local got = strings('local a = "x \\" y" -- "no"\nlocal b = \'z\'')
assert(#got == 2 and got[1] == 'x \\" y' and got[2] == "z")

local problems, scripts = {}, 0
local function scan(root: Instance, client: boolean, server: boolean)
	for _, d in root:GetDescendants() do
		if not d:IsA("LuaSourceContainer") or SKIP[d.Name] or d.Name == "ProfileStore" then
			continue
		end
		scripts += 1
		for _, text in strings(d.Source) do
			local word = badWord(text)
			-- server code also uses the words as keys ("Rarity"): only texts, which have a space or a format in them
			if word and (not server or text:find("[ %%]")) then
				table.insert(problems, ("%s: \"%s\" in \"%s\""):format(d.Name, word, text))
			end
		end
		if client and not READS_RARITY[d.Name] and d.Source:find("[%.\"][Rr]arity%f[%A]") then
			table.insert(problems, d.Name .. ": reads a car's rarity")
		end
	end
end
scan(ReplicatedStorage.Shared, false, false)
scan(StarterPlayer.StarterPlayerScripts, true, false)
scan(ServerScriptService, false, true)

-- "worth $X+" must mean exactly the cars the game treats that way.
for _, car in CarCatalog do
	if (car.BaseValue >= CarValue.Expensive) ~= (Config.Chase.Rarities[car.Rarity] == true) then
		table.insert(problems, car.Name .. ": its value doesn't fit the \"worth X+\" texts")
	end
end

assert(scripts > 60, "scripts missing")
assert(#problems == 0, "rarity shown to players:\n" .. table.concat(problems, "\n"))
return ("rarity text check OK: %d scripts"):format(scripts)
