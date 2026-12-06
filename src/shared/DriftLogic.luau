-- Drift boost timing, kept separate from the chassis so it can be tested on its own.
-- Rules (Config.Drift): drifting (held, speed >= MinSpeed, MinSlipAngle <= slip <= MaxSlipAngle) for MinDriftTime
-- gives a boost for BoostDuration, then BoostCooldown before drift time counts again.
local DriftLogic = {}
DriftLogic.__index = DriftLogic

function DriftLogic.new(cfg)
	return setmetatable({ cfg = cfg, driftTime = 0, boostLeft = 0, cooldownLeft = 0 }, DriftLogic)
end

-- Slip angle in degrees between where the car points and where it is moving (flat, ignores Y).
function DriftLogic.SlipAngle(look: Vector3, velocity: Vector3): number
	local v = velocity * Vector3.new(1, 0, 1)
	local l = look * Vector3.new(1, 0, 1)
	if v.Magnitude < 1 or l.Magnitude < 0.01 then
		return 0
	end
	return math.deg(math.acos(math.clamp(v.Unit:Dot(l.Unit), -1, 1)))
end

-- A "real" drift: held, fast enough, sliding but not spinning.
function DriftLogic:IsDrifting(held: boolean, speed: number, slipDeg: number): boolean
	local cfg = self.cfg
	return held and speed >= cfg.MinSpeed and slipDeg >= cfg.MinSlipAngle and slipDeg <= cfg.MaxSlipAngle
end

-- Speed retention: in a real drift under throttle, speed may fall by at most (1 - SpeedRetention) per second.
-- Call every frame. Returns the minimum speed to hold now, or nil (spins, no throttle or no drift lose speed normally).
function DriftLogic:SpeedFloor(dt: number, held: boolean, powered: boolean, speed: number, slipDeg: number): number?
	if not (powered and self:IsDrifting(held, speed, slipDeg)) then
		self.floor = nil
		return nil
	end
	self.floor = math.max(speed, (self.floor or speed) * self.cfg.SpeedRetention ^ dt)
	return self.floor
end

-- Call every frame. Returns true while the boost is active.
function DriftLogic:Update(dt: number, held: boolean, speed: number, slipDeg: number): boolean
	local cfg = self.cfg
	if self.boostLeft > 0 then
		self.boostLeft -= dt
		if self.boostLeft <= 0 then
			self.boostLeft = 0
			self.cooldownLeft = cfg.BoostCooldown
		end
	elseif self.cooldownLeft > 0 then
		self.cooldownLeft = math.max(0, self.cooldownLeft - dt)
	end

	local drifting = self:IsDrifting(held, speed, slipDeg)
	if drifting and self.boostLeft == 0 and self.cooldownLeft == 0 then
		self.driftTime += dt
		if self.driftTime >= cfg.MinDriftTime then
			self.driftTime = 0
			self.boostLeft = cfg.BoostDuration
		end
	elseif not drifting then
		self.driftTime = 0
	end
	return self.boostLeft > 0
end

return DriftLogic
