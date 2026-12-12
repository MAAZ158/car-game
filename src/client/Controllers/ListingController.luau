-- Listed cars (Phase 7): the confirm panel a car's Buy prompt opens (details, protected or why not, stored cash, a
-- warning if you can't afford it or your garage is full), and "Unlist" on your own listed cars' prompts.
-- The server checks everything again when you press Buy.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Menus = require(script.Parent.Parent.Menus)

local player = Players.LocalPlayer
local ListingController = {}

local panel: Frame
local offer: any = nil

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function button(parent, name, text, color, x)
	local b = Instance.new("TextButton")
	b.Name = name
	b.Position = UDim2.fromScale(x, 0.78)
	b.Size = UDim2.fromScale(0.42, 0.17)
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	local pad = Instance.new("UIPadding")
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
	pad.Parent = b
	return b
end

local function hide()
	Menus.Close("Buy")
	panel.Visible, offer = false, nil
end

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "Listing"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 7
	panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.fromScale(0.5, 0.5)
	panel.Size = UDim2.fromScale(0.85, 0.7)
	panel.BackgroundColor3 = Color3.fromRGB(20, 12, 32)
	panel.Visible = false
	panel.Parent = gui
	Instance.new("UICorner", panel).CornerRadius = UDim.new(0, 12)
	local max = Instance.new("UISizeConstraint")
	max.MaxSize = Vector2.new(400, 320)
	max.Parent = panel
	local function label(name, y, h, color, font)
		local l = Instance.new("TextLabel")
		l.Name = name
		l.BackgroundTransparency = 1
		l.Position = UDim2.fromScale(0.05, y)
		l.Size = UDim2.fromScale(0.9, h)
		l.TextScaled = true
		l.TextWrapped = true
		l.Font = font or Enum.Font.GothamBold
		l.TextColor3 = color
		l.Parent = panel
		return l
	end
	label("Title", 0.04, 0.13, Color3.new(1, 1, 1))
	label("Price", 0.18, 0.14, Color3.fromRGB(120, 255, 140))
	label("Details", 0.33, 0.25, Color3.fromRGB(210, 210, 225), Enum.Font.Gotham)
	label("Warn", 0.6, 0.13, Color3.fromRGB(255, 120, 120))
	local yes = button(panel, "Yes", "Buy", Color3.fromRGB(30, 120, 70), 0.05)
	local no = button(panel, "No", "Cancel", Color3.fromRGB(90, 40, 60), 0.53)
	yes.Activated:Connect(function()
		if offer and offer.yours then
			Remotes.UnlistCar:FireServer(offer.uuid)
		elseif offer and not offer.warn then
			Remotes.BuyListedCar:FireServer(offer.id, offer.price)
		end
		hide()
	end)
	no.Activated:Connect(hide)
	gui.Parent = player:WaitForChild("PlayerGui")
end

local function show(o)
	offer = o
	panel.Title.Text = ("%s · %s"):format(o.name, o.rarity or "")
	panel.Price.Text = money(o.price)
	local lines = { ("Seller: %s · value %s"):format(o.seller, money(o.value)) }
	if not o.yours then
		table.insert(lines, o.protection or "")
	end
	if o.storedCash > 0 then
		table.insert(lines, ("+%s stored cash comes with it."):format(money(o.storedCash)))
	end
	panel.Details.Text = table.concat(lines, "\n")
	panel.Warn.Text = if o.yours then "This is your car. Unlist it?" else o.warn or ""
	panel.Warn.TextColor3 = if o.yours then Color3.new(1, 1, 1) else Color3.fromRGB(255, 120, 120)
	panel.Yes.Text = if o.yours then "Unlist" elseif o.warn then "Can't buy" else "Buy " .. money(o.price)
	panel.Yes.BackgroundColor3 = if o.yours then Color3.fromRGB(170, 100, 30)
		elseif o.warn then Color3.fromRGB(70, 70, 80) else Color3.fromRGB(30, 120, 70)
	Menus.Open("Buy", hide)
	panel.Visible = true
end

-- Your own listed car's prompt says Unlist (the server sends you the unlist confirm instead of the buy one).
local function watch(prompt: Instance)
	if prompt:IsA("ProximityPrompt") and prompt.Name == "BuyPrompt" then
		local model = prompt -- the listing model is the Listings folder's child (car models nest models inside)
		while model.Parent and model.Parent ~= workspace.Listings do
			model = model.Parent
		end
		if model:GetAttribute("SellerUserId") == player.UserId then
			prompt.ActionText = "Unlist"
		end
	end
end

function ListingController.Start()
	build()
	Remotes.ListingOffer.OnClientEvent:Connect(show)
	local folder = workspace:WaitForChild("Listings", 30)
	if folder then
		folder.DescendantAdded:Connect(watch)
		for _, d in folder:GetDescendants() do
			watch(d)
		end
	end
end

return ListingController
