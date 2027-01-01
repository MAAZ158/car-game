-- Arcade handling (owner, 2026-12-30: the car answers at once, like the well-known Roblox driving games). Pure numbers,
-- no Roblox types, so it runs outside Studio too (tools/SimHandling.luau). DriftController feeds it every physics step
-- and applies the answer as forces on the driver's own car, on top of A-Chassis (which keeps engine, wheels, springs).
--   grip   the car turns at a rate set by the key, straight away, and sideways sliding is taken out.
--   drift  while DRIFT is held (owner, 30 Dec: the tyres turn first, the body follows; the car must really take the
--          corner, at high speed too): `lean` builds up over DriftBuild s, and nose angle and curve both follow it.
--          Steer into it = wider and tighter, let go = middle, steer against it = nearly straight, then it swaps sides.
--   exit   DRIFT released while sideways (owner, 30 Dec: "the direction where facing right now should become the
--          direction the car continues in"): the nose stays, the way it travels turns to it, and speed is kept.
-- Signs: right is positive for steer, yaw (rad/s), lat (studs/s) and slip (rad; + = nose right of the way it travels).
local HandlingLogic = {}
HandlingLogic.__index = HandlingLogic

local rad, abs, clamp = math.rad, math.abs, math.clamp

-- car: { lat = most sideways acceleration (studs/s^2), angle = full drift angle (degrees) }
function HandlingLogic.new(cfg, car)
	return setmetatable({ cfg = cfg, car = car, mode = "grip", dir = 0, lean = 0, slide = 0, pathErr = 0, time = 0, counter = 0 },
		HandlingLogic)
end

-- Turn rate for full lock at this speed: the car's smallest circle when slow, its grip when fast. Signed: reversing swaps.
function HandlingLogic:TurnRate(fwd: number): number
	local v = abs(fwd)
	return math.sign(fwd) * math.min(v / self.cfg.MinRadius, self.car.lat / math.max(v, 1))
end

-- How fast the way it travels turns in a full drift (rad/s): DriftTurn at 100 studs/s, less when faster, but far less so
-- than grip alone would allow, so a fast drift still goes round the corner.
function HandlingLogic:DriftRate(speed: number): number
	return math.min(self.cfg.DriftTurnMax, self.cfg.DriftTurn * (100 / math.max(speed, 1)) ^ self.cfg.DriftTurnFall)
end

local function approach(from: number, to: number, step: number): number
	return if from < to then math.min(to, from + step) else math.max(to, from - step)
end

-- i: { dt, fwd, lat, yaw, steer (-1..1), held, power (throttle pressed), grounded, scale (0..1, low right after a crash) }
-- Returns the forward and sideways acceleration (car's own axes), the yaw acceleration, how far the tyres are let loose
-- (0..1), during an exit the speed to keep, and the most (studs/s^2) the push for that may use.
function HandlingLogic:Step(i): (number, number, number, number, number?, number)
	local cfg, car, dt = self.cfg, self.car, i.dt
	local speed = math.sqrt(i.fwd * i.fwd + i.lat * i.lat)
	local slip = if speed > 3 then math.atan2(-i.lat, i.fwd) else 0
	local forward = i.fwd > 0 and speed > cfg.SlideMinSpeed

	-- Which way it slides, and since when
	if self.mode == "drift" then
		if not i.held or not forward then
			self.mode = if forward and abs(slip) > rad(cfg.ExitDone) then "exit" else "grip"
			self.time, self.keep = 0, speed
		end
	elseif i.held and forward and speed >= cfg.DriftMinSpeed and (abs(i.steer) > 0.15 or abs(slip) > rad(12)) then
		self.mode, self.pathErr, self.counter = "drift", 0, 0
		self.dir = if abs(i.steer) > 0.15 then math.sign(i.steer) else math.sign(slip)
		self.lean = clamp(slip / rad(car.angle), -1, 1)
	elseif self.mode == "exit" then
		self.time += dt
		if abs(slip) < rad(cfg.ExitDone) then
			self.mode, self.time = "out", 0
		elseif self.time > cfg.ExitMax or not forward then
			self.mode = "grip"
		end
	elseif self.mode == "out" then
		self.time += dt
		if self.time > cfg.ExitPull or not forward then
			self.mode = "grip"
		end
	end
	local loose = self.mode == "drift" or self.mode == "exit"
	self.slide = approach(self.slide, if loose then 1 else 0, dt / (if loose then cfg.LooseTime else cfg.GripTime))
	if not i.grounded then
		self.pathErr, self.lastSlip = 0, slip
		return 0, 0, 0, self.slide, nil, 0
	end

	local slipRate = (slip - (self.lastSlip or slip)) / dt
	self.lastSlip = slip
	local wanted, aFwd, aLat, keep, push, most = 0, 0, 0, nil, cfg.ExitAccel, cfg.MaxTurnRate
	local accel = cfg.MaxTurnAccel
	if self.mode == "drift" then
		local into = i.steer * self.dir
		if into < -0.5 then -- steering against it long enough, or already straight: swap sides
			self.counter += dt
			if self.counter > cfg.SwapTime or slip * self.dir < rad(8) then
				self.dir, self.pathErr, self.counter = -self.dir, 0, 0
				into = -into
			end
		else
			self.counter = 0
		end
		self.lean = approach(self.lean, self.dir * (0.55 + 0.45 * into), dt / cfg.DriftBuild)
		most, accel = cfg.MaxDriftTurnRate, cfg.DriftTurnAccel
		local target, curve = rad(car.angle) * self.lean, self:DriftRate(speed) * self.lean
		wanted = curve + cfg.DriftSnap * (target - slip)
		self.pathErr = clamp(self.pathErr + (curve - (i.yaw - slipRate)) * dt, -0.12, 0.12)
		local side = clamp(speed * (0.7 * curve + 5 * self.pathErr), -cfg.DriftForce, cfg.DriftForce) -- across the way it travels
		aFwd, aLat = side * math.sin(slip), side * math.cos(slip)
	elseif self.mode == "exit" then
		wanted = i.steer * self:TurnRate(i.fwd) * 0.6 -- the nose only follows the keys
		local side = math.sign(slip) * math.min(cfg.ExitForce, speed * cfg.ExitTurn) * math.min(1, abs(slip) / rad(12), self.time / cfg.ExitRamp)
		aFwd, aLat = side * math.sin(slip), side * math.cos(slip)
		keep = if i.power then self.keep else nil
	else
		wanted = i.steer * self:TurnRate(i.fwd)
		if forward and abs(slip) > rad(8) then -- sideways without a drift (a crash, a kerb): the nose comes round
			wanted -= cfg.StrayAlign * slip
		end
		aLat = clamp(0.6 * i.yaw * i.fwd - cfg.SideGrip * i.lat, -car.lat, car.lat)
		keep = if self.mode == "out" and i.power then self.keep else nil
	end
	wanted = clamp(wanted, -most, most)
	local turn = clamp(cfg.TurnSnap * (wanted - i.yaw), -accel, accel)
	local scale = i.scale * clamp(speed / cfg.FullSpeed, 0, 1) -- standing still the wheels alone move the car
	return aFwd * scale, aLat * scale, turn * scale, self.slide, keep, push
end

-- No pedal: how hard the car brakes by itself and whether it is held on the spot. Called every step.
-- i: dt, fwd, speed (studs/s), power, back (pedals), grounded, free (drift, its exit or a boost: the speed stays)
-- Returns the part of the full brake (0..1) and holding.
function HandlingLogic.Rest(cfg, i, brake: number, holding: boolean): (number, boolean)
	local pedal = i.power or i.back
	holding = i.grounded and not pedal and i.speed < (if holding then cfg.HoldRelease else cfg.HoldSpeed)
	-- forwards S is the brake anyway; backwards it is the throttle
	local rolling = i.grounded and not i.free and ((i.fwd > 0.5 and not i.power) or (i.fwd < -0.5 and not pedal))
	local most = if holding then cfg.HoldBrake elseif rolling then (if i.fwd < 0 then cfg.ReverseBrake else cfg.CoastBrake) else 0
	return math.min(most, brake + math.max(most, cfg.CoastBrake) * i.dt / cfg.CoastRamp), holding
end

return HandlingLogic
