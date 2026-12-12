-- SORA Profile app (PHASE8_PLAN.md §11): your stats, kept on the server (ProgressService), plus live net worth.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Profile = { Name = "Profile", Icon = "👤" }

local ctx
local stats: any = nil

local function played(s: number): string
	return if s >= 3600 then ("%dh %dm"):format(s // 3600, s % 3600 // 60) else ("%dm"):format(s // 60)
end

local function render()
	local page = ctx.page
	Ui.clear(page)
	local player = Players.LocalPlayer
	local worth = player:FindFirstChild("leaderstats") and player.leaderstats:FindFirstChild("NetWorth")
	Ui.header(page, player.DisplayName, ctx.rowHeight(), 0)
	if not stats then
		return
	end
	local biggest = CarCatalog[stats.BiggestStealCar]
	local lines = {
		{ "Net worth", if worth then Ui.money(worth.Value) else "…" },
		{ "Cars stolen", Ui.commas(stats.Stolen) },
		{ "Biggest steal", if biggest then ("%s (%s)"):format(biggest.Name, Ui.money(stats.BiggestSteal)) else "None yet" },
		{ "Chases won / lost", ("%d / %d"):format(stats.ChasesWon, stats.ChasesLost) },
		{ "Chase hits", Ui.commas(stats.ChaseHits) },
		{ "Contracts done", Ui.commas(stats.Contracts) },
		{ "Cars sold / bought", ("%d / %d"):format(stats.Sold, stats.Bought) },
		{ "Time played", played(stats.TimePlayed) },
	}
	local h = ctx.rowHeight() * 0.6
	for i, line in lines do
		local row, text = Ui.row(page, h, i, 1)
		row.Name = "Stat" .. i
		text.Text = ('%s   <font color="#78ff8c"><b>%s</b></font>'):format(line[1], line[2])
	end
end

function Profile.Init(c)
	ctx = c
	Remotes.Progress.OnClientEvent:Connect(function(state)
		if typeof(state) == "table" and typeof(state.stats) == "table" then
			stats = state.stats
			if ctx.current() == Profile then
				render()
			end
		end
	end)
end

function Profile.Show()
	render()
	Remotes.GetProgress:FireServer()
end

return Profile
