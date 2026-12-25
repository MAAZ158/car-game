--!nocheck
-- The city train (scenery): goes back and forth on the inner track and stops at the station. Runs on every player's own device; the shared server
-- clock keeps it at the same place for everybody. Goes into ReplicatedStorage.Railway as a Script with RunContext = Client, next to Train and Line.
local Run, Http = game:GetService("RunService"), game:GetService("HttpService")
local home = script.Parent
local D = Http:JSONDecode(home:WaitForChild("Line").Value)
local SPEED, ACCEL, STOP, TURN = 62, 9, 12, 14 -- studs per second, how fast it speeds up, seconds at the station, seconds at the ends
local CAR, RAIL, FAR = 57.14, 5.18, 1500 -- length of a car, rails above the deck's underside, beyond this distance it is not moved
local BOGIE = 19 -- the wheels sit this far before and behind the middle of a car

local P = {}
for i, p in D.line do
	P[i] = Vector3.new(p[1], p[2], p[3])
end
local MAX = (#P - 1) * 10
local function track(s: number): Vector3 -- on the inner track; a little nearer to the middle on the bend, so the long cars stay clear of the wall
	s = math.clamp(s, 0.5, MAX - 0.5)
	local i = math.clamp(math.floor(s / 10), 0, #P - 2)
	local a, b = P[i + 1], P[i + 2]
	local function dir(k: number): Vector3
		return (P[math.min(k + 1, #P)] - P[math.max(k - 1, 1)]) * Vector3.new(1, 0, 1)
	end
	local f = s / 10 - i
	local d = dir(i + 1).Unit:Lerp(dir(i + 2).Unit, f).Unit
	local on = math.clamp(math.min(s - D.bend[1], D.bend[2] - s) / 60, 0, 1)
	return a:Lerp(b, f) + Vector3.new(-d.Z, 0, d.X) * D.side * (6.43 - 0.83 * on) + Vector3.new(0, RAIL, 0)
end

-- One stretch from stand to stand: speeds up, runs, brakes
local function stretch(from: number, to: number)
	local len = math.abs(to - from)
	local v = math.min(SPEED, math.sqrt(len * ACCEL))
	local ramp = v / ACCEL
	local time = 2 * ramp + (len - v * ramp) / v
	return time, function(t: number): number
		local x
		if t < ramp then
			x = ACCEL * t * t / 2
		elseif t < time - ramp then
			x = v * ramp / 2 + v * (t - ramp)
		else
			x = len - ACCEL * (time - t) ^ 2 / 2
		end
		return from + math.sign(to - from) * x
	end
end
local A, B = CAR * 1.5 + 6, D.last - CAR * 1.5 - 6 -- where the middle of the train stands at both ends
local legs, total = {}, 0
for _, l in { { A, D.stop, STOP, 1 }, { D.stop, B, TURN, 1 }, { B, D.stop, STOP, -1 }, { D.stop, A, TURN, -1 } } do
	local time, where = stretch(l[1], l[2])
	table.insert(legs, { start = total, time = time, where = where, to = l[2], way = l[4] })
	total += time + l[3]
end

local train = home:WaitForChild("Train"):Clone()
local cars, parts, offset = {}, {}, {}
for i = 1, 3 do
	local car = train:WaitForChild("Car" .. i)
	cars[i] = {}
	for _, p in car:GetDescendants() do
		if p:IsA("BasePart") then
			table.insert(cars[i], { part = p, offset = car:GetPivot():ToObjectSpace(p.CFrame) })
		end
	end
end
train.Parent = workspace
local first, last = train.Car1:FindFirstChild("TailLamps"), train.Car3:FindFirstChild("TailLamps")
local turn = CFrame.Angles(0, math.pi, 0)
local way = 0
Run.PreRender:Connect(function()
	local t = workspace:GetServerTimeNow() % total
	local leg = legs[1]
	for _, l in legs do
		if t >= l.start then
			leg = l
		end
	end
	local s = if t - leg.start < leg.time then leg.where(t - leg.start) else leg.to
	local eye = workspace.CurrentCamera.CFrame.Position
	if way ~= 0 and (track(s) - eye).Magnitude > FAR then -- the first time it is always put on the line
		return -- the last place is far away too
	end
	if way ~= leg.way then -- red lamps only at the end
		way = leg.way
		if first and last then
			first.Transparency, last.Transparency = if way == 1 then 1 else 0, if way == 1 then 0 else 1
		end
	end
	table.clear(parts)
	table.clear(offset)
	for i = 1, 3 do
		local c = s + (2 - i) * CAR -- car 1 is in front on the way to the end of the line
		local a, b = track(c - BOGIE), track(c + BOGIE)
		local cf = CFrame.lookAt((a + b) / 2, b)
		if i == 3 then
			cf *= turn
		end
		for _, x in cars[i] do
			table.insert(parts, x.part)
			table.insert(offset, cf * x.offset)
		end
	end
	workspace:BulkMoveTo(parts, offset, Enum.BulkMoveMode.FireCFrameChanged)
end)
