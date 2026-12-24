-- Showroom displays (PHASE9_PLAN.md §3): any car stored in your garage can stand on one of your bought displays to
-- show it off. A shown car is locked (owner, answer 1): no spawn, instant sell, contract or marketplace listing until
-- it's taken off its display, and it can't be stolen (an anchored copy with the Listed attribute, no Steal prompt).
-- "For sale" is the Phase 7 showroom listing on that display (ListingService); it ends when the owner leaves, while
-- the layout (data Dealership.Showroom, display -> uuid) is kept. The models exist only while the owner is in the
-- server. Displays 1-4 are floor 1's DisplaySpot1..4 (BuildDealerships); floors 2-4 come in step C.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)
local PadService = require(script.Parent.PadService)

local ShowroomService = {}

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

-- Set by ListingService: the car uuid and price of this display's for-sale listing, or nil (its own model replaces ours).
ShowroomService.IsListed = nil :: ((player: Player, slot: number) -> (string?, number?))?

local models: { [Player]: { [number]: Model } } = {}
local folder: Folder

local function notify(player: Player, text: string)
	Remotes.Notify:FireClient(player, text)
end

-- The marker a display's car stands on, or nil if that display isn't built.
function ShowroomService.Marker(player: Player, slot: number): BasePart?
	return DealershipService.GetPlotPart(player, "DisplaySpot" .. slot)
end

local function board(model: Model, record)
	local car = CarCatalog[record.ModelId]
	local gui = Instance.new("BillboardGui")
	gui.Name = "ShowBoard"
	gui.Size = UDim2.fromScale(9, 2.2) -- studs
	gui.StudsOffsetWorldSpace = Vector3.new(0, 6, 0)
	gui.MaxDistance = 70
	gui.AlwaysOnTop = true -- the showroom glass (half see-through) hides it otherwise
	gui.LightInfluence = 0
	gui.Adornee = model.PrimaryPart
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundColor3 = Color3.fromRGB(20, 16, 36)
	t.BackgroundTransparency = 0.25
	t.TextScaled = true
	t.RichText = true
	t.Font = Enum.Font.GothamBold
	t.TextColor3 = Color3.new(1, 1, 1)
	t.Text = ("%s · %s\n<font color=\"#aab0c8\">On show</font>"):format(car and car.Name or "Car", money(record.BaseValue))
	t.Parent = gui
	Instance.new("UICorner", t)
	gui.Parent = model
end

