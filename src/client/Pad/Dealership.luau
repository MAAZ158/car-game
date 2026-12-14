-- SORA My Dealership app. Tabs (PHASE9_PLAN.md §3, §6):
--   Showroom: your displays; put a stored car on one, take it off, or put it up For sale (the Phase 7 List dialog).
--   Sales (PHASE8_PLAN.md §3): your listings (Show on map, Unlist) and List... for any car, from anywhere.
--   Upgrades: the next step of each dealership upgrade and its price (garage, displays, floors, staff, shop).
-- The server runs every check again (Phase 7 rules, the 100-stud rule for a car parked out in the city, upgrade order).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ListDialog = require(script.Parent.Parent.ListDialog)
local Ui = require(script.Parent.Ui)

local Dealership = { Name = "My Dealership", Icon = "🏢" }

local ctx
local dialog: Frame
local openDialog: (any) -> ()
local tab = "Showroom"
local picking: number? = nil -- the display being filled (car picker open)
local render: () -> ()

local GREEN, ORANGE, BLUE, PURPLE = Color3.fromRGB(30, 140, 70), Color3.fromRGB(170, 100, 30),
	Color3.fromRGB(30, 90, 150), Color3.fromRGB(110, 40, 150)

local function carText(e): string
	local car = CarCatalog[e.carId]
	return ('<b>%s</b> <font color="#%s">%s</font>'):format(car and car.Name or e.carId,
		(Ui.RARITY[car and car.Rarity or ""] or Color3.new(1, 1, 1)):ToHex(), car and car.Rarity or "")
end

local function note(page: Instance, text: string, h: number, order: number)
	local l = Ui.label(page, text, 18)
	l.Font = Enum.Font.Gotham
	l.Size = UDim2.new(1, -10, 0, h * 0.5)
	l.LayoutOrder = order
	return l
end

local function tabs(page: Instance, h: number)
	local bar = Instance.new("Frame")
	bar.Name = "Tabs"
	bar.BackgroundTransparency = 1
	bar.Size = UDim2.new(1, -10, 0, math.floor(h * 0.55))
	bar.LayoutOrder = -1
	bar.Parent = page
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.Padding = UDim.new(0, 6)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = bar
	for i, t in { { "Showroom", "🖼️ Showroom" }, { "Sales", "🏷️ Sales" }, { "Upgrades", "⬆️ Upgrades" } } do
		local b = Ui.button(bar, t[2], if tab == t[1] then Ui.ACCENT else Ui.CARD, 18)
		b.Name = "Tab" .. t[1]
		b.LayoutOrder = i
		b.Size = UDim2.new(1 / 3, -4, 1, 0)
		if tab == t[1] then
			b.TextColor3 = Ui.BG
		end
		b.Activated:Connect(function()
			tab, picking = t[1], nil
			render()
		end)
	end
end

-- Showroom tab: one row per bought display, then a pointer to Upgrades.
local function renderShowroom(page: Instance, data, h: number)
	local dealer = data.dealer
	if not dealer then
		return
	end
	local byUuid = {}
	for _, e in data.cars do
		byUuid[e.uuid] = e
	end
	Ui.header(page, ("Displays %d / %d  ·  Floors %d / %d"):format(dealer.displays, dealer.displaysMax, dealer.floors,
		dealer.floorsMax), h, 0)
	for slot = 1, dealer.displays do
		local e = byUuid[dealer.showroom[tostring(slot)] or ""]
		local row, text = Ui.row(page, h, slot, 0.5)
		row.Name = "Display" .. slot
		if e then
			text.Text = ("Display %d · %s\n%s"):format(slot, carText(e), if e.listed
				then ('<font color="#78ff8c"><b>For sale %s</b></font>'):format(Ui.money(e.listPrice or 0)) else "On show")
			if e.listed then
				local stop = Ui.rowButton(row, 1, 0.3, "Stop sale", ORANGE)
				stop.Name = "StopSale"
				stop.Activated:Connect(function()
					Remotes.UnlistCar:FireServer(e.uuid, true)
				end)
			else
				local off = Ui.rowButton(row, 1, 0.24, "Take off", ORANGE)
				off.Name = "TakeOff"
				off.Activated:Connect(function()
					Remotes.SetShowroom:FireServer(slot, nil)
				end)
				local sale = Ui.rowButton(row, 2, 0.24, if e.canList then "For sale..." else e.listWhy or "Can't sell",
					if e.canList then BLUE else Ui.GREY)
				sale.Name = "ForSale"
				sale.Activated:Connect(function()
					if e.canList then
						openDialog(e) -- the server's row only offers this display for a shown car
					end
				end)
			end
		else
			text.Text = ("Display %d\n<font color=\"#aab0c8\">Empty</font>"):format(slot)
			local put = Ui.rowButton(row, 1, 0.34, "Put a car...", PURPLE)
			put.Name = "PutCar"
			put.Activated:Connect(function()
				picking = slot
				render()
			end)
		end
	end
	if dealer.displays < dealer.displaysMax then
		local row, text = Ui.row(page, h, 100, 0.6)
		row.Name = "MoreDisplays"
		text.Text = "🔒 More displays\nBuy them in Upgrades"
		local go = Ui.rowButton(row, 1, 0.3, "Upgrades", Ui.CARD)
		go.Activated:Connect(function()
			tab = "Upgrades"
			render()
		end)
	end
	note(page, "Cars on display are safe from thieves, but locked: take one off to drive it.", h, 101)
