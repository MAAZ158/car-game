-- Car earnings (PHASE6_PLAN.md §B): every owned car stores cash on its record while its owner is in the game, up to a
-- cap. Driving it a set distance pays it all out; the distance is measured here on the server (5 Hz samples, see
-- Config.CarEarnings). While the owner drives a car carrying cash, a bar above it (seen by every player) shows the
-- cash and the drive progress. Getting out, or the car being stolen, resets the drive; the cash stays in the car and
-- goes with it if it's stolen (it's on the record, which moves to the thief on delivery).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarStats = require(ReplicatedStorage.Shared.CarStats)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local DataService = require(script.Parent.DataService)
local DealershipService = require(script.Parent.DealershipService)
local VehicleService = require(script.Parent.VehicleService)

local cfg = Config.CarEarnings
local EarningsService = {}

type Run = { model: Model, uuid: string, dist: number, pos: Vector3, t: number, bar: BillboardGui }
local runs: { [Player]: Run } = {}
EarningsService.Runs = runs -- read by playtest checks
local nextTick: { [Player]: number } = {}
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local function money(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return "$" .. s
end

local function key(record: { [string]: any }): string
	return if record.IsBeginner then "Beginner" else record.Rarity
end

function EarningsService.PerTick(record: { [string]: any }): number
	return cfg.PerTick[key(record)] or cfg.PerTick.Stock
end

function EarningsService.CollectDistance(record: { [string]: any }): number
	return cfg.CollectDistance[key(record)] or cfg.CollectDistance.Stock
end

-- One earning tick for every car of this player, except cars stolen from them (out in the world, Hot): those earn
-- for nobody until they're delivered or returned.
local function tick(player: Player)
	local data = DataService.GetData(player)
	if not data then
		return
	end
	local stolen = DealershipService.StolenUuids(player)
	for uuid, record in data.Cars do
		if not stolen[uuid] then
			local per = EarningsService.PerTick(record)
			local now = record.StoredCash or 0
			record.StoredCash = math.max(now, math.min(now + per, per * cfg.CapTicks))
		end
	end
end

local function makeBar(model: Model): BillboardGui
	local bar = Instance.new("BillboardGui")
	bar.Name = "CollectBar"
	bar.Size = UDim2.fromOffset(170, 44)
	bar.StudsOffset = Vector3.new(0, 7, 0)
	bar.AlwaysOnTop = true
	bar.MaxDistance = cfg.BarDistance
	bar.Adornee = model.PrimaryPart
	local label = Instance.new("TextLabel")
	label.Name = "Cash"
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 0.56)
	label.Font = Enum.Font.GothamBlack
	label.TextScaled = true
	label.TextColor3 = Color3.fromRGB(255, 215, 60)
	label.TextStrokeTransparency = 0.2
	label.Parent = bar
	local back = Instance.new("Frame")
	back.Name = "Back"
	back.Position = UDim2.fromScale(0, 0.64)
	back.Size = UDim2.fromScale(1, 0.36)
	back.BackgroundColor3 = Color3.fromRGB(25, 20, 35)
	back.BorderSizePixel = 0
	back.Parent = bar
	Instance.new("UICorner", back).CornerRadius = UDim.new(0, 6)
	local fill = Instance.new("Frame")
	fill.Name = "Fill"
	fill.Size = UDim2.fromScale(0, 1)
	fill.BackgroundColor3 = Color3.fromRGB(70, 220, 110)
	fill.BorderSizePixel = 0
	fill.Parent = back
	Instance.new("UICorner", fill).CornerRadius = UDim.new(0, 6)
	bar.Parent = model
	return bar
end

local function endRun(player: Player)
	local run = runs[player]
	if run then
		runs[player] = nil
		run.bar:Destroy()
	end
end

-- 5 Hz: earning ticks (each player's own 30 s clock from when their data loaded) and collection drives.
local function step()
	local now = os.clock()
	local exclude: { Instance } = { workspace:FindFirstChild("Cars") :: Instance }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(exclude, p.Character)
		end
	end
	rayParams.FilterDescendantsInstances = exclude

	for _, player in Players:GetPlayers() do
		local data = DataService.GetData(player)
		if not data then
			continue
		end
		local due = nextTick[player]
		if not due then
			nextTick[player] = now + cfg.Tick
		elseif now >= due then
			nextTick[player] = due + cfg.Tick
			tick(player)
		end

		local model = VehicleService.GetActiveCar(player)
		local uuid = model and model:GetAttribute("CarUuid")
		local record = uuid and data.Cars[uuid]
		local primary = model and model.PrimaryPart
		local seat = model and model:FindFirstChildWhichIsA("VehicleSeat", true) :: VehicleSeat?
		local driving = seat ~= nil and seat.Occupant ~= nil and seat.Occupant.Parent == player.Character
		local run = runs[player]
		if run and (run.model ~= model or run.uuid ~= uuid) then
			endRun(player)
			run = nil
		end
		if not model or not record or not primary or not driving or (record.StoredCash or 0) <= 0
			or VehicleService.IsProtected(model) then
			endRun(player) -- out of the car (or stolen): the drive starts over, the cash stays in the car
			continue
		end
		if not run then
			run = { model = model, uuid = uuid, dist = 0, pos = primary.Position, t = now, bar = makeBar(model) }
			runs[player] = run
		else
			local moved = (primary.Position - run.pos).Magnitude
			local car = CarCatalog[record.ModelId]
			local counts = car ~= nil and now > run.t
				and moved / (now - run.t) <= CarStats.TopSpeedStuds(car) * cfg.SpeedFactor -- teleport / speed hack: 0
				and primary.CFrame.UpVector.Y >= cfg.MinUpright
				and workspace:Raycast(primary.Position, Vector3.new(0, -cfg.GroundRay, 0), rayParams) ~= nil
			if counts then
				run.dist += moved
			end
			run.pos, run.t = primary.Position, now
		end
		local need = EarningsService.CollectDistance(record)
		if run.dist >= need then
			local cash = record.StoredCash
			-- No yield between paying and emptying the car.
			if DataService.AddCash(player, cash) then
				record.StoredCash = 0
				local car = CarCatalog[record.ModelId]
				Remotes.Notify:FireClient(player, ("Collected %s from your %s!"):format(money(cash), car and car.Name or "car"))
			end
			endRun(player)
		else
			local text = money(record.StoredCash)
			local label = run.bar:FindFirstChild("Cash") :: TextLabel
			if label.Text ~= text then
				label.Text = text
			end
			local fill = run.bar.Back.Fill :: Frame
			local size = UDim2.fromScale(math.floor(run.dist / need * 100) / 100, 1)
			if fill.Size ~= size then
				fill.Size = size
			end
		end
	end
end

function EarningsService.Init()
	Players.PlayerRemoving:Connect(function(player)
		endRun(player)
		nextTick[player] = nil
	end)
end

function EarningsService.Start()
	while true do
		task.wait(0.2)
		step()
	end
end

return EarningsService
