-- Studio playtests only: the dev panel's server side (client/Controllers/DevPanelController).
-- Outside Studio this does nothing, and Remotes doesn't even create the DevCommand remote. Every request is checked
-- again here (IsStudio, rate limit, argument types). Fly / noclip is client-only (the client owns its character).
-- shortcut: Studio-only, upgrade to a live admin whitelist (UserId list checked here) if testers need it in live servers.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local DevPanelService = {}

local RARITIES = { Stock = true, Street = true, Sport = true, Super = true, Hyper = true }

function DevPanelService.Init()
	if not RunService:IsStudio() then
		return
	end
	local Config = require(ReplicatedStorage.Shared.Config)
	local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
	local Remotes = require(ReplicatedStorage.Shared.Remotes)
	local RateLimit = require(ServerScriptService.Util.RateLimit)
	local CarSpawnService = require(script.Parent.CarSpawnService)
	local DataService = require(script.Parent.DataService)
	local DealershipService = require(script.Parent.DealershipService)
	local LightingService = require(script.Parent.LightingService)
	local StealService = require(script.Parent.StealService)
	local VehicleService = require(script.Parent.VehicleService)

	local function notify(player: Player, text: string)
		Remotes.Notify:FireClient(player, "[DEV] " .. text)
	end

	local function rootOf(player: Player): BasePart?
		return player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	end

	local function myHotCar(player: Player): Model?
		for _, m in workspace.Cars:GetChildren() do
			if m:GetAttribute("State") == "Hot" and m:GetAttribute("OwnerUserId") == player.UserId then
				return m
			end
		end
		return nil
	end

	local function nearestSpawn(player: Player, needCountdown: boolean): CarSpawnService.Spawn?
		local root = rootOf(player)
		local best, bestDist = nil, math.huge
		for _, spawn in CarSpawnService.GetSpawns() do
			local p = spawn.model.PrimaryPart
			if p and root and (not needCountdown or spawn.countdownEnd) then
				local d = (p.Position - root.Position).Magnitude
				if d < bestDist then
					best, bestDist = spawn, d
				end
			end
		end
		return best
	end

	-- Gets out of any seat first, so the car isn't dragged along by the seat weld.
	local function teleport(player: Player, cframe: CFrame)
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		local root = rootOf(player)
		if not humanoid or not root then
			return
		end
		local seat = humanoid.SeatPart
		local weld = seat and seat:FindFirstChild("SeatWeld")
		if weld then
			weld:Destroy()
		end
		humanoid.Sit = false
		pcall(player.RequestStreamAroundAsync, player, cframe.Position)
		player.Character:PivotTo(cframe)
	end

	local commands: { [string]: (Player, any) -> () } = {}

	commands.GiveCar = function(player, carId)
		if typeof(carId) ~= "string" or not CarCatalog[carId] then
			return
		end
		if not DealershipService.GarageHasRoom(player) then
			notify(player, "Your garage is full.")
			return
		end
		if DataService.AddCar(player, carId, false) then
			notify(player, CarCatalog[carId].Name .. " added to your garage.")
		end
	end

	-- arg: a CarCatalog id, a rarity name, or "Random".
	commands.Spawn = function(player, choice)
		if typeof(choice) ~= "string" then
			return
		end
		local carId
		if CarCatalog[choice] then
			carId = choice
		elseif RARITIES[choice] then
			local ok, id = pcall(CarSpawnService.RandomCar, choice)
			carId = ok and id or nil
			if not carId then
				notify(player, "No car of rarity " .. choice .. " in the catalog.")
				return
			end
		elseif choice ~= "Random" then
			return
		end
		local root = rootOf(player)
		if not root then
			return
		end
		local best, bestDist = nil, math.huge
		for _, point in CarSpawnService.FreePoints() do
			local d = (point.Position - root.Position).Magnitude
			if d < bestDist then
				best, bestDist = point, d
			end
		end
		if not best then
			notify(player, "No free spawn point.")
			return
		end
		local spawn = CarSpawnService.SpawnNow(carId, best)
		if spawn then
			notify(player, ("Spawned %s %d studs away."):format(CarCatalog[spawn.carId].Name, bestDist))
		end
	end

	-- arg: { kind = "MyPlot" | "Plot" | "Spawn" | "Player", value = plot id / UserId }
	commands.Teleport = function(player, target)
		if typeof(target) ~= "table" or typeof(target.kind) ~= "string" then
			return
		end
		local kind, value = target.kind, target.value
		if kind == "MyPlot" or kind == "Plot" then
			local id = if kind == "MyPlot" then player:GetAttribute("PlotId") else value
			local spawnPart = (typeof(id) == "number" or typeof(id) == "string") and DealershipService.GetPlotSpawn(id)
			if not spawnPart then
				notify(player, "No such plot.")
				return
			end
			teleport(player, spawnPart.CFrame + Vector3.new(0, 3, 0))
		elseif kind == "Spawn" then
			local spawn = nearestSpawn(player, false)
			local p = spawn and spawn.model.PrimaryPart
			if not p then
				notify(player, "No active spawn car.")
				return
			end
			local at = p.Position + p.CFrame.RightVector * 8 + Vector3.new(0, 2, 0)
			teleport(player, CFrame.lookAt(at, Vector3.new(p.Position.X, at.Y, p.Position.Z)))
		elseif kind == "Player" then
			local other = typeof(value) == "number" and Players:GetPlayerByUserId(value)
			local root = other and other ~= player and rootOf(other)
			if not root then
				notify(player, "That player isn't here.")
				return
			end
			teleport(player, root.CFrame * CFrame.new(4, 0, 4))
		end
	end

	commands.AddCash = function(player)
		DataService.AddCash(player, Config.Studio.TestCashAmount)
	end

	commands.SetCash = function(player, amount)
		local data = DataService.GetData(player)
		if data and typeof(amount) == "number" and amount == math.floor(amount) and amount >= 0 and amount < 1e12 then
			DataService.AddCash(player, amount - data.Cash)
		end
	end

	commands.SkipStore = function(player)
		local car = myHotCar(player)
		if not car then
			notify(player, "You have no stolen car.")
			return
		end
		car:SetAttribute("StolenAt", workspace:GetServerTimeNow() - Config.Steal.DealershipLockTime - 1)
		notify(player, "Store wait done: drive it into your garage.")
	end

	commands.SkipCountdown = function(player)
		local spawn = nearestSpawn(player, true)
		if not spawn then
			notify(player, "No spawn countdown running.")
			return
		end
		spawn.countdownEnd = os.clock() -- CarSpawnService resolves it on its next update
		notify(player, "Countdown ended.")
	end

	commands.SkipAbandon = function(player)
		local car = myHotCar(player)
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if car and humanoid and humanoid.SeatPart and humanoid.SeatPart:IsDescendantOf(car) then
			notify(player, "Get out of the stolen car first.")
		elseif StealService.ExpireAbandon(player) > 0 then
			notify(player, "Abandon timer ended.")
		else
			notify(player, "You have no stolen car.")
		end
	end

	commands.Time = function(player, which)
		if which == "Day" or which == "Night" then
			LightingService.SetClock(if which == "Day" then 12 else 22)
		elseif which == "Rain" or which == "Dry" or which == "AutoRain" then
			LightingService.SetRain(if which == "AutoRain" then nil else which == "Rain")
		end
	end

	-- Purchase protection needs the seller to have owned the car ProtectionMinOwnedHours: this makes it so.
	commands.AgeCars = function(player)
		local data = DataService.GetData(player)
		if not data then
			return
		end
		local n = 0
		for _, record in data.Cars do
			record.AcquiredAt = (record.AcquiredAt or os.time()) - 25 * 3600
			n += 1
		end
		notify(player, ("%d cars aged 25 h."):format(n))
	end

	-- Daily challenges and Profile stats (SORA step C).
	local ProgressService = require(script.Parent.ProgressService)
	commands.DailyNew = function(player)
		if ProgressService.EnsureSet(player, true) then
			ProgressService.Send(player)
			notify(player, "New daily set.")
		end
	end
	commands.DailyDone = function(player, slot)
		if typeof(slot) == "number" and ProgressService.CompleteSlot(player, slot) then
			ProgressService.Send(player)
		else
			notify(player, "That slot is done already.")
		end
	end
	commands.DailyAge = function(player)
		local data = DataService.GetData(player)
		if data then
			data.Daily.GivenAt -= Config.Daily.Length
			notify(player, "Daily set aged 24 h: a new one comes within a second.")
		end
	end
	commands.ResetStats = function(player)
		local data = DataService.GetData(player)
		if data then
			for key, v in data.Stats do
				data.Stats[key] = if typeof(v) == "number" then 0 else ""
			end
			ProgressService.Send(player)
			notify(player, "Stats reset.")
		end
	end

	commands.HitLog = function(player)
		require(script.Parent.ChaseService).PrintHitLog()
		notify(player, "Hit log printed to the output.")
	end

	commands.Reset = function(player)
		VehicleService.Despawn(VehicleService.GetActiveCar(player)) -- its record is about to vanish
		if DataService.ResetData(player) then
			notify(player, "Data reset to a fresh player.")
		end
	end

	Remotes.DevCommand.OnServerEvent:Connect(function(player, action, arg)
		if not RunService:IsStudio() or typeof(action) ~= "string" or not commands[action] then
			return
		end
		if not RateLimit.Allow(player, "DevCommand", 0.3) then
			return
		end
		commands[action](player, arg)
	end)
end

return DevPanelService
