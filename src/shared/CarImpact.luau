-- How hard two cars hit each other. One function, so Phase 5 damage uses the same number as the collision tests.
local CarImpact = {}

-- Below this closing speed (studs/s) a car-to-car contact is a nudge, above it an impact.
CarImpact.GentleSpeed = 15

-- Closing speed of A toward B along the flat line between them (studs/s); 0 when they're moving apart.
function CarImpact.Closing(posA: Vector3, posB: Vector3, velA: Vector3, velB: Vector3): number
	local d = (posB - posA) * Vector3.new(1, 0, 1)
	if d.Magnitude < 1e-3 then
		return 0
	end
	return math.max(0, (velA - velB):Dot(d.Unit))
end

-- Relative impact speed of two cars, from any part of each (uses whole-assembly velocities).
function CarImpact.Speed(a: BasePart, b: BasePart): number
	return CarImpact.Closing(a.Position, b.Position, a.AssemblyLinearVelocity, b.AssemblyLinearVelocity)
end

-- Speed of car A along the hit direction right after a two-car hit (1-D collision, momentum kept).
-- uA, uB: each car's speed along the A->B direction just before; mA, mB: weights; e: restitution.
-- Symmetric: car B's screen gets its own answer from Response(-uB, -uA, mB, mA, e), so both screens agree.
function CarImpact.Response(uA: number, uB: number, mA: number, mB: number, e: number): number
	return (mA * uA + mB * uB + mB * e * (uB - uA)) / (mA + mB)
end

-- Self-check (run from a playtest or the command bar): require(...).Check()
function CarImpact.Check(): string
	local c, z, x = CarImpact.Closing, Vector3.zero, Vector3.new(20, 0, 0)
	assert(c(z, x, Vector3.new(10, 0, 0), z) == 10, "rear-end")
	assert(c(z, x, Vector3.new(10, 0, 0), Vector3.new(-10, 0, 0)) == 20, "head-on")
	assert(c(z, x, Vector3.new(-5, 0, 0), z) == 0, "moving apart")
	assert(c(z, x, Vector3.new(0, 0, 30), z) == 0, "passing by")
	assert(c(z, x, Vector3.new(10, -40, 0), z) == 10, "vertical speed ignored")
	local r, near = CarImpact.Response, function(a, b)
		return math.abs(a - b) < 1e-6
	end
	assert(near(r(50, -50, 1, 1, 0), 0), "equal head-on, no bounce: both stop")
	assert(near(r(50, -50, 1, 1, 0.3), -15), "equal head-on: both bounce back at 15")
	local vA, vB = r(50, 0, 1500, 1150, 0.3), -r(0, -50, 1150, 1500, 0.3) -- B's screen works in its own direction
	assert(near(1500 * 50, 1500 * vA + 1150 * vB), "momentum kept, both screens agree")
	assert(vB > 50 - vA, "heavier car moves less")
	return "CarImpact: all checks passed"
end

return CarImpact
