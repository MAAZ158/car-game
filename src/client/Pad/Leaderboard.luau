-- SORA Leaderboard app (PHASE8_PLAN.md §4): this server's net worth ranking and the all-servers top 10
-- (LeaderboardService: cached, read every few minutes; "Updated n min ago" / "Unavailable right now").
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Leaderboard = { Name = "Leaderboard", Icon = "🏆" }

local ctx
local last: any = nil

local function rows(list, startOrder: number, h: number)
	for i, e in list do
		local row, text = Ui.row(ctx.page, h, startOrder + i, 1)
		row.Name = "Row" .. startOrder + i
		if e.you then
			row.BackgroundColor3 = Color3.fromRGB(40, 70, 95)
		end
		text.Text = ('<b>#%d</b>  %s%s  <font color="#78ff8c"><b>%s</b></font>'):format(e.rank or i, e.name,
			if e.you then " (you)" else "", Ui.money(e.worth))
	end
end

local function render()
	local page = ctx.page
	Ui.clear(page)
	if not last then
		return
	end
	local h = ctx.rowHeight() * 0.6
	Ui.header(page, "This server", ctx.rowHeight(), 0)
	rows(last.server, 0, h)
	local note
	if last.global and last.updatedAt then
		local mins = math.floor((last.now - last.updatedAt) / 60)
		note = if mins < 1 then "updated just now" else ("updated %d min ago"):format(mins)
	end
	local head = Ui.header(page, if note then "All servers · top 10 · " .. note else "All servers · unavailable right now",
		ctx.rowHeight(), 100)
	head.Name = "GlobalHeader"
	if last.global then
		rows(last.global, 100, h)
		if #last.global == 0 then
			local l = Ui.label(page, "No one yet.", 18)
			l.Size = UDim2.new(1, -10, 0, h)
			l.LayoutOrder = 101
		end
	end
end

function Leaderboard.Init(c)
	ctx = c
	Remotes.Leaderboard.OnClientEvent:Connect(function(data)
		if typeof(data) == "table" then
			last = data
			if ctx.current() == Leaderboard then
				render()
			end
		end
	end)
end

function Leaderboard.Show()
	render()
	Remotes.GetLeaderboard:FireServer()
end

return Leaderboard