end

-- The car picker for one display: cars stored in your garage that aren't shown, listed, out or stolen.
local function renderPicker(page: Instance, data, h: number)
	Ui.header(page, ("Pick a car for display %d"):format(picking :: number), h, 0)
	local cancel = Ui.button(page, "‹ Cancel", Ui.CARD, 18)
	cancel.Name = "Cancel"
	cancel.Size = UDim2.new(0, math.floor(h * 2), 0, math.floor(h * 0.5))
	cancel.LayoutOrder = 1
	cancel.Activated:Connect(function()
		picking = nil
		render()
	end)
	local order = 2
	for _, e in data.cars do
		if e.out or e.stolen or e.listed or e.shown then
			continue
		end
		local row, text = Ui.row(page, h, order, 0.6)
		row.Name = "Pick" .. order
		order += 1
		text.Text = ("%s\nvalue %s"):format(carText(e), Ui.money(e.value or 0))
		local show = Ui.rowButton(row, 1, 0.3, "Show", GREEN)
		show.Name = "Show"
		show.Activated:Connect(function()
			Remotes.SetShowroom:FireServer(picking, e.uuid)
			picking = nil
		end)
	end
	if order == 2 then
		note(page, "No cars in your garage to show. A car out driving must be parked in your garage first.", h, 2)
	end
end

local UPGRADE_NAMES = { Garage = "🅿️ Garage", Display = "🖼️ Displays", Floor = "🏢 Floors", Staff = "🧑‍💼 Staff",
	Shop = "🎨 Customization shop" }

