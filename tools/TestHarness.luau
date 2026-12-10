-- Studio playtest test harness (ServerStorage.Tools.TestHarness), used from eval_server_runtime:
--   local H = require(game.ServerStorage.Tools.TestHarness)
--   H.Pair() / H.TBone() ... then H.Cleanup() at the end of every test.
-- Every car it adds to a player's data is marked TestCar = true and Cleanup removes those records and their models,
-- so the Studio test profiles (Player1/Player2) don't fill up. Requiring it also sweeps leftovers from a test that
-- stopped before its Cleanup. Data only saves when a player leaves, so call Cleanup before ending the playtest.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

assert(RunService:IsStudio() and RunService:IsRunning(), "TestHarness: Studio playtests only")

local Services = ServerScriptService.Services
local CarSpawnService = require(Services.CarSpawnService)
local DataService = require(Services.DataService)
local VehicleService = require(Services.VehicleService)

local H = {}

-- Removes every TestCar record (and its model in the world) from every player in the game. Returns how many.
function H.Cleanup(): number
	local removed = 0
	local cars = workspace:FindFirstChild("Cars")
	for _, player in Players:GetPlayers() do
		local data = DataService.GetData(player)
		for uuid, record in data and data.Cars or {} do
			if record.TestCar then
				for _, model in cars and cars:GetChildren() or {} do
					if model:GetAttribute("CarUuid") == uuid then
						VehicleService.ReleaseActive(model)
						model:Destroy() -- also a Hot (protected) one: it's a test car
					end
				end
				data.Cars[uuid] = nil
				removed += 1
			end
		end
	end
	return removed
end

-- A new TestCar record for the player. Returns its uuid.
function H.GiveCar(player: Player, carId: string): string
	local uuid = assert(DataService.AddCar(player, carId, false), "TestHarness: AddCar failed")
	DataService.GetData(player).Cars[uuid].TestCar = true
	return uuid
end

local function standUp(player: Player)
	local humanoid = player.Character.Humanoid
	if humanoid.SeatPart then
		humanoid.Sit = false
		local weld = humanoid.SeatPart:FindFirstChild("SeatWeld")
		if weld then
			weld:Destroy()
		end
		task.wait(0.3)
	end
end

-- Spawns a new test car for the player at cframe, with the player standing beside it.
function H.Place(player: Player, carId: string, cframe: CFrame): Model
	standUp(player)
	local model = assert(VehicleService.SpawnCar(player, carId, cframe, H.GiveCar(player, carId)), "SpawnCar failed")
	player.Character:PivotTo(model.PrimaryPart.CFrame * CFrame.new(-6, 2, 0))
	return model
end

function H.Seat(player: Player, model: Model)
	VehicleService.SeatDriver(model, player.Character.Humanoid)
end

-- A clear test spot (a free car spawn point).
function H.Spot(): CFrame
	return CarSpawnService.FreePoints()[1].CFrame
end

local function seatBoth(a: Model, b: Model)
	task.wait(0.6)
	H.Seat(Players.Player1, a)
	H.Seat(Players.Player2, b)
	task.wait(2)
end

-- Head-on: Player1's car and Player2's car facing each other, `gap` studs apart (default 140), both seated.
function H.Pair(carA: string?, carB: string?, gap: number?): (Model, Model)
	local base = H.Spot()
	local half = (gap or 140) / 2
	local a = H.Place(Players.Player1, carA or "VantaCoupe", base * CFrame.new(0, 0, -half) * CFrame.Angles(0, math.pi, 0))
	local b = H.Place(Players.Player2, carB or "VantaCoupe", base * CFrame.new(0, 0, half))
	seatBoth(a, b)
	return a, b
end

-- T-bone: Player2's car sideways, Player1's car `dist` studs away aimed at its hull's middle (lateral: offset).
function H.TBone(carA: string?, carB: string?, dist: number?, lateral: number?): (Model, Model)
	local base = H.Spot()
	local b = H.Place(Players.Player2, carB or "VantaCoupe", base * CFrame.Angles(0, -math.pi / 2, 0))
	local h = b.CarHull.Position
	local aim = CFrame.new(h.X, base.Y, h.Z) * base.Rotation * CFrame.new(lateral or 0, 0, -(dist or 70))
	local a = H.Place(Players.Player1, carA or "VantaCoupe", aim * CFrame.Angles(0, math.pi, 0))
	seatBoth(a, b)
	return a, b
end

local swept = H.Cleanup()
if swept > 0 then
	print(("[TestHarness] removed %d test cars left from an earlier test"):format(swept))
end

return H
