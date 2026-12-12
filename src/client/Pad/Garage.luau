-- SORA Garage app (PHASE8_PLAN.md §2): your cars, stored cash, protection time, a waypoint home. Read-only: taking a
-- car out and instant sell stay at the garage terminal. "Spawn here" is a Phase 11 purchase, shown greyed.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Garage = { Name = "Garage", Icon = "🚗" }

local ctx

local function render()
	local page, data = ctx.page, ctx.garage()
	Ui.clear(page)
	local h = ctx.rowHeight()
	local home = Ui.button(page, "🏠 Set waypoint home", Color3.fromRGB(110, 40, 150))
	home.Name = "Home"
	home.Size = UDim2.new(1, -10, 0, h * 0.7)
	home.LayoutOrder = 0
	home.Activated:Connect(function()
		if data and data.home then
			ctx.waypoint(data.home, "Home")
		end
	end)
	if not data then
		return
	end
	local cars = table.clone(data.cars)
	table.sort(cars, function(a, b)
		return (CarCatalog[a.carId] and CarCatalog[a.carId].BaseValue or 0) > (CarCatalog[b.carId] and CarCatalog[b.carId].BaseValue or 0)
	end)
	for i, e in cars do
		local car = CarCatalog[e.carId]
		local row, text = Ui.row(page, h, i, 0.66)
		row.Name = "Car" .. i
		local tag = if e.stolen then '  <font color="#ff6464">STOLEN</font>'
			elseif e.listed then ('  <font color="#ffb450">LISTED %s</font>'):format(Ui.money(e.listPrice or 0))
			elseif e.out then '  <font color="#78c8ff">OUT</font>' else ""
		local extra = {}
		if (e.protectedLeft or 0) > 0 then
			table.insert(extra, "🛡️ " .. Ui.timeLeft(e.protectedLeft))
		end
		if e.holdLeft then
			table.insert(extra, e.why or "")
		end
		text.Text = ('<b>%s</b> <font color="#%s">%s</font>%s\n%s stored · drive %s studs%s'):format(
			car and car.Name or e.carId, (Ui.RARITY[car and car.Rarity or ""] or Color3.new(1, 1, 1)):ToHex(),
			car and car.Rarity or "", tag, Ui.money(e.storedCash or 0), Ui.commas(e.collectDistance or 0),
			if #extra > 0 then "  ·  " .. table.concat(extra, " · ") else "")
		local spawnHere = Ui.rowButton(row, 1, 0.32, "Spawn here 💎\nComing soon", Ui.GREY)
		spawnHere.Name = "SpawnHere"
		spawnHere.AutoButtonColor = false
		spawnHere.TextTransparency = 0.35
	end
	if #cars == 0 then
		local l = Ui.label(page, "No cars yet.", 20)
		l.Size = UDim2.new(1, -10, 0, h)
		l.LayoutOrder = 1
	end
end

function Garage.Init(c)
	ctx = c
end

Garage.Render = render

function Garage.Show()
	render()
	Remotes.GetPadGarage:FireServer()
end

return Garage
