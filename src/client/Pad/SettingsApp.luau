-- SORA Settings app (PHASE8_PLAN.md §10): every setting applies at once (Settings.OnChanged in the controllers) and is
-- saved with your profile; the server clamps what it stores. Numbers use - / + steps (works the same on touch).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Settings = require(script.Parent.Parent.Settings)
local Ui = require(script.Parent.Ui)

local SettingsApp = { Name = "Settings", Icon = "⚙️" }

local ctx

-- key, label, step (numbers), percent display
local ROWS = {
	{ "MusicVolume", "Music volume (no music yet)", 0.1, true },
	{ "EffectsVolume", "Sound effects volume", 0.1, true },
	{ "EngineVolume", "Engine volume", 0.1, true },
	{ "CrashShake", "Crash camera shake" },
	{ "FieldOfView", "Field of view", 5 },
	{ "MiniMap", "Mini map" },
	{ "MapSize", "Mini map size" },
	{ "KeyHints", "Key hints" },
	{ "SpeedUnit", "Speed unit" },
	{ "SpawnAlerts", "Car spawn alerts" },
	{ "ChaseInvites", "Chase invites" },
	{ "ButtonSize", "Phone button size", 0.1, true },
	{ "LeftHanded", "Left-handed layout" },
	{ "CinemaLook", "Cinematic colours" },
	{ "MotionEffects", "Speed effects" },
	{ "RainEffects", "Rain" },
	{ "ShowcaseCamera", "Showcase camera" },
	{ "LowEffects", "Low effects" },
}

local function shown(key: string, pct: boolean?): string
	local v = Settings.Get(key)
	if typeof(v) == "boolean" then
		return if v then "ON" else "OFF"
	elseif typeof(v) == "number" then
		return if pct then ("%d%%"):format(math.round(v * 100)) else tostring(math.round(v))
	end
	return tostring(v)
end

local function render()
	local page = ctx.page
	Ui.clear(page)
	local h = ctx.rowHeight() * 0.7
	for i, r in ROWS do
		local key, step, pct = r[1], r[3], r[4]
		local spec = Config.Settings[key]
		local row, text = Ui.row(page, h, i, 0.55)
		row.Name = key
		text.Text = "<b>" .. r[2] .. "</b>"
		if typeof(spec) == "table" and typeof(spec[1]) == "number" then
			local value = Ui.label(row, shown(key, pct), 20)
			value.Name = "Value"
			value.AnchorPoint = Vector2.new(1, 0.5)
			value.Position = UDim2.new(0.86, -6, 0.5, 0)
			value.Size = UDim2.new(0.16, 0, 0.8, 0)
			for _, d in { { "Minus", "−", 0.7, -1 }, { "Plus", "+", 1, 1 } } do
				local b = Ui.button(row, d[2], Ui.CARD, 26)
				b.Name = d[1]
				b.BackgroundColor3 = Color3.fromRGB(55, 45, 85)
				b.AnchorPoint = Vector2.new(1, 0.5)
				b.Position = UDim2.new(d[3], -6, 0.5, 0)
				b.Size = UDim2.new(0.13, 0, 1, -12)
				b.Activated:Connect(function()
					local v = math.clamp(math.round((Settings.Get(key) + d[4] * step) / step) * step, spec[2], spec[3])
					Settings.Set(key, v)
					value.Text = shown(key, pct)
				end)
			end
		else
			local b = Ui.rowButton(row, 1, 0.3, shown(key), Color3.fromRGB(55, 45, 85))
			b.Name = "Toggle"
			local function paint()
				b.Text = shown(key)
				b.BackgroundColor3 = if Settings.Get(key) == false then Ui.GREY
					elseif Settings.Get(key) == true then Color3.fromRGB(30, 120, 70) else Color3.fromRGB(55, 45, 85)
			end
			paint()
			b.Activated:Connect(function()
				local v = Settings.Get(key)
				if typeof(v) == "boolean" then
					Settings.Set(key, not v)
				else
					local i = table.find(spec, v, 2) or 1
					Settings.Set(key, spec[(i - 1) % (#spec - 1) + 2]) -- next choice (choices are spec[2..])
				end
				paint()
			end)
		end
	end
end

function SettingsApp.Init(c)
	ctx = c
end

function SettingsApp.Show()
	render()
end

return SettingsApp
