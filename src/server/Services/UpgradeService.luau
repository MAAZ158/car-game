-- Dealership upgrades bought from SORA (PHASE9_PLAN.md §2, §3, §6): garage size, displays (step B) and floors (step C,
-- built by FloorService), staff (step D, StaffService) and the customization shop (step E, ShopService). Prices are
-- Config.Upgrades placeholders. Only the next step of each
-- upgrade can be bought; the price is taken and the level written in one run with no yield, so it's all-or-nothing.
-- Signs on the plot (seen by everyone while the owner is in): "GARAGE · n CARS" on the bay header, and a lock on
-- floor-1 display pads not bought yet.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local PadService = require(script.Parent.PadService)
local ShowroomService = require(script.Parent.ShowroomService)
local FloorService = require(script.Parent.FloorService)
local StaffService = require(script.Parent.StaffService)
local ShopService = require(script.Parent.ShopService)

local u = Config.Upgrades
local UpgradeService = {}
local signs: { [Player]: { Instance } } = {} -- the SurfaceGuis on each owner's plot (removed when they leave)

-- Upgrades that can be bought (any other key shows "Coming soon").
local BUILT = { Garage = true, Display = true, Floor = true, Staff = true, Shop = true }

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

-- The next step of one upgrade: { price, label } or nil (maxed), plus why it can't be bought now (or nil).
local function nextStep(data, key: string): ({ price: number, label: string }?, string?)
	local up = data.Dealership.Upgrades
	if key == "Garage" then
		local size = u.Garage.Sizes[up.Garage + 2]
		return if size then { price = u.Garage.Prices[up.Garage + 1], label = ("Garage %d cars"):format(size) } else nil, nil
	elseif key == "Display" then
		local n = up.Displays + 1
		if n > #u.DisplayPrices then
			return nil, nil
		end
		local step = { price = u.DisplayPrices[n], label = ("Display %d"):format(n) }
		return step, if n > up.Floors * u.DisplaysPerFloor then ("Build floor %d first"):format(up.Floors + 1) else nil
	elseif key == "Floor" then
		local n = up.Floors + 1
		if n > u.MaxFloors then
			return nil, nil
		end
		return { price = u.FloorPrices[n], label = ("Floor %d"):format(n) },
			if up.Displays < up.Floors * u.DisplaysPerFloor then ("Fill floor %d's displays first"):format(up.Floors) else nil
	elseif key == "Staff" then
		return if up.Staff then nil else { price = u.StaffPrice, label = "Hire staff" }, nil
	elseif key == "Shop" then
		return if up.Shop then nil else { price = u.ShopPrice, label = "Customization shop" }, nil
	end
	return nil, "unknown"
end

