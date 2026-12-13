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

local FLAT = Vector3.new(1, 0, 1)

-- Flat (X/Z) gap between two car hulls, separating-axis test: > 0 apart (along the best axis, so at most the true
-- distance), < 0 overlapping, math.huge when one is above the other. CrashController's depth() is the same test.
function CarImpact.Gap(a: BasePart, b: BasePart): number
	return CarImpact.GapAt(a.CFrame, a.Size, b.CFrame, b.Size)
end

-- Gap() for hulls of size sizeA/sizeB placed at cfA/cfB (ChaseService tests where two cars were heading).
function CarImpact.GapAt(cfA: CFrame, sizeA: Vector3, cfB: CFrame, sizeB: Vector3): number
	if math.abs(cfA.Position.Y - cfB.Position.Y) > (sizeA.Y + sizeB.Y) / 2 then
		return math.huge
	end
	local d = (cfB.Position - cfA.Position) * FLAT
	local function radius(frame: CFrame, size: Vector3, axis: Vector3): number
		return math.abs(frame.RightVector:Dot(axis)) * size.X / 2 + math.abs(frame.LookVector:Dot(axis)) * size.Z / 2
	end
	local gap = -math.huge
	for _, axis in { cfA.RightVector, cfA.LookVector, cfB.RightVector, cfB.LookVector } do
		axis = (axis * FLAT).Unit
		gap = math.max(gap, math.abs(d:Dot(axis)) - radius(cfA, sizeA, axis) - radius(cfB, sizeB, axis))
	end
	return gap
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
	local pa, pb = Instance.new("Part"), Instance.new("Part")
	pa.Size, pb.Size = Vector3.new(6, 3, 15), Vector3.new(6, 3, 15)
	pb.CFrame = CFrame.new(10, 0, 0)
	assert(near(CarImpact.Gap(pa, pb), 4), "side by side, 4 apart")
	pb.CFrame = CFrame.new(0, 0, 14)
	assert(near(CarImpact.Gap(pa, pb), -1), "bumpers 1 into each other")
	pb.CFrame = CFrame.new(0, 0, 9) * CFrame.Angles(0, math.pi / 2, 0)
	assert(near(CarImpact.Gap(pa, pb), -1.5), "T-bone 1.5 in")
	pb.CFrame = CFrame.new(0, 10, 0)
	assert(CarImpact.Gap(pa, pb) == math.huge, "one above the other")
	pa:Destroy()
	pb:Destroy()
	return "CarImpact: all checks passed"
end

return CarImpact
