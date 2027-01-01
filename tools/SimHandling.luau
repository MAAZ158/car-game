--!nocheck
-- Outside Studio: `luau tools/SimHandling.luau` compares the old driving with HandlingLogic on a simple car model (two axles,
-- friction limit, gravity 35 as A-Chassis's cars have, power cut when the rear slides). An estimate, not the game.
local HL = require("../src/shared/HandlingLogic")
local C = { MinRadius = 24, TurnSnap = 24, MaxTurnAccel = 22, MaxTurnRate = 3.2, SideGrip = 3.5, FullSpeed = 12,
	SlideMinSpeed = 12, DriftMinSpeed = 25, DriftBuild = 0.5, DriftSnap = 6, MaxDriftTurnRate = 3, DriftTurnAccel = 12,
	DriftTurn = 1.1, DriftTurnFall = 0.45, DriftTurnMax = 1.6, DriftForce = 150, SwapTime = 0.15,
	LooseTime = 0.1, GripTime = 0.3,
	ExitTurn = 3.5, ExitForce = 500, ExitRamp = 0.1, ExitDone = 5, ExitMax = 1.2, ExitPull = 0.5, ExitAccel = 20, StrayAlign = 1.5 } -- = Config.Handling
local JT = ""
local G, K2 = 35, 25.6 -- gravity, yaw inertia / mass
local function run(new, car, v0, seconds, input, fps, tyre)
	fps, tyre = fps or 60, tyre or 1
	local dt, sub = 1 / fps, 4
	local fwd, lat, yaw, head, x, z, wheel, t = v0, 0, 0, 0, 0, 0, 0, 0
	local logic, slide, floor, out = HL.new(C, { lat = 60 + 3.5 * car.H, angle = 28 + 2 * car.D }), 0, nil, {}
	local lastInto, maxJump, hist = 0, 0, {}
	while t < seconds do
		local steer, held = input(t)
		local rate = if new then (if steer == 0 then 0.3 else 0.32) else (if steer == 0 then 0.15 else 0.09)
		rate *= 60 * dt * (if new then 1 else 0.6) -- measured: about 0.3 s to full lock before
		wheel = if wheel < steer then math.min(steer, wheel + rate) else math.max(steer, wheel - rate)
		local speed = math.sqrt(fwd ^ 2 + lat ^ 2)
		local slip = if speed > 3 then math.atan2(-lat, fwd) else 0
		local minS = if new then 0.12 + 0.58 * slide else 0.2
		local lock = math.rad(16 + 1.2 * car.H) * (1 - math.min(1, speed * 1.008 / 160) * (1 - minS)) * wheel
		local aF, aL, aY, push = 0, 0, 0, 0
		if new then
			local keep
			aF, aL, aY, slide, keep = logic:Step({ dt = dt, fwd = fwd, lat = lat, yaw = yaw, steer = steer, held = held,
				power = true, grounded = true, scale = 1 })
			if logic.mode == "drift" then keep = math.max(speed, (floor or speed) * 0.9 ^ dt); floor = keep else floor = nil end
			if keep and keep > speed then push = math.min((keep - speed) / 0.15, if logic.mode == "drift" then 40 else C.ExitAccel) end
		else
			slide = if held then 1 else 0
			local into = slip * (if wheel == 0 then 1 else math.sign(wheel))
			local r = (into - lastInto) / dt; lastInto = into
			if held and speed > 30 and math.abs(wheel) > 0.2 then
				aY = math.sign(wheel) * math.clamp(10 * (math.rad(30) * math.abs(wheel) - into) - 4 * r, -8, 8)
				if math.deg(math.abs(slip)) > 15 then floor = math.max(speed, (floor or speed) * 0.9 ^ dt)
					if floor > speed then push = math.min((floor - speed) / 0.15, 40) end else floor = nil end
			else floor = nil end
		end
		if speed > 1 then aF += push * fwd / speed; aL += push * lat / speed end
		local muR = (1.7 + 0.03 * car.H) * (1 + slide * (0.75 - 0.03 * car.D - 1)) * tyre
		local muF = (1.5 + 0.05 * car.H) * (if new then 1 - 0.25 * slide else 1) * tyre
		for _ = 1, sub do
			local h = dt / sub
			local sF = math.atan2(lat + yaw * 5, math.max(math.abs(fwd), 2)) - lock
			local sR = math.atan2(lat - yaw * 5, math.max(math.abs(fwd), 2))
			local fF = -muF * G / 2 * math.clamp(sF / 0.1, -1, 1)
			local fR = -muR * G / 2 * math.clamp(sR / 0.1, -1, 1)
			local power = if speed < car.top then car.acc * (if math.abs(sR) > 0.12 then 0.35 else 1) else 0
			local dF = power + aF - fF * math.sin(lock) + yaw * lat
			local dL = fF * math.cos(lock) + fR + aL - yaw * fwd
			local dY = (fF * math.cos(lock) * 5 - fR * 5) / K2 + aY
			fwd += dF * h; lat += dL * h; yaw += dY * h; head += yaw * h
			x += (math.sin(head) * fwd + math.cos(head) * lat) * h
			z += (math.cos(head) * fwd - math.sin(head) * lat) * h
		end
		t += dt
		local vx, vz = math.sin(head) * fwd + math.cos(head) * lat, math.cos(head) * fwd - math.sin(head) * lat
		table.insert(hist, { t = t, vx = vx, vz = vz, head = head, slip = math.abs(math.atan2(-lat, fwd)) })
		local n = math.floor(0.07 / dt + 1e-6)
		for k = 1, math.max(n, 1) do -- the same rule as ChaseService.jumpFrom
			local now, mid, old = hist[#hist], hist[#hist - k], hist[#hist - 2 * k]
			if old then
				local cx, cz = now.vx - mid.vx, now.vz - mid.vz
				local ex, ez = cx - (mid.vx - old.vx), cz - (mid.vz - old.vz)
				local ch = math.min(math.sqrt(cx ^ 2 + cz ^ 2), math.sqrt(ex ^ 2 + ez ^ 2))
				local v0, v1 = math.sqrt(mid.vx ^ 2 + mid.vz ^ 2), math.sqrt(now.vx ^ 2 + now.vz ^ 2) -- ChaseService.isDriftExit
				if v0 >= 20 and v1 >= v0 * 0.94 and v1 <= v0 * 1.08 and mid.slip < math.rad(75) and mid.slip - now.slip > math.rad(2)
					and math.abs(now.head - mid.head) < math.rad(12) then ch = 0 end
				if ch > maxJump then maxJump = ch; JT = ("at %.2f s, %s"):format(t, logic.mode) end
			end
		end
		table.insert(out, { t = t, yaw = math.deg(yaw), slip = math.deg(slip), speed = speed, head = math.deg(head), path = math.deg(head) - math.deg(slip), x = x, z = z, mode = logic.mode })
	end
	return out, maxJump
end
local function first(o, f, from) for _, r in o do if r.t >= (from or 0) and f(r) then return r.t - (from or 0) end end return -1 end
local function at(o, t) for _, r in o do if r.t >= t then return r end end return o[#o] end
-- top and acc from CarCatalog (31 Dec): the slowest class, two light quick ones and the fastest
local CARS = { Kaze = { H = 5, D = 5, acc = 18, top = 144 }, KuroRyu = { H = 7, D = 8, acc = 20, top = 159 }, OniR = { H = 8, D = 5, acc = 29, top = 169 },
	Kitsune = { H = 9, D = 7, acc = 34, top = 223 }, Shiden = { H = 9, D = 7, acc = 33, top = 238 }, Rengoku = { H = 8, D = 7, acc = 40, top = 248 } }
local fails = 0
local function check(ok, what) if not ok then fails += 1; print("   FAIL " .. what) end end
for _, name in { "Kaze", "KuroRyu", "OniR", "Kitsune", "Shiden", "Rengoku" } do
	local car = CARS[name]
	for _, v in { 50, 100, 140, 200, 245 } do
		if v > car.top then continue end
		print(("== %s at %d studs/s"):format(name, v))
		for _, new in { false, true } do
			local tag = if new then "new" else "old"
			local r = run(new, car, v, 2, function(t) return if t < 1 then 1 else 0, false end)
			local target = at(r, 0.95).yaw
			local hold = 0; for _, q in r do if q.t < 1 then hold = math.max(hold, math.abs(q.slip)) end end
			print(("  %s steer: 90%% of the turn after %.2f s, %3.0f deg/s, turned %3.0f deg in 1 s, slip %2.0f, straight again %.2f s after letting go"):format(tag,
				first(r, function(q) return q.yaw >= 0.9 * target end), target, at(r, 1).head, hold,
				first(r, function(q) return math.abs(q.yaw) < 0.1 * target end, 1)))
			local d, jump = run(new, car, v, 5, function(t) return if t < 2 then 1 else 0, t < 2 end)
			local peak = 0; for _, q in d do peak = math.max(peak, math.abs(q.slip)) end
			local back = first(d, function(q) return math.abs(q.slip) < 5 end, 2)
			local low = math.huge; for _, q in d do if q.t > 2 and q.t < 4 then low = math.min(low, q.speed) end end
			local jt = "" ; if new then jt = JT end
			print(("  %s drift: 15 deg after %.2f s, max %2.0f, at release %2.0f deg and speed %3.0f; straight %.2f s later, lowest speed %3.0f, 1.5 s later %3.0f; ram measure %.1f %s"):format(tag,
				first(d, function(q) return math.abs(q.slip) > 15 end), peak, at(d, 2).slip, at(d, 2).speed, back, low, at(d, 3.5).speed, jump, jt))
			print(("  %s drift path: turned %3.0f deg in 1 s, %3.0f in 2 s, %3.0f at the end; nose turned %2.0f deg after 0.1 s, %2.0f after 0.25 s"):format(tag, at(d, 1).path, at(d, 2).path, at(d, 4).path, at(d, 0.1).head, at(d, 0.25).head))
			print(("  %s after release: nose at %3.0f deg, it then travels at %3.0f deg after 0.25 s, %3.0f after 0.5 s, nose then %3.0f"):format(tag, at(d, 2).head, at(d, 2.25).path, at(d, 2.5).path, at(d, 2.5).head))
			if new then
				check(math.abs(at(d, 2.5).path - at(d, 2).head) < 8, "does not go on where the nose pointed")
				check(at(d, 2).path > 70, "the drift does not go round the corner")
				check(first(r, function(q) return q.yaw >= 0.9 * target end) < 0.2, "steer slower than 0.2 s")
				check(back > 0 and back < 0.8, "exit slower than 0.8 s"); check(peak < 65, "spin"); check(jump < 10, "looks like a ram to ChaseService")
				check(low > at(d, 2).speed * 0.93, "loses speed after the drift")
				local s = run(true, car, v, 4, function(t) return if t < 1.5 then 1 else -1, true end)
				print(("  new swap sides: %.2f s from right to left drift, slip then %.0f"):format(first(s, function(q) return q.slip < -15 end, 1.5), at(s, 3.9).slip))
				check(at(s, 3.9).slip < -15 and at(s, 3.9).slip > -65, "swap")
				for _, f in { 20, 30, 144 } do for _, ty in { 0.7, 1.3 } do
					local e = run(true, car, v, 5, function(t) return if t < 2 then 1 else 0, t < 2 end, f, ty)
					local p = 0; for _, q in e do p = math.max(p, math.abs(q.slip)) end
					check(p < 70 and math.abs(at(e, 4).slip) < 6 and math.abs(at(e, 4.9).yaw) < 6, ("%d fps, tyres x%.1f: slip %.0f, end %.1f / %.1f"):format(f, ty, p, at(e, 4).slip, at(e, 4.9).yaw))
				end end
			end
		end
	end
end
-- Letting go of the pedals: forwards, backwards and on slopes. 125 = studs/s^2 of the full brake (measured: 0.32 -> 143 in 3.5 s).
local hc = { CoastBrake = 0.32, CoastRamp = 0.3, HoldSpeed = 3, HoldRelease = 8, HoldBrake = 0.6, HoldAccel = 45, ReverseBrake = 0.7 } -- as in Config.Handling
local function rest(v, slope, pedals, secs)
	local b, hold, x, stopped = 0, false, 0, -1
	for k = 1, math.floor(secs * 60) do
		local t = k / 60
		local p = pedals and pedals(t) or {}
		b, hold = HL.Rest(hc, { dt = 1 / 60, fwd = v, speed = math.abs(v), power = p.w, back = p.s, grounded = true, free = false }, b, hold)
		v += (-35 * math.sin(math.rad(slope)) + (if p.w then 25 elseif p.s then -25 else 0)) / 60
		local stop = (b * 125 + (if hold then hc.HoldAccel else 0)) / 60
		v = math.sign(v) * math.max(0, math.abs(v) - stop)
		x += v / 60
		if stopped < 0 and math.abs(v) < 0.05 then stopped = t end
	end
	return stopped, x, v
end
for _, c in { { 143, 0 }, { 60, 15 }, { 60, -15 }, { -45, 0 }, { -45, 20 }, { -45, -20 }, { 0, 35 }, { 0, -35 } } do
	local t, x, v = rest(c[1], c[2], nil, 8)
	local _, x2 = rest(c[1], c[2], nil, 30)
	print(("pedals let go at %d studs/s, slope %d: stands after %.1f s, then moves %.2f studs in 22 s"):format(c[1], c[2], t, x2 - x))
	check(t > 0 and t < 4 and math.abs(v) < 0.05 and math.abs(x2 - x) < 0.1, "does not stop or creeps")
end
local _, _, away = rest(0, 20, function(t) return { w = t > 1 } end, 3)
local _, _, back = rest(0, 0, function(t) return { s = t > 1 } end, 3)
check(away > 20 and back < -20, "the hold does not let go")
print(if fails == 0 then "all checks passed" else fails .. " checks failed")