-- Upgrades tab: what you have, the next step and its price, Buy (greyed with the reason when it can't be bought).
local function renderUpgrades(page: Instance, data, h: number)
	local dealer = data.dealer
	if not dealer then
		return
	end
	Ui.header(page, "Upgrades", h, 0)
	for i, r in dealer.rows do
		local have = if r.key == "Garage" then ("%d cars stored · room for %d (max %d)"):format(dealer.cars, dealer.garageSize, dealer.garageMax)
			elseif r.key == "Display" then ("%d / %d displays"):format(dealer.displays, dealer.displaysMax)
			elseif r.key == "Floor" then ("%d / %d floors"):format(dealer.floors, dealer.floorsMax)
			elseif r.key == "Staff" then if dealer.staff then "Hired" else "Reception + 6 staff walk visitors to your cars"
			else if dealer.shop then "Built" else "Paint your cars: body, rims, underglow, headlights"
		local nextText = if r.maxed then "✓ Max" else ("Next: %s — %s"):format(r.label, Ui.money(r.price or 0))
		local row, text = Ui.row(page, h, i, 0.62)
		row.Name = "Upgrade" .. r.key
		text.Text = ("<b>%s</b>  %s\n%s"):format(UPGRADE_NAMES[r.key] or r.key, have, nextText)
		local ok = not r.maxed and not r.why
		local buy = Ui.rowButton(row, 1, 0.34, if r.maxed then "Max" elseif r.why then r.why else "Buy", if ok then GREEN else Ui.GREY)
		buy.Name = "Buy"
		buy.AutoButtonColor = ok
		buy.Activated:Connect(function()
			if ok then
				Remotes.BuyUpgrade:FireServer(r.key)
			end
		end)
	end
	local row, text = Ui.row(page, h, 50, 0.62)
	row.Name = "UpgradeTuning"
	row.BackgroundTransparency = 0.5
	text.Text = "<b>🔧 Tuning</b>\nComing soon"
	note(page, "Colours for your cars are bought in your customization shop, not here.", h, 51)
end

local function renderSales(page: Instance, data, h: number)
	local listed, rest = {}, {}
	for _, e in data.cars do
		table.insert(if e.listed then listed else rest, e)
	end
	local function value(e)
		return CarCatalog[e.carId] and CarCatalog[e.carId].BaseValue or 0
	end
	table.sort(rest, function(a, b)
		return value(a) > value(b)
	end)
	local atMarket = 0
	for _, e in listed do
		atMarket += if e.where == "Market" then 1 else 0
	end
	Ui.header(page, ("Your listings  ·  Car Market %d/%d"):format(atMarket, data.maxListings or 3), h, 0)
	local order = 1
	for _, e in listed do
		local car = CarCatalog[e.carId]
		local row, text = Ui.row(page, h, order, 0.5)
		row.Name = "Listed" .. order
		order += 1
		text.Text = ('<b>%s</b>  <font color="#78ff8c"><b>%s</b></font>\n%s'):format(car and car.Name or e.carId,
			Ui.money(e.listPrice or 0), if e.where == "Market" then "Marketplace" else "Your showroom")
		local unlist = Ui.rowButton(row, 1, 0.24, "Unlist", Color3.fromRGB(170, 100, 30))
		unlist.Name = "Unlist"
		unlist.Activated:Connect(function()
			Remotes.UnlistCar:FireServer(e.uuid, true)
		end)
		local map = Ui.rowButton(row, 2, 0.24, "📍 Map", Color3.fromRGB(110, 40, 150))
		map.Name = "ShowOnMap"
		map.Activated:Connect(function()
			if e.listPos then
				ctx.waypoint(e.listPos, car and car.Name or "Your car")
			end
		end)
	end
	if #listed == 0 then
		local l = Ui.label(page, "Nothing listed.", 18)
		l.Font = Enum.Font.Gotham
		l.Size = UDim2.new(1, -10, 0, h * 0.5)
		l.LayoutOrder = order
		order += 1
	end
	Ui.header(page, "List a car", h, order)
	order += 1
	for _, e in rest do
		local car = CarCatalog[e.carId]
		local row, text = Ui.row(page, h, order, 0.6)
		row.Name = "Car" .. order
		order += 1
		text.Text = ('<b>%s</b> <font color="#%s">%s</font>\nvalue %s%s'):format(car and car.Name or e.carId,
			(Ui.RARITY[car and car.Rarity or ""] or Color3.new(1, 1, 1)):ToHex(), car and car.Rarity or "",
			Ui.money(e.value or 0), if e.out then " · out" else "")
		local b = Ui.rowButton(row, 1, 0.38, if e.canList then "List..." else e.listWhy or "Can't list",
			if e.canList then Color3.fromRGB(30, 90, 150) else Ui.GREY)
		b.Name = "List"
		b.AutoButtonColor = e.canList == true
		b.Activated:Connect(function()
			if e.canList then
				openDialog(e)
			end
		end)
	end
end

render = function()
	local page, data = ctx.page, ctx.garage()
	Ui.clear(page)
	dialog.Visible = false
	if not data then
		return
	end
	local h = ctx.rowHeight()
	tabs(page, h)
	if picking then
		renderPicker(page, data, h)
	elseif tab == "Showroom" then
		renderShowroom(page, data, h)
	elseif tab == "Upgrades" then
		renderUpgrades(page, data, h)
	else
		renderSales(page, data, h)
	end
end

function Dealership.Init(c)
	ctx = c
	dialog, openDialog = ListDialog.new(ctx.device, function(uuid, where, price)
		Remotes.ListCar:FireServer(uuid, where, price, true)
	end)
	dialog.ZIndex = 20
	for _, d in dialog:GetDescendants() do
		if d:IsA("GuiObject") then
			d.ZIndex += 15
		end
	end
end

Dealership.Render = render

function Dealership.Show()
	render()
	Remotes.GetPadGarage:FireServer()
end

function Dealership.Hide()
	dialog.Visible = false
	picking = nil
end

return Dealership
