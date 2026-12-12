-- Garage menu (opened by the server when you use your garage terminal) with Sell buttons and a confirm step,
-- List... / Unlist buttons and the listing dialog (Phase 7), Notify toasts, and hiding the garage prompts of
-- dealerships that aren't yours.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)

local player = Players.LocalPlayer
local GarageController = {}

local gui: ScreenGui
local panel: Frame
local list: ScrollingFrame
local toast: TextLabel
local confirm: Frame
local confirmText: TextLabel
local confirmYes: TextButton
local pendingSell: string? = nil -- uuid waiting for Yes
local rowHeight = 60 -- 46 on short screens (see fit)
local holds: { { button: TextButton, endsAt: number, price: number } } = {} -- stolen-hold countdowns
local openListDialog: (entry: any) -> () -- set in build()
local listDialog: Frame

local SELL_COLOR = Color3.fromRGB(30, 120, 70)
local GREY = Color3.fromRGB(70, 70, 80)

local function commas(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return s
end

local function money(n: number): string
	return "$" .. commas(n)
end

local function close()
	panel.Visible = false
	confirm.Visible = false
	listDialog.Visible = false
	pendingSell = nil
end

local function textButton(parent, text, height, color)
	local b = Instance.new("TextButton")
	b.Size = UDim2.new(1, 0, 0, height)
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 10), UDim.new(0, 10)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
	pad.Parent = b
	return b
end

