-- Garage menu (opened by the server when you use your garage terminal) with Sell buttons and a confirm step,
-- List... / Unlist buttons and the listing dialog (Phase 7), Notify toasts, and hiding the garage prompts of
-- dealerships that aren't yours.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local ListDialog = require(script.Parent.Parent.ListDialog)
local Menus = require(script.Parent.Parent.Menus)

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
	Menus.Close("Garage")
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
				elseif entry.shown then ("  - ON DISPLAY %d"):format(entry.shown) elseif entry.out then "  - OUT" else ""
			local left = entry.protectedLeft or 0 -- purchase protection (Phase 7)
			if left > 0 then
				tag ..= if left >= 86400 then ("  🛡️ %dd %dh left"):format(left // 86400, left % 86400 // 3600)
					else ("  🛡️ %dh %dm left"):format(left // 3600, left % 3600 // 60)
			end
			-- Second line: car earnings stored in it and the drive that collects them.
			local b = textButton(row, ("%s  (%s)%s\n%s stored · drive %s studs"):format(car.Name, money(car.BaseValue), tag,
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
	Menus.Open("Garage", close)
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

	local openFn
	listDialog, openFn = ListDialog.new(panel, function(uuid, where, price)
		Remotes.ListCar:FireServer(uuid, where, price)
	end)
	openListDialog = function(entry)
		confirm.Visible = false
		openFn(entry)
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

-- Only your own dealership's prompts are usable; the server marks each with its owner. Store and Customize also wait
-- for "Ready": your car is parked in the garage.
local OWNER_PROMPTS = { GaragePrompt = true, ContractPrompt = true, StorePrompt = true, CustomizePrompt = true }
local function watchPrompt(prompt: Instance)
	if not prompt:IsA("ProximityPrompt") or not OWNER_PROMPTS[prompt.Name] then
		return
	end
	local atCar = prompt.Name == "StorePrompt" or prompt.Name == "CustomizePrompt"
	local function refresh()
		prompt.Enabled = prompt:GetAttribute("OwnerUserId") == player.UserId and prompt:GetAttribute("Ready") ~= false
			and not (atCar and player:GetAttribute("Painting"))
	end
	if atCar then -- they sit right behind the open paint panel: a tap on a colour could store the car
		player:GetAttributeChangedSignal("Painting"):Connect(refresh)
	end
	prompt:GetAttributeChangedSignal("OwnerUserId"):Connect(refresh)
	prompt:GetAttributeChangedSignal("Ready"):Connect(refresh)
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