-- The Upgrades tab rows (sent with PadGarage).
function UpgradeService.Info(player: Player): { [string]: any }?
	local data = DataService.GetData(player)
	if not data then
		return nil
	end
	local up = data.Dealership.Upgrades
	local rows = {}
	for _, key in { "Garage", "Display", "Floor", "Staff", "Shop" } do
		local step, why = nextStep(data, key)
		table.insert(rows, { key = key, price = step and step.price, label = step and step.label,
			why = if not BUILT[key] then "Coming soon" else why, maxed = step == nil })
	end
	local stored = 0
	for _ in data.Cars do
		stored += 1
	end
	return { rows = rows, garageSize = data.Dealership.GarageSize, garageMax = u.Garage.Sizes[#u.Garage.Sizes],
		cars = stored, displays = up.Displays, displaysMax = #u.DisplayPrices, floors = up.Floors,
		floorsMax = u.MaxFloors, staff = up.Staff, shop = up.Shop, showroom = data.Dealership.Showroom }
end

-- The garage header sign and the locked display pads on every built floor (rebuilt on every change).
function UpgradeService.Signs(player: Player)
	for _, gui in signs[player] or {} do
		gui:Destroy()
	end
	local made = {}
	signs[player] = made
	local data = DataService.GetData(player)
	local clear = data == nil
	local _, shell = DealershipService.GetPlotBase(player)
	local kit = shell ~= nil and shell:GetAttribute("Style") ~= nil -- a new dealership (DealershipKit)
	local header = DealershipService.GetPlotPart(player, "GarageHeader")
	if header then
		local gui = Instance.new("SurfaceGui")
		gui.Name = "GarageSign"
		gui.Face = Enum.NormalId.Front -- the bay header's road side (-Z)
		gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud -- the default squeezes 800 x 600 onto the plate
		gui.PixelsPerStud = 40
		gui.LightInfluence = if kit then 1 else 0 -- new: no glow
		local t = Instance.new("TextLabel")
		t.Name = "Text"
		t.Size = UDim2.fromScale(1, 1)
		t.BackgroundTransparency = 1
		t.TextScaled = true
		t.Font = Enum.Font.GothamBlack
		t.TextColor3 = if kit then Color3.fromRGB(236, 218, 186) else Color3.fromRGB(10, 20, 40)
		t.Text = if clear or not data then "" else ("GARAGE · %d CARS"):format(data.Dealership.GarageSize)
		t.Parent = gui
		gui.Parent = header
		table.insert(made, gui)
	end
	for i = 1, (if data then data.Dealership.Upgrades.Floors else 1) * u.DisplaysPerFloor do
		local pad = DealershipService.GetPlotPart(player, "DisplayPad" .. i)
		if pad then
			local gui = Instance.new("SurfaceGui")
			gui.Name = "LockSign"
			gui.Face = Enum.NormalId.Top
			gui.PixelsPerStud = 20
			gui.LightInfluence = 0
			local t = Instance.new("TextLabel")
			t.Name = "Text"
			t.Size = UDim2.fromScale(1, 1)
			t.BackgroundTransparency = 1
			t.TextScaled = true
			t.Font = Enum.Font.GothamBold
			t.TextColor3 = Color3.fromRGB(200, 200, 220)
			t.TextTransparency = 0.2
			t.Rotation = 180 -- read from the showroom's open back
			local locked = not clear and data and i > data.Dealership.DisplaySlots
			t.Text = if locked then ("🔒\nDisplay %d"):format(i) else ""
			if kit then -- a small plate on the platform, gone once the display is bought
				gui.SizingMode, gui.PixelsPerStud, gui.LightInfluence = Enum.SurfaceGuiSizingMode.PixelsPerStud, 40, 0.5
				t.Text = if locked then ("🔒 Locked\nDisplay %d"):format(i) else ""
				t.TextColor3, t.TextTransparency, t.Rotation = Color3.fromRGB(236, 218, 186), 0, 0
				pad.Transparency = if locked then 0 else 1
			end
			t.Parent = gui
			gui.Parent = pad
			table.insert(made, gui)
		end
	end
end

local function onBuyUpgrade(player: Player, key: unknown)
	if not RateLimit.Allow(player, "BuyUpgrade", u.Cooldown) or typeof(key) ~= "string" then
		return
	end
	local data = DataService.GetData(player)
	if not data then
		return
	end
	local function result(ok: boolean, text: string)
		Remotes.Notify:FireClient(player, text, if ok then "upgrade" else nil)
		PadService.SendGarage(player)
	end
	if not PadService.Allowed(player) then
		return result(false, "Not during a chase or a Hot contract.")
	end
	local step, why = nextStep(data, key)
	if why == "unknown" then
		return
	elseif not BUILT[key] then
		return result(false, "Coming soon!")
	elseif not step then
		return result(false, "Already at the max.")
	elseif why then
		return result(false, why .. ".")
	elseif data.Cash < step.price then
		return result(false, ("You need %s for %s."):format(money(step.price), step.label))
	end
	-- No yield from here: the money and the level change together.
	if not DataService.AddCash(player, -step.price) then
		return result(false, "Purchase failed.")
	end
	local up = data.Dealership.Upgrades
	if key == "Garage" then
		up.Garage += 1
	elseif key == "Display" then
		up.Displays += 1
	elseif key == "Floor" then
		up.Floors += 1
	elseif key == "Staff" then
		up.Staff = true
	elseif key == "Shop" then
		up.Shop = true
	end
	DataService.Derive(data)
	FloorService.Build(player)
	StaffService.Build(player)
	ShopService.Build(player)
	UpgradeService.Signs(player)
	ShowroomService.Render(player)
	result(true, ("Bought %s for %s!"):format(step.label, money(step.price)))
end

function UpgradeService.Init()
	Remotes.BuyUpgrade.OnServerEvent:Connect(onBuyUpgrade)
	PadService.DealerInfo = UpgradeService.Info
	Players.PlayerRemoving:Connect(function(player)
		for _, gui in signs[player] or {} do -- the plot is freed; the next owner gets their own signs
			gui:Destroy()
		end
		signs[player] = nil
	end)
end

function UpgradeService.Start()
	local done: { [Player]: boolean } = setmetatable({}, { __mode = "k" }) :: any
	while true do
		for _, p in Players:GetPlayers() do
			if not done[p] and DataService.GetData(p) and DealershipService.GetPlotPart(p, "GarageHeader") then
				done[p] = true
				FloorService.Build(p) -- bought floors, before the signs and display cars that use their pads
				StaffService.Build(p)
				ShopService.Build(p)
				UpgradeService.Signs(p)
				ShowroomService.Render(p)
			end
		end
		task.wait(1)
	end
end

return UpgradeService