local function open(cars)
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
	table.clear(holds)
	confirm.Visible = false
	listDialog.Visible = false
	pendingSell = nil
	if #cars == 0 then
		local l = Instance.new("TextLabel")
		l.Size = UDim2.new(1, 0, 0, 40)
		l.BackgroundTransparency = 1
		l.TextColor3 = Color3.new(1, 1, 1)
		l.TextScaled = true
		l.Text = "No cars yet."
		l.Parent = list
	end
	table.sort(cars, function(a, b)
		return (CarCatalog[a.carId] and CarCatalog[a.carId].BaseValue or 0) < (CarCatalog[b.carId] and CarCatalog[b.carId].BaseValue or 0)
	end)
	for _, entry in cars do
		local car = CarCatalog[entry.carId]
		if car then
			local row = Instance.new("Frame")
			row.Name = entry.carId
			row.Size = UDim2.new(1, -8, 0, rowHeight)
			row.BackgroundTransparency = 1
			row.Parent = list
			local tag = if entry.stolen then "  - STOLEN" elseif entry.listed then "  - LISTED " .. money(entry.listPrice or 0)
				elseif entry.out then "  - OUT" else ""
			local left = entry.protectedLeft or 0 -- purchase protection (Phase 7)
			if left > 0 then
				tag ..= if left >= 86400 then ("  🛡️ %dd %dh left"):format(left // 86400, left % 86400 // 3600)
					else ("  🛡️ %dh %dm left"):format(left // 3600, left % 3600 // 60)
			end
			-- Second line: car earnings stored in it and the drive that collects them.
			local b = textButton(row, ("%s  (%s)%s\n%s stored · drive %s studs"):format(car.Name, car.Rarity, tag,
				money(entry.storedCash or 0), commas(entry.collectDistance or 0)), rowHeight,
				if entry.stolen then Color3.fromRGB(110, 25, 35) else Color3.fromRGB(40, 25, 65))
			b.Name = "Spawn"
			b.Size = UDim2.fromScale(0.5, 1)
			b.TextXAlignment = Enum.TextXAlignment.Left
			b.Activated:Connect(function()
				Remotes.SpawnOwnedCar:FireServer(entry.uuid)
				close()
			end)
			local price = entry.sellPrice or 0
			local sell = textButton(row, if entry.canSell then "Sell " .. money(price) else entry.why or "Can't sell", rowHeight,
				if entry.canSell then SELL_COLOR else GREY)
			sell.Name = "Sell"
			sell.Size = UDim2.fromScale(0.23, 1)
			sell.Position = UDim2.fromScale(0.77, 0)
			-- List... (or Unlist when it's listed). Greyed with the reason when it can't be listed.
			local listable = entry.listed or entry.canList
			local listB = textButton(row, if entry.listed then "Unlist" elseif entry.canList then "List..." else entry.listWhy or "Can't list",
				rowHeight, if entry.listed then Color3.fromRGB(170, 100, 30) elseif entry.canList then Color3.fromRGB(30, 90, 150) else GREY)
			listB.Name = "List"
			listB.Size = UDim2.fromScale(0.24, 1)
			listB.Position = UDim2.fromScale(0.515, 0)
			listB.AutoButtonColor = listable == true
			listB.Activated:Connect(function()
				if entry.listed then
					Remotes.UnlistCar:FireServer(entry.uuid)
				elseif entry.canList then
					openListDialog(entry)
				end
			end)
			sell.AutoButtonColor = entry.canSell == true
			if entry.holdLeft then
				table.insert(holds, { button = sell, endsAt = os.clock() + entry.holdLeft, price = price })
			end
			sell.Activated:Connect(function()
				-- During a hold the button turns green when the countdown ends; the server checks again either way.
				if sell.BackgroundColor3 ~= SELL_COLOR then
					return
				end
				pendingSell = entry.uuid
				confirmText.Text = ("Sell %s for %s?"):format(car.Name, money(price))
					.. if (entry.storedCash or 0) > 0 then ("\nIts %s stored cash is lost."):format(money(entry.storedCash)) else ""
				confirm.Visible = true
			end)
		end
	end
	panel.Visible = true
end

local function showToast(text: string)
	toast.Text = text
	toast.Visible = true
	local shown = text
	task.delay(3, function()
		if toast.Text == shown then
			toast.Visible = false
		end
	end)
end

local function build()
	gui = Instance.new("ScreenGui")
	gui.Name = "Garage"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7 -- above the mini map (5) and spawn alerts (6): menus must not be covered

	panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.fromScale(0.9, 0.8)
	panel.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	panel.Visible = false
	panel.Parent = gui
	Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint") -- phone: most of the screen; PC: a compact panel
	max.MaxSize = Vector2.new(420, 460)
	max.Parent = panel

	local title = Instance.new("TextLabel")
	title.BackgroundTransparency = 1
	title.Size = UDim2.new(1, -20, 0, 40)
	title.Position = UDim2.fromOffset(10, 8)
	title.Text = "Your garage"
	title.TextScaled = true
	title.Font = Enum.Font.GothamBold
	title.TextColor3 = Color3.new(1, 1, 1)
	title.Parent = panel

	list = Instance.new("ScrollingFrame")
	list.BackgroundTransparency = 1
	list.Position = UDim2.fromOffset(10, 56)
	list.Size = UDim2.new(1, -20, 1, -126)
	list.AutomaticCanvasSize = Enum.AutomaticSize.Y
	list.CanvasSize = UDim2.new()
	list.ScrollBarThickness = 6
	list.Parent = panel
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.Parent = list

	local closeButton = textButton(panel, "Close", 52, Color3.fromRGB(90, 40, 60))
	closeButton.Name = "Close"
	closeButton.Size = UDim2.new(1, -20, 0, 52)
	closeButton.Position = UDim2.new(0, 10, 1, -62)
	closeButton.Activated:Connect(close)

	-- Confirm step: covers the panel so a misclick can't sell a car.
	confirm = Instance.new("Frame")
	confirm.Name = "Confirm"
	confirm.Size = UDim2.fromScale(1, 1)
	confirm.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	confirm.BackgroundTransparency = 0.05
	confirm.ZIndex = 5
	confirm.Visible = false
	confirm.Parent = panel
	Instance.new("UICorner", confirm).CornerRadius = UDim.new(0, 12)
	confirmText = Instance.new("TextLabel")
	confirmText.BackgroundTransparency = 1
	confirmText.Position = UDim2.fromScale(0.05, 0.2)
	confirmText.Size = UDim2.fromScale(0.9, 0.25)
	confirmText.TextScaled = true
	confirmText.TextWrapped = true
	confirmText.Font = Enum.Font.GothamBold
	confirmText.TextColor3 = Color3.new(1, 1, 1)
	confirmText.ZIndex = 6
	confirmText.Parent = confirm
	confirmYes = textButton(confirm, "Yes, sell", 56, SELL_COLOR)
	confirmYes.Name = "Yes"
	confirmYes.Position = UDim2.fromScale(0.05, 0.6)
	confirmYes.Size = UDim2.new(0.42, 0, 0, 56)
	confirmYes.ZIndex = 6
	confirmYes.Activated:Connect(function()
		if pendingSell then
			Remotes.InstantSell:FireServer(pendingSell)
		end
		confirm.Visible = false
		pendingSell = nil
	end)
	local confirmNo = textButton(confirm, "No", 56, Color3.fromRGB(90, 40, 60))
	confirmNo.Name = "No"
	confirmNo.Position = UDim2.fromScale(0.53, 0.6)
	confirmNo.Size = UDim2.new(0.42, 0, 0, 56)
	confirmNo.ZIndex = 6
	confirmNo.Activated:Connect(function()
		confirm.Visible = false
		pendingSell = nil
	end)

	-- Listing dialog: where (showroom / marketplace, with free spots), price (minimum shown), what you get after tax,
	-- and whether the buyer gets purchase protection at that price.
	listDialog = Instance.new("Frame")
	listDialog.Name = "ListDialog"
	listDialog.Size = UDim2.fromScale(1, 1)
	listDialog.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	listDialog.BackgroundTransparency = 0.02
	listDialog.ZIndex = 5
	listDialog.Visible = false
	listDialog.Parent = panel
	Instance.new("UICorner", listDialog).CornerRadius = UDim.new(0, 12)
	local function label(name, y, h, color)
		local l = Instance.new("TextLabel")
		l.Name = name
		l.BackgroundTransparency = 1
		l.Position = UDim2.fromScale(0.05, y)
		l.Size = UDim2.fromScale(0.9, h)
		l.TextScaled = true
		l.TextWrapped = true
		l.Font = Enum.Font.GothamBold
		l.TextColor3 = color or Color3.new(1, 1, 1)
		l.ZIndex = 6
		l.Parent = listDialog
		return l
	end
	local dTitle = label("Title", 0.03, 0.1)
	local whereButtons = {}
	for i, where in { "Showroom", "Market" } do
		local wb = textButton(listDialog, where, 40, GREY)
		wb.Name = where
		wb.Position = UDim2.fromScale(if i == 1 then 0.05 else 0.53, 0.15)
		wb.Size = UDim2.fromScale(0.42, 0.13)
		wb.ZIndex = 6
		whereButtons[where] = wb
	end
	local priceBox = Instance.new("TextBox")
	priceBox.Name = "Price"
	priceBox.Position = UDim2.fromScale(0.05, 0.32)
	priceBox.Size = UDim2.fromScale(0.9, 0.12)
	priceBox.BackgroundColor3 = Color3.fromRGB(45, 35, 65)
	priceBox.TextColor3 = Color3.new(1, 1, 1)
	priceBox.PlaceholderText = "Price"
	priceBox.Font = Enum.Font.GothamBold
	priceBox.TextScaled = true
	priceBox.ClearTextOnFocus = false
	priceBox.ZIndex = 6
	priceBox.Parent = listDialog
	Instance.new("UICorner", priceBox).CornerRadius = UDim.new(0, 8)
	local dInfo = label("Info", 0.46, 0.27, Color3.fromRGB(210, 210, 225))
	dInfo.Font = Enum.Font.Gotham
	local listYes = textButton(listDialog, "List", 56, Color3.fromRGB(30, 90, 150))
	listYes.Name = "Yes"
	listYes.Position = UDim2.fromScale(0.05, 0.77)
	listYes.Size = UDim2.new(0.42, 0, 0.17, 0)
	listYes.ZIndex = 6
	local listNo = textButton(listDialog, "Cancel", 56, Color3.fromRGB(90, 40, 60))
	listNo.Name = "No"
	listNo.Position = UDim2.fromScale(0.53, 0.77)
	listNo.Size = UDim2.new(0.42, 0, 0.17, 0)
	listNo.ZIndex = 6
	listNo.Activated:Connect(function()
		listDialog.Visible = false
	end)

	local current, where = nil, nil
	local function price(): number?
		local digits = priceBox.Text:gsub("[^%d]", "")
		return tonumber(digits)
	end
	local function update()
		local e = current
		if not e then
			return
		end
		for name, wb in whereButtons do
			local free = if name == "Showroom" then e.showroomFree else e.marketFree
			local total = if name == "Showroom" then e.showroomSlots else e.marketSpots
			wb.Text = ("%s  %d/%d free"):format(if name == "Market" then "Marketplace" else "Showroom", math.max(free or 0, 0), total or 0)
			wb.BackgroundColor3 = if name == where then Color3.fromRGB(30, 90, 150) elseif (free or 0) > 0 then Color3.fromRGB(55, 45, 80) else GREY
		end
		local p = price()
		local lines = {}
		if not p or p < e.minPrice then
			table.insert(lines, ("Minimum price %s (value %s)."):format(money(e.minPrice), money(e.value)))
		else
			table.insert(lines, ("You get %s after %g%% tax."):format(money(p - math.floor(p * e.tax)), e.tax * 100))
		end
		if not e.protectFrom then
			table.insert(lines, ("No purchase protection: %s."):format(e.noProtect or "not now"))
		elseif p and p >= e.protectFrom then
			table.insert(lines, ("Buyer gets %d-day theft protection."):format(e.protectDays))
		else
			table.insert(lines, ("%s or more gives the buyer %d-day theft protection."):format(money(e.protectFrom), e.protectDays))
		end
		if (e.storedCash or 0) > 0 then
			table.insert(lines, ("Its %s stored cash goes to the buyer."):format(money(e.storedCash)))
		end
		dInfo.Text = table.concat(lines, "\n")
		local ok = where ~= nil and p ~= nil and p >= e.minPrice
		listYes.BackgroundColor3 = if ok then Color3.fromRGB(30, 90, 150) else GREY
		listYes.AutoButtonColor = ok
	end
	for name, wb in whereButtons do
		wb.Activated:Connect(function()
			local free = if name == "Showroom" then current.showroomFree else current.marketFree
			if (free or 0) > 0 then
				where = name
				update()
			end
		end)
	end
	priceBox:GetPropertyChangedSignal("Text"):Connect(update)
	listYes.Activated:Connect(function()
		local p = price()
		if current and where and p and p >= current.minPrice then
			Remotes.ListCar:FireServer(current.uuid, where, p)
			listDialog.Visible = false
		end
	end)
	openListDialog = function(entry)
		current = entry
		where = if (entry.marketFree or 0) > 0 then "Market" elseif (entry.showroomFree or 0) > 0 then "Showroom" else nil
		local car = CarCatalog[entry.carId]
		dTitle.Text = ("List %s"):format(car and car.Name or "car")
		priceBox.Text = tostring(entry.value or entry.minPrice)
		update()
		confirm.Visible = false
		listDialog.Visible = true
	end

	toast = Instance.new("TextLabel")
	toast.Name = "Toast"
	toast.AnchorPoint = Vector2.new(0.5, 0)
	toast.Position = UDim2.new(0.5, 0, 0, 12)
	toast.Size = UDim2.fromOffset(420, 40)
	toast.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	toast.BackgroundTransparency = 0.2
	toast.TextColor3 = Color3.new(1, 1, 1)
	toast.TextScaled = true
	toast.Font = Enum.Font.GothamBold
	toast.Visible = false
	toast.Parent = gui
	Instance.new("UICorner", toast).CornerRadius = UDim.new(0, 8)
	local toastMax = Instance.new("UISizeConstraint")
	toastMax.MaxSize = Vector2.new(420, 40)
	toastMax.Parent = toast

	gui.Parent = player:WaitForChild("PlayerGui")

	-- Short screens (phones in landscape): smaller title, rows and Close so 3+ cars fit in the list.
	local function fit()
		local compact = gui.AbsoluteSize.Y < 500
		rowHeight = if compact then 46 else 60
		local top, closeH = if compact then 34 else 56, if compact then 38 else 52
		panel.Size = UDim2.fromScale(0.9, if compact then 0.94 else 0.8)
		title.Size = UDim2.new(1, -20, 0, if compact then 26 else 40)
		title.Position = UDim2.fromOffset(10, if compact then 4 else 8)
		list.Position = UDim2.fromOffset(10, top)
		list.Size = UDim2.new(1, -20, 1, -(top + closeH + 18))
		closeButton.Size = UDim2.new(1, -20, 0, closeH)
		closeButton.Position = UDim2.new(0, 10, 1, -(closeH + 10))
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
end

-- Only your own dealership's garage and contract prompts are usable; the server marks each with its owner.
local function watchPrompt(prompt: Instance)
	if not prompt:IsA("ProximityPrompt") or (prompt.Name ~= "GaragePrompt" and prompt.Name ~= "ContractPrompt") then
		return
	end
	local function refresh()
		prompt.Enabled = prompt:GetAttribute("OwnerUserId") == player.UserId
	end
	prompt:GetAttributeChangedSignal("OwnerUserId"):Connect(refresh)
	refresh()
end

function GarageController.Start()
	build()
	Remotes.OpenGarage.OnClientEvent:Connect(open)
	task.spawn(function() -- stolen-hold countdowns on the Sell buttons
		while true do
			task.wait(1)
			for _, hold in holds do
				local left = math.ceil(hold.endsAt - os.clock())
				if left > 0 then
					hold.button.Text = ("Sell in %d:%02d"):format(left // 60, left % 60)
				elseif hold.button.BackgroundColor3 ~= SELL_COLOR then
					hold.button.Text = "Sell " .. money(hold.price)
					hold.button.BackgroundColor3 = SELL_COLOR
					hold.button.AutoButtonColor = true
				end
			end
		end
	end)
	Remotes.Notify.OnClientEvent:Connect(showToast)
	local folder = workspace:WaitForChild("Dealerships", 30)
	if folder then
		folder.DescendantAdded:Connect(watchPrompt) -- streamed in later
		for _, d in folder:GetDescendants() do
			watchPrompt(d)
		end
	end
end

return GarageController
