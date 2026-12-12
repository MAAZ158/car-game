-- The "List a car" dialog (Phase 7): where (showroom / marketplace, with free spots), price (minimum shown), what you
-- get after tax, and whether the buyer gets purchase protection at that price. Used by the garage menu and SORA's
-- My Dealership app. entry: a garage row (DealershipService.GarageRows). The server checks everything again.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)

local ListDialog = {}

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

-- Builds the dialog over parent (hidden). onList(uuid, where, price) sends the request. Returns the frame and open(entry).
function ListDialog.new(parent: GuiObject, onList: (string, string, number) -> ()): (Frame, (any) -> ())
	local listDialog = Instance.new("Frame")
	listDialog.Name = "ListDialog"
	listDialog.Size = UDim2.fromScale(1, 1)
	listDialog.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	listDialog.BackgroundTransparency = 0
	listDialog.ZIndex = 5
	listDialog.Visible = false
	listDialog.Parent = parent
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
			onList(current.uuid, where, p)
			listDialog.Visible = false
		end
	end)
	for _, t in listDialog:GetDescendants() do -- big screens: TextScaled would grow without limit
		if t:IsA("TextLabel") or t:IsA("TextButton") or t:IsA("TextBox") then
			local c = Instance.new("UITextSizeConstraint")
			c.MaxTextSize = 26
			c.Parent = t
		end
	end
	local function open(entry)
		current = entry
		where = if (entry.marketFree or 0) > 0 then "Market" elseif (entry.showroomFree or 0) > 0 then "Showroom" else nil
		local car = CarCatalog[entry.carId]
		dTitle.Text = ("List %s"):format(car and car.Name or "car")
		priceBox.Text = tostring(entry.value or entry.minPrice)
		update()
		listDialog.Visible = true
	end
	return listDialog, open
end

return ListDialog
