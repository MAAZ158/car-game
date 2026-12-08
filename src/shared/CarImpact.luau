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

-- Self-check (run from a playtest or the command bar): require(...).Check()
function CarImpact.Check(): string
	local c, z, x = CarImpact.Closing, Vector3.zero, Vector3.new(20, 0, 0)
	assert(c(z, x, Vector3.new(10, 0, 0), z) == 10, "rear-end")
	assert(c(z, x, Vector3.new(10, 0, 0), Vector3.new(-10, 0, 0)) == 20, "head-on")
	assert(c(z, x, Vector3.new(-5, 0, 0), z) == 0, "moving apart")
	assert(c(z, x, Vector3.new(0, 0, 30), z) == 0, "passing by")
	assert(c(z, x, Vector3.new(10, -40, 0), z) == 10, "vertical speed ignored")
	return "CarImpact: all checks passed"
end

return CarImpact
