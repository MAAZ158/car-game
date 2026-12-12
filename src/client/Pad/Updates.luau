-- SORA Updates app (PHASE8_PLAN.md §7): the owner's patch notes (shared/PatchNotes.luau, newest first). "New" badge
-- until the player opens the app after a note newer than the one they last saw (data LastSeenUpdate).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PatchNotes = require(ReplicatedStorage.Shared.PatchNotes)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Settings = require(script.Parent.Parent.Settings)
local Ui = require(script.Parent.Ui)

local Updates = { Name = "Updates", Icon = "📰" }

local ctx

local function newest(): number
	return PatchNotes[1] and PatchNotes[1].Id or 0
end

function Updates.Badge(): string?
	return if Settings.Loaded and newest() > Settings.LastSeenUpdate then "New" else nil
end

function Updates.Init(c)
	ctx = c
	Settings.OnChanged(function()
		ctx.badgeChanged()
	end)
end

function Updates.Show()
	local page = ctx.page
	Ui.clear(page)
	for i, note in PatchNotes do
		local title = Ui.header(page, ("%s  ·  %s"):format(note.Title, note.Date), ctx.rowHeight(), i * 2 - 1)
		title.Name = "Note" .. note.Id
		local body = Ui.label(page, "• " .. table.concat(note.Lines, "\n• "), 18)
		body.Name = "Body" .. note.Id
		body.TextScaled = false
		body.TextSize = 16
		body.Font = Enum.Font.Gotham
		body.TextXAlignment = Enum.TextXAlignment.Left
		body.TextYAlignment = Enum.TextYAlignment.Top
		body.AutomaticSize = Enum.AutomaticSize.Y
		body.Size = UDim2.new(1, -10, 0, 0)
		body.LayoutOrder = i * 2
	end
	if newest() > Settings.LastSeenUpdate then
		Settings.LastSeenUpdate = newest()
		Remotes.SeenUpdates:FireServer(newest())
		ctx.badgeChanged()
	end
end

return Updates
