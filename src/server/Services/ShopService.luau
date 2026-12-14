-- Customization shop (PHASE9_PLAN.md §5, step E). Bought once in SORA (UpgradeService); a small neon garage at the
-- back right of the plot (x 5..50, z 0..40, door facing the road), reached by the lane between the showroom and the
-- garage. Built from code like the floors: only once bought, removed when the owner leaves, rebuilt on rejoin.
-- The owner drives a car in and presses Customize at the kiosk: body paint, rims, underglow, headlights, 16 colours
-- each (Config.Customize.Palette). A colour is bought once per category and then works on all their cars; applying
-- an owned colour (or the default) is free. Colours are bought and applied only here: every request needs the
-- owner's own active car, parked in their own shop, with them by it. The look is saved on the car record
-- (Customization) and shown on every copy of the car (VehicleService). It never changes speed, earnings or value.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarLook = require(ReplicatedStorage.Shared.CarLook)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)
local PadService = require(script.Parent.PadService)

local cfg = Config.Customize
local ShopService = {}

type Built = { plot: Model, model: Model, zone: BasePart }
local built: { [Player]: Built } = {}

local NAMES = { Paint = "body paint", Rims = "rims", Underglow = "underglow", Headlight = "headlights" }
local C = {
	wall = Color3.fromRGB(34, 30, 48),
	trim = Color3.fromRGB(60, 60, 70),
	floor = Color3.fromRGB(26, 26, 34),
	glass = Color3.fromRGB(150, 200, 230),
	pink = Color3.fromRGB(255, 60, 170),
	cyan = Color3.fromRGB(40, 200, 255),
}

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function notify(player: Player, text: string)
	Remotes.Notify:FireClient(player, text)
end

-- Box from plot-local corners (x0,y0,z0)-(x1,y1,z1), like FloorService's.
local function box(parent: Instance, base: CFrame, name: string, x0, y0, z0, x1, y1, z1, color: Color3, material: Enum.Material?, props: { [string]: any }?): BasePart
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
	p.CFrame = base * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props or {} do
		(p :: any)[k] = v
	end
	if p.Material == Enum.Material.Glass then
		p:SetAttribute("SeeThrough", true) -- showroom labels show through it (LabelSightController)
	end
	p.Parent = parent
	return p
end

local DECOR = { CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false }