-- Builds / removes the display copies so they match the saved layout (skipping displays with a listing). Cheap to
-- call often: a display whose car didn't change is left alone.
function ShowroomService.Render(player: Player)
	local data = DataService.GetData(player)
	if not data or not player.Parent then
		return
	end
	DataService.Derive(data) -- drops entries for cars that are gone (sold, taken)
	local mine = models[player] or {}
	models[player] = mine
	for slot = 1, math.max(data.Dealership.DisplaySlots, #Config.Upgrades.DisplayPrices) do
		local uuid = data.Dealership.Showroom[tostring(slot)]
		local listed = ShowroomService.IsListed and ShowroomService.IsListed(player, slot)
		local want = if uuid and not listed then uuid else nil
		local have = mine[slot]
		if have and (have:GetAttribute("CarUuid") ~= want or not have.Parent) then
			have:Destroy()
			mine[slot] = nil
		end
		local marker = want and ShowroomService.Marker(player, slot)
		if want and marker and not mine[slot] then
			local record = data.Cars[want]
			local model = VehicleService.BuildDisplay(record.ModelId, marker.CFrame, record.Customization)
			if model then
				model.Name = ("%d_%d"):format(player.UserId, slot)
				model:SetAttribute("CarUuid", want)
				model:SetAttribute("ShowroomOwner", player.UserId)
				model:SetAttribute("Display", slot)
				board(model, record)
				model.Parent = folder
				mine[slot] = model
			end
		end
	end
end

-- The cars on the owner's built displays: { slot, name, value, floor, price (nil unless for sale) } (StaffService).
function ShowroomService.Displayed(player: Player): { { [string]: any } }
	local data = DataService.GetData(player)
	local rows = {}
	for slot = 1, data and data.Dealership.DisplaySlots or 0 do
		local uuid, price
		if ShowroomService.IsListed then
			uuid, price = ShowroomService.IsListed(player, slot)
		end
		uuid = uuid or data.Dealership.Showroom[tostring(slot)]
		local record = uuid and data.Cars[uuid]
		if record and ShowroomService.Marker(player, slot) then
			local car = CarCatalog[record.ModelId]
			table.insert(rows, { slot = slot, name = car and car.Name or "Car", value = record.BaseValue, price = price,
				floor = math.ceil(slot / Config.Upgrades.DisplaysPerFloor) })
		end
	end
	return rows
end

-- Removes a display's copy at once (a listing takes the spot).
function ShowroomService.Hide(player: Player, slot: number)
	local mine = models[player]
	if mine and mine[slot] then
		mine[slot]:Destroy()
		mine[slot] = nil
	end
end

-- Puts a stored car on a free display for a showroom listing (the List dialog from the garage list). Returns the
-- display, or nil with a reason.
function ShowroomService.PlaceForSale(player: Player, uuid: string): (number?, string?)
	local data = DataService.GetData(player)
	if not data then
		return nil, "not loaded"
	end
	local slot = DataService.ShownSlot(data, uuid)
	if slot then
		return slot
	end
	for i = 1, data.Dealership.DisplaySlots do
		if not data.Dealership.Showroom[tostring(i)] and ShowroomService.Marker(player, i) then
			data.Dealership.Showroom[tostring(i)] = uuid
			return i
		end
	end
	return nil, ("Your showroom is full (%d displays)"):format(data.Dealership.DisplaySlots)
end

-- Why this car can't go on a display right now, or nil.
local function whyNot(player: Player, data, uuid: string): string?
	local record = data.Cars[uuid]
	if not record or not CarCatalog[record.ModelId] then
		return "Not your car"
	elseif DataService.ShownSlot(data, uuid) then
		return "Already on a display"
	elseif record.ForSale then
		return "Listed for sale"
	elseif DealershipService.StolenUuids(player)[uuid] then
		return "Stolen"
	end
	local active = VehicleService.GetActiveCar(player)
	if active and active:GetAttribute("CarUuid") == uuid then
		return "Out of the garage: drive it home first"
	end
	return nil
end
ShowroomService.WhyNot = whyNot

-- C->S SetShowroom(slot, uuid?): put a stored car on one of your displays, or take it off (uuid nil).
local function onSetShowroom(player: Player, slot: unknown, uuid: unknown)
	if not RateLimit.Allow(player, "SetShowroom", Config.Upgrades.ShowroomCooldown) then
		return
	end
	local data = DataService.GetData(player)
	if not data or typeof(slot) ~= "number" or slot ~= slot or math.floor(slot) ~= slot
		or slot < 1 or slot > data.Dealership.DisplaySlots or (uuid ~= nil and typeof(uuid) ~= "string") then
		return
	end
	if not PadService.Allowed(player) then
		notify(player, "Not during a chase or a Hot contract.")
		return
	end
	local key = tostring(slot)
	local current = data.Dealership.Showroom[key]
	if current and data.Cars[current] and data.Cars[current].ForSale then
		notify(player, "That car is for sale. Stop the sale first.")
		return
	end
	if uuid == nil then
		data.Dealership.Showroom[key] = nil
		if current and data.Cars[current] then
			local car = CarCatalog[data.Cars[current].ModelId]
			notify(player, ("%s is back in your garage."):format(car and car.Name or "Your car"))
		end
	else
		local why = whyNot(player, data, uuid :: string)
		if why then
			notify(player, ("Can't show it: %s."):format(why))
			return
		end
		data.Dealership.Showroom[key] = uuid
	end
	ShowroomService.Render(player)
	PadService.SendGarage(player)
end

function ShowroomService.Init()
	folder = Instance.new("Folder")
	folder.Name = "Showrooms"
	folder.Parent = workspace
	Remotes.SetShowroom.OnServerEvent:Connect(onSetShowroom)
	Players.PlayerRemoving:Connect(function(player)
		for _, m in models[player] or {} do
			m:Destroy()
		end
		models[player] = nil
	end)
end

function ShowroomService.Start()
	-- Build each player's displays once their data and plot are ready.
	local done: { [Player]: boolean } = setmetatable({}, { __mode = "k" }) :: any
	while true do
		for _, p in Players:GetPlayers() do
			if not done[p] and DataService.GetData(p) and DealershipService.GetPlotPart(p, "DisplaySpot1") then
				done[p] = true
				ShowroomService.Render(p)
			end
		end
		task.wait(1)
	end
end

return ShowroomService
