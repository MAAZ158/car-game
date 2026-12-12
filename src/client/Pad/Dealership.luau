-- SORA My Dealership app (PHASE8_PLAN.md §3): your listings (Show on map, Unlist) and List... for any car, from
-- anywhere. The server runs every Phase 7 check (and the 100-stud rule for a car parked out in the city).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ListDialog = require(script.Parent.Parent.ListDialog)
local Ui = require(script.Parent.Ui)

local Dealership = { Name = "My Dealership", Icon = "🏢" }

local ctx
local dialog: Frame
local openDialog: (any) -> ()

local function render()
	local page, data = ctx.page, ctx.garage()
	Ui.clear(page)
	dialog.Visible = false
	if not data then
		return
	end
	local h = ctx.rowHeight()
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
	Ui.header(page, ("Your listings  %d/%d"):format(#listed, data.maxListings or 3), h, 0)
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
end

return Dealership