-- A neon strip: bright at night, dimmed by day (LightingController's NeonSign tag).
local function neon(parent: Instance, base: CFrame, name: string, x0, y0, z0, x1, y1, z1, color: Color3): BasePart
	local p = box(parent, base, name, x0, y0, z0, x1, y1, z1, color, Enum.Material.Neon, DECOR)
	p:SetAttribute("NeonColor", color)
	CollectionService:AddTag(p, "NeonSign")
	return p
end

local function sign(part: BasePart, face: Enum.NormalId, text: string, color: Color3)
	part:SetAttribute("TextColor", color)
	CollectionService:AddTag(part, "NeonSign")
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.PixelsPerStud = 30
	gui.LightInfluence = 0
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.TextScaled = true
	t.Font = Enum.Font.GothamBlack
	t.TextColor3 = color
	t.Text = text
	t.Parent = gui
	gui.Parent = part
end

-- Builds the owner's shop if they bought it and it isn't standing on their current plot.
function ShopService.Build(player: Player)
	local data = DataService.GetData(player)
	local spot1 = DealershipService.GetPlotPart(player, "DisplaySpot1")
	if not data or not spot1 or not data.Dealership.Upgrades.Shop then
		return
	end
	local plot = spot1.Parent :: Model
	local b = built[player]
	if b and b.plot == plot and b.model.Parent then
		return
	end
	ShopService.Clear(player)
	local base = spot1.CFrame * CFrame.new(43, -0.5, 32) -- BuildDealerships' plot frame (y 0 = ground)
	local m = Instance.new("Model")
	m.Name = "CustomShop"
	m:SetAttribute("ShopOwner", player.UserId)

	box(m, base, "ShopFloor", 5, -0.4, -2, 50, 0.05, 40, C.floor)
	box(m, base, "ShopWallL", 5, 0, 0, 6, 14, 40, C.wall)
	box(m, base, "ShopWallR", 49, 0, 0, 50, 14, 40, C.wall)
	box(m, base, "ShopWallBack", 6, 0, 39, 49, 14, 40, C.wall)
	-- Front: the door (x 6..30, 10 tall: it overlaps the lane x 1..18 by 12 studs, a car is 7.5 wide), a glass wall
	-- beside it, a sign band above it.
	box(m, base, "ShopGlass", 30, 0, 0, 49, 14, 1, C.glass, Enum.Material.Glass, { Transparency = 0.5 })
	local band = box(m, base, "ShopSign", 6, 10, 0, 30, 14, 1, C.wall)
	sign(band, Enum.NormalId.Front, "CUSTOMS", C.pink)
	box(m, base, "ShopRoof", 4, 14, -1, 51, 15, 41, C.trim)
	neon(m, base, "ShopRoofTrim", 4, 14, -1.3, 51, 14.4, -1, C.pink)
	neon(m, base, "ShopDoorTrim", 6, 0, -0.1, 6.3, 10, 0, C.cyan)
	neon(m, base, "ShopDoorTrim", 30, 0, -0.1, 30.3, 10, 0, C.cyan)
	neon(m, base, "ShopDoorTrim", 6, 9.7, -0.1, 30.3, 10, 0, C.cyan)
	-- Inside: neon strips along the walls, a ceiling light, the lit pad and the kiosk.
	neon(m, base, "ShopStrip", 6, 7, 1, 6.2, 7.4, 39, C.cyan)
	neon(m, base, "ShopStrip", 48.8, 7, 1, 49, 7.4, 39, C.cyan)
	neon(m, base, "ShopStrip", 6, 7, 38.8, 49, 7.4, 39, C.pink)
	local lamp = neon(m, base, "ShopLamp", 17, 13.6, 14, 25, 14, 26, Color3.fromRGB(255, 240, 230))
	local light = Instance.new("PointLight")
	light.Range = 40
	light.Brightness = 1.5
	light.Enabled = false -- on at night (LightingController)
	light.Parent = lamp
	box(m, base, "ShopPad", 15, 0.05, 11, 27, 0.08, 29, Color3.fromRGB(40, 36, 60), nil, DECOR)
	neon(m, base, "ShopPadEdge", 15, 0.05, 11, 27, 0.12, 11.3, C.pink)
	neon(m, base, "ShopPadEdge", 15, 0.05, 28.7, 27, 0.12, 29, C.pink)
	neon(m, base, "ShopPadEdge", 15, 0.05, 11, 15.3, 0.12, 29, C.pink)
	neon(m, base, "ShopPadEdge", 26.7, 0.05, 11, 27, 0.12, 29, C.pink)
	local kiosk = box(m, base, "ShopKiosk", 31, 0, 18, 32.5, 4.5, 21, C.wall)
	local screen = neon(m, base, "ShopKioskScreen", 30.9, 2.5, 18.3, 31, 4.2, 20.7, C.cyan)
	sign(screen, Enum.NormalId.Left, "🎨", C.cyan)
	local zone = box(m, base, "ShopZone", 6, 0, 1, 49, 14, 39, C.wall, nil,
		{ Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false })

	local at = Instance.new("Attachment")
	at.Name = "PromptAt"
	at.Position = Vector3.new(0, 0.5, 0)
	at.Parent = kiosk
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "CustomizePrompt"
	prompt.ActionText = "Customize"
	prompt.ObjectText = "Customization shop"
	-- Its own key and always shown: with E, Roblox showed only one of it and the car's Drive prompt (same key).
	prompt.KeyboardKeyCode = Enum.KeyCode.C
	prompt.GamepadKeyCode = Enum.KeyCode.DPadRight
	prompt.Exclusivity = Enum.ProximityPromptExclusivity.AlwaysShow
	prompt.MaxActivationDistance = cfg.PromptRange
	prompt.RequiresLineOfSight = false
	prompt.Parent = at
	prompt.Triggered:Connect(function(who)
		ShopService.Open(who, player)
	end)

	m.Parent = plot
	built[player] = { plot = plot, model = m, zone = zone }
end

function ShopService.Clear(player: Player)
	local b = built[player]
	built[player] = nil
	if b then
		b.model:Destroy()
	end
end

-- The player's car they can customize right now: their own active car, not Hot / in a chase / being stolen / on a
-- contract / listed, standing still inside their own shop, with them by it. uuid: the car the client means (nil
-- when opening). Returns car, record, or nil and why.
local function carIn(player: Player, uuid: string?): (Model?, any, string?)
	local data = DataService.GetData(player)
	local b = built[player]
	if not data or not b or not b.model.Parent then
		return nil, nil, "Buy a customization shop in SORA → My Dealership → Upgrades first."
	elseif not PadService.Allowed(player) then
		return nil, nil, "Not during a chase or a Hot contract."
	end
	local car = VehicleService.GetActiveCar(player)
	local primary = car and car.Parent and car.PrimaryPart
	local carUuid = car and car:GetAttribute("CarUuid")
	local record = carUuid and data.Cars[carUuid]
	if not car or not primary or not record or car:GetAttribute("OwnerUserId") ~= player.UserId then
		return nil, nil, "Drive one of your cars into your shop first."
	elseif uuid ~= nil and carUuid ~= uuid then
		return nil, nil, "That car isn't in your shop."
	elseif VehicleService.IsProtected(car) or car:GetAttribute("ContractId") or record.ForSale then
		return nil, nil, "Can't customize this car right now."
	end
	local at = b.zone.CFrame:PointToObjectSpace(primary.Position)
	local half = b.zone.Size / 2
	if math.abs(at.X) > half.X or math.abs(at.Y) > half.Y or math.abs(at.Z) > half.Z then
		return nil, nil, "Drive your car into your shop first."
	elseif primary.AssemblyLinearVelocity.Magnitude > cfg.MaxSpeed then
		return nil, nil, "Stop the car first."
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root or (root.Position - primary.Position).Magnitude > cfg.UseRange then
		return nil, nil, "Stay with your car."
	end
	return car, record, nil
end
ShopService.CarIn = carIn

local function send(player: Player, car: Model, record, open: boolean)
	local data = DataService.GetData(player)
	local car_ = CarCatalog[record.ModelId]
	Remotes.ShopState:FireClient(player, { open = open, uuid = car:GetAttribute("CarUuid"),
		name = car_ and car_.Name or "Car", look = record.Customization, owned = data.Colours, price = cfg.ColourPrice })
end

-- The kiosk's prompt: only the shop's owner, with a car to customize.
function ShopService.Open(who: Player, owner: Player)
	if not RateLimit.Allow(who, "ShopOpen", 1) then
		return
	elseif who ~= owner then
		notify(who, ("This is %s's customization shop."):format(owner.DisplayName))
		return
	end
	local car, record, why = carIn(who, nil)
	if not car then
		notify(who, why :: string)
		return
	end
	send(who, car, record, true)
end

-- C->S BuyColour(uuid, category, index): pays for the colour (once per category) and puts it on the car.
local function onBuy(player: Player, uuid: unknown, category: unknown, index: unknown)
	if not RateLimit.Allow(player, "BuyColour", cfg.BuyCooldown) or typeof(uuid) ~= "string"
		or not CarLook.Valid(category, index) then
		return
	end
	local cat, i = category :: string, index :: number
	local car, record, why = carIn(player, uuid :: string)
	if not car then
		notify(player, why :: string)
		return
	end
	local data = DataService.GetData(player)
	local owned = data.Colours[cat]
	local key = tostring(i)
	if not owned[key] then
		if data.Cash < cfg.ColourPrice then
			notify(player, ("You need %s for this colour."):format(money(cfg.ColourPrice)))
			return
		end
		-- No yield from here: the money and the unlock change together.
		if not DataService.AddCash(player, -cfg.ColourPrice) then
			notify(player, "Purchase failed.")
			return
		end
		owned[key] = true
		notify(player, ("Bought %s %s for %s! It works on all your cars."):format(cfg.Palette[i].Name, NAMES[cat],
			money(cfg.ColourPrice)))
	end
	record.Customization[cat] = i
	VehicleService.ApplyLook(car, record.Customization)
	send(player, car, record, false)
end

-- C->S ApplyLook(uuid, category, index?): puts an owned colour (or the default, index nil) on the car. Free.
local function onApply(player: Player, uuid: unknown, category: unknown, index: unknown)
	if not RateLimit.Allow(player, "ApplyLook", cfg.ApplyCooldown) or typeof(uuid) ~= "string"
		or typeof(category) ~= "string" or not table.find(CarLook.Categories, category)
		or (index ~= nil and not CarLook.Valid(category, index)) then
		return
	end
	local cat, i = category :: string, index :: number?
	local car, record, why = carIn(player, uuid :: string)
	if not car then
		notify(player, why :: string)
		return
	end
	local data = DataService.GetData(player)
	if i and not data.Colours[cat][tostring(i)] then
		notify(player, "Buy this colour first.")
		return
	end
	record.Customization[cat] = i
	VehicleService.ApplyLook(car, record.Customization)
	send(player, car, record, false)
end

function ShopService.Init()
	Remotes.BuyColour.OnServerEvent:Connect(onBuy)
	Remotes.ApplyLook.OnServerEvent:Connect(onApply)
	Players.PlayerRemoving:Connect(ShopService.Clear)
end

return ShopService
