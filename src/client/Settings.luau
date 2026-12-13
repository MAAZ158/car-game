-- The player's SORA settings on the client (PHASE8_PLAN.md §10). Defaults from Config.Settings until the server's
-- PadState arrives; Set applies at once and saves (at most every Config.SettingsCooldown s, the last value wins).
-- Controllers call OnChanged(fn): fn(values) runs now and after every change.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local Settings = {}
Settings.LastSeenUpdate = 0
Settings.GuideSeen = {} :: { [string]: number } -- SORA Guide: topic id -> version opened
Settings.GuideHint = false -- the new-player hint was shown
Settings.Loaded = false

local values: { [string]: any } = {}
for key, spec in Config.Settings do
	values[key] = if typeof(spec) == "table" then spec[1] else spec
end
local listeners: { (any) -> () } = {}
local dirty = false

local function fire()
	for _, fn in listeners do
		task.spawn(fn, values)
	end
end

function Settings.Get(key: string): any
	return values[key]
end

function Settings.OnChanged(fn: (any) -> ())
	table.insert(listeners, fn)
	fn(values)
end

function Settings.Set(key: string, value: any)
	if values[key] ~= value then
		values[key] = value
		dirty = true
		fire()
	end
end

function Settings.Touch(): boolean
	return UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
end

-- The mini map's side in px for this device and the MapSize setting (Cash and Drift controllers sit around it).
function Settings.MapSize(): number
	local base = if Settings.Touch() then Config.Map.SizeMobile else Config.Map.SizePC
	return math.floor(base * (Config.MapSizeScale[values.MapSize] or 1))
end

Remotes.PadState.OnClientEvent:Connect(function(state)
	if typeof(state) ~= "table" then
		return
	end
	if typeof(state.settings) == "table" and not dirty then -- a newer local change wins until it's saved
		for key, v in state.settings do
			values[key] = v
		end
	end
	Settings.LastSeenUpdate = tonumber(state.lastSeenUpdate) or Settings.LastSeenUpdate
	if typeof(state.guideSeen) == "table" then
		for id, v in state.guideSeen do -- merged: a page opened before this arrived stays seen
			Settings.GuideSeen[id] = math.max(Settings.GuideSeen[id] or 0, tonumber(v) or 0)
		end
	end
	Settings.GuideHint = Settings.GuideHint or state.guideHint == true
	Settings.Loaded = true
	fire()
end)
Remotes.GetPadState:FireServer()

task.spawn(function()
	while true do
		task.wait(Config.SettingsCooldown + 0.2)
		if dirty then
			dirty = false
			Remotes.SaveSettings:FireServer(values)
		end
	end
end)

return Settings
