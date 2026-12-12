-- SORA Market app (PHASE8_PLAN.md §1): every car for sale, in the marketplace building and in showrooms. No Buy
-- button: buying stays in person (the server checks BuyRange); "Show on map" sets a waypoint to the car.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Market = { Name = "Market", Icon = "🏪" }

local ctx
local rows: { any } = {}
local sortUp = true
local RARITIES = { "All", "Stock", "Street", "Sport", "Super", "Hyper" }
local filter = 1

local function render()
	local page = ctx.page
	Ui.clear(page)
	local h = ctx.rowHeight()
	local bar = Instance.new("Frame")
	bar.BackgroundTransparency = 1
	bar.Size = UDim2.new(1, -10, 0, h * 0.7)
	bar.LayoutOrder = 0
	bar.Parent = page
	local sortB = Ui.button(bar, if sortUp then "Price ↑" else "Price ↓", Ui.CARD)
	sortB.Name = "Sort"
	sortB.Size = UDim2.fromScale(0.3, 1)
	sortB.Activated:Connect(function()
		sortUp = not sortUp
		render()
	end)
	local rarityB = Ui.button(bar, "Rarity: " .. RARITIES[filter], Ui.CARD)
	rarityB.Name = "Rarity"
	rarityB.Size = UDim2.fromScale(0.36, 1)
	rarityB.Position = UDim2.fromScale(0.32, 0)
	rarityB.TextColor3 = Ui.RARITY[RARITIES[filter]] or Color3.new(1, 1, 1)
	rarityB.Activated:Connect(function()
		filter = filter % #RARITIES + 1
		render()
	end)
	local shown = {}
	for _, r in rows do
		if filter == 1 or r.rarity == RARITIES[filter] then
			table.insert(shown, r)
		end
	end
	table.sort(shown, function(a, b)
		return if sortUp then a.price < b.price else a.price > b.price
	end)
	local count = Ui.label(bar, ("%d for sale"):format(#shown), 18)
	count.Size = UDim2.fromScale(0.3, 1)
	count.Position = UDim2.fromScale(0.7, 0)
	count.Font = Enum.Font.Gotham
	for i, r in shown do
		local row, text = Ui.row(page, h, i, 0.66)
		row.Name = "Listing" .. i
		local color = Ui.RARITY[r.rarity] or Color3.new(1, 1, 1)
		text.Text = ('<b>%s</b> <font color="#%s">%s</font>  <font color="#78ff8c"><b>%s</b></font>%s\n%s · %s\n<font color="#%s">%s</font>')
			:format(r.name, color:ToHex(), r.rarity or "", Ui.money(r.price), if r.yours then "  (yours)" else "",
				r.seller, r.where, if r.protected then "5ac8ff" else "ff8c8c", r.protection)
			.. if r.storedCash > 0 then ("  ·  +%s stored"):format(Ui.money(r.storedCash)) else ""
		local map = Ui.rowButton(row, 1, 0.32, "📍 Show on map", Color3.fromRGB(110, 40, 150))
		map.Name = "ShowOnMap"
		map.Activated:Connect(function()
			ctx.waypoint(r.pos, ("%s · %s"):format(r.name, Ui.money(r.price)))
		end)
	end
	if #shown == 0 then
		local l = Ui.label(page, if #rows == 0 then "No cars for sale right now." else "No cars of this rarity for sale.", 20)
		l.Size = UDim2.new(1, -10, 0, h)
		l.LayoutOrder = 1
	end
end

function Market.Init(c)
	ctx = c
	Remotes.MarketListings.OnClientEvent:Connect(function(list)
		rows = list
		if ctx.current() == Market then
			render()
		end
	end)
	task.spawn(function()
		while true do
			task.wait(Config.Pad.MarketRefresh)
			if ctx.current() == Market then
				Remotes.GetMarketListings:FireServer()
			end
		end
	end)
end

function Market.Show()
	render()
	Remotes.GetMarketListings:FireServer()
end

return Market
