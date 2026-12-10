-- How far a player is from a car: measured to the car's body (its CarHull box), not its centre, so a car is in reach
-- from the same distance on every side (from the centre, 12 studs off a bumper was ~20 and out of range).
-- Used by the Steal prompt (UnlockBarController puts the prompt on this point) and StealService's range checks.
local CarReach = {}

-- The point of the car's body nearest to `point` (the car's centre if it has no hull yet).
function CarReach.Closest(model: Model, point: Vector3): Vector3
	local hull = model:FindFirstChild("CarHull") :: BasePart?
	if not hull then
		return (model.PrimaryPart :: BasePart).Position
	end
	local p = hull.CFrame:PointToObjectSpace(point)
	local h = hull.Size / 2
	return hull.CFrame:PointToWorldSpace(Vector3.new(math.clamp(p.X, -h.X, h.X), math.clamp(p.Y, -h.Y, h.Y),
		math.clamp(p.Z, -h.Z, h.Z)))
end

function CarReach.Distance(model: Model, point: Vector3): number
	return (CarReach.Closest(model, point) - point).Magnitude
end

return CarReach
