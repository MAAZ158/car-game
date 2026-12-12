-- SORA Alerts app (PHASE8_PLAN.md §6): this session's alerts, newest first (Alerts.Keep): car spotted, your car being
-- stolen, chase invites and results, contract results, sales (Notify kinds), texts. Nothing is saved. Logged even when
-- the spawn-alert or chase-invite banner is switched off in Settings. Unread count: badge on the tile and SORA button.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Alerts = { Name = "Alerts", Icon = "🔔" }

local ctx
local entries: { { time: string, icon: string, text: string } } = {}
local unread = 0
local ICONS = { contract = "📋", sale = "💰" }

local function render()
	local page = ctx.page
	Ui.clear(page)
	local h = ctx.rowHeight() * 0.75
	for i, e in entries do
		local row, text = Ui.row(page, h, i, 1)
		row.Name = "Alert" .. i
		text.Text = ('<font color="#8c8ca0">%s</font>  %s %s'):format(e.time, e.icon, e.text)
	end
	if #entries == 0 then
		local l = Ui.label(page, "No alerts yet this session.", 20)
		l.Size = UDim2.new(1, -10, 0, h)
	end
end

-- Adds an alert (also used by other apps, e.g. Texts).
function Alerts.Add(icon: string, text: string)
	table.insert(entries, 1, { time = os.date("%H:%M") :: string, icon = icon, text = text })
	if #entries > Config.Alerts.Keep then
		table.remove(entries)
	end
	if ctx.current() == Alerts then
		render()
	else
		unread += 1
		ctx.badgeChanged()
	end
end

function Alerts.Badge(): string?
	return if unread > 0 then tostring(unread) else nil
end

function Alerts.Init(c)
	ctx = c
	Remotes.Notify.OnClientEvent:Connect(function(text, kind)
		if typeof(text) == "string" and typeof(kind) == "string" then
			Alerts.Add(ICONS[kind] or "•", text)
		end
	end)
	Remotes.CarSpawned.OnClientEvent:Connect(function(info)
		if typeof(info) == "table" then
			Alerts.Add("🚗", ("%s car spotted: %s"):format(tostring(info.rarity), tostring(info.name or "a car")))
		end
	end)
	Remotes.StealAlert.OnClientEvent:Connect(function(info)
		if typeof(info) == "table" and info.active then
			Alerts.Add("🚨", ("%s is breaking into your %s!"):format(tostring(info.thiefName), tostring(info.carName)))
		end
	end)
	Remotes.ChaseInvite.OnClientEvent:Connect(function(info)
		if typeof(info) == "table" then
			Alerts.Add("🏁", ("Chase nearby: %s (J to join)"):format(tostring(info.carName)))
		end
	end)
	Remotes.ChaseEnded.OnClientEvent:Connect(function(info)
		if typeof(info) == "table" and typeof(info.text) == "string" then
			Alerts.Add("🏁", info.text)
		end
	end)
end

function Alerts.Show()
	unread = 0
	ctx.badgeChanged()
	render()
end

return Alerts
