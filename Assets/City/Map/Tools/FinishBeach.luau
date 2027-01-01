--!nocheck
-- Edit mode, CarGame_MapV2 only, after every BuildBeach. Safe to run again.
-- 1. Cars that got into water deeper than about 2.5 floated and could not get out any more. An invisible edge now stands in the sea where it is 2 deep: a car stops there with
--    its wheels on the ground and can back out. People swim through it. 2. The boulder that reached over the sand way is moved off it.
assert(game.PlaceId == 101347881120570, "FinishBeach: wrong place, only CarGame_MapV2 (101347881120570)")
local root = assert(workspace.City:FindFirstChild("Beach"), "FinishBeach: run BuildBeach first")
local V3, terrain = Vector3.new, workspace.Terrain
local LINE = { -- x, z: the line where the plan is 2 below the sea, from west to east
	{ -4743, 4574 }, { -4723, 4575 }, { -4703, 4577 }, { -4683, 4580 }, { -4663, 4582 }, { -4643, 4580 }, { -4624, 4574 }, { -4608, 4562 }, { -4592, 4550 }, { -4577, 4537 },
	{ -4564, 4522 }, { -4552, 4505 }, { -4538, 4491 }, { -4528, 4474 }, { -4524, 4454 }, { -4524, 4434 }, { -4520, 4415 }, { -4510, 4397 }, { -4497, 4382 }, { -4483, 4367 },
	{ -4470, 4352 }, { -4459, 4335 }, { -4450, 4317 }, { -4440, 4300 }, { -4427, 4285 }, { -4409, 4275 }, { -4391, 4267 }, { -4371, 4265 }, { -4351, 4264 }, { -4331, 4264 },
	{ -4311, 4265 }, { -4291, 4264 }, { -4271, 4265 }, { -4251, 4267 }, { -4231, 4265 }, { -4211, 4261 }, { -4192, 4263 }, { -4172, 4268 }, { -4153, 4272 }, { -4133, 4274 },
	{ -4113, 4275 }, { -4093, 4273 }, { -4073, 4275 }, { -4053, 4278 }, { -4033, 4279 }, { -4014, 4271 }, { -3997, 4261 }, { -3978, 4256 }, { -3958, 4256 }, { -3938, 4258 },
	{ -3918, 4262 }, { -3899, 4266 }, { -3880, 4272 }, { -3860, 4278 }, { -3840, 4277 }, { -3821, 4270 }, { -3802, 4264 }, { -3782, 4262 }, { -3762, 4264 }, { -3743, 4267 },
	{ -3724, 4275 }, { -3706, 4283 }, { -3687, 4290 }, { -3667, 4292 }, { -3647, 4292 }, { -3627, 4293 }, { -3607, 4297 }, { -3588, 4301 }, { -3568, 4305 }, { -3549, 4310 },
	{ -3529, 4315 }, { -3509, 4317 }, { -3489, 4320 }, { -3470, 4324 }, { -3450, 4325 }, { -3430, 4326 }, { -3410, 4329 }, { -3391, 4335 }, { -3371, 4339 }, { -3351, 4342 },
	{ -3331, 4343 }, { -3311, 4342 }, { -3291, 4343 }, { -3271, 4345 }, { -3251, 4343 }, { -3231, 4341 }, { -3211, 4343 }, { -3193, 4350 }, { -3178, 4363 }, { -3164, 4377 },
	{ -3150, 4392 }, { -3140, 4409 }, { -3134, 4428 }, { -3122, 4444 }, { -3106, 4457 }, { -3091, 4470 }, { -3077, 4484 }, { -3067, 4501 }, { -3055, 4517 }, { -3038, 4528 },
	{ -3022, 4540 }, { -3005, 4551 }, { -2987, 4559 }, { -2967, 4563 }, { -2947, 4564 }, { -2927, 4564 }, { -2907, 4562 }, { -2888, 4559 }, { -2868, 4563 }, { -2853, 4550 },
	{ -2839, 4536 }, { -2826, 4521 }, { -2811, 4507 }, { -2796, 4494 }, { -2781, 4480 }, { -2768, 4466 }, { -2755, 4450 }, { -2738, 4439 }, { -2721, 4429 }, { -2703, 4419 },
	{ -2685, 4412 }, { -2665, 4410 }, { -2645, 4413 }, { -2625, 4418 }, { -2605, 4420 }, { -2585, 4420 }, { -2565, 4420 }, { -2545, 4419 }, { -2525, 4417 }, { -2506, 4415 },
	{ -2486, 4413 }, { -2466, 4415 }, { -2446, 4419 }, { -2426, 4422 }, { -2406, 4425 }, { -2387, 4430 }, { -2368, 4436 }, { -2348, 4441 }, { -2330, 4449 }, { -2312, 4457 },
	{ -2292, 4459 }, { -2272, 4460 }, { -2252, 4461 }, { -2232, 4461 }, { -2212, 4459 }, { -2192, 4456 }, { -2172, 4451 }, { -2153, 4453 }, { -2134, 4460 }, { -2114, 4464 },
	{ -2094, 4463 }, { -2074, 4462 }, { -2054, 4465 }, { -2035, 4469 }, { -2015, 4473 }, { -1995, 4471 }, { -1976, 4465 }, { -1957, 4461 }, { -1937, 4462 }, { -1917, 4468 },
	{ -1898, 4473 }, { -1878, 4475 }, { -1859, 4481 }, { -1842, 4492 }, { -1825, 4502 }, { -1807, 4511 }, { -1789, 4519 }, { -1770, 4526 }, { -1750, 4528 }, { -1730, 4531 },
	{ -1710, 4532 }, { -1690, 4529 }, { -1670, 4527 }, { -1650, 4529 }, { -1631, 4534 }, { -1612, 4540 }, { -1593, 4546 }, { -1573, 4550 }, { -1553, 4551 }, { -1533, 4553 },
	{ -1513, 4556 }, { -1494, 4561 }, { -1475, 4567 }, { -1455, 4571 }, { -1436, 4575 }, { -1416, 4576 }, { -1396, 4574 }, { -1376, 4573 }, { -1356, 4574 }, { -1337, 4580 },
	{ -1320, 4592 }, { -1306, 4605 }, { -1294, 4621 }, { -1280, 4635 }, { -1266, 4650 }, { -1258, 4668 }, { -1247, 4685 }, { -1233, 4699 }, { -1220, 4714 }, { -1201, 4719 },
	{ -1183, 4727 }, { -1166, 4737 }, { -1147, 4731 }, { -1127, 4729 }, { -1107, 4727 }, { -1088, 4721 }, { -1070, 4711 }, { -1051, 4707 }, { -1031, 4709 }, { -1018, 4724 },
	{ -1012, 4743 },
}
-- above the sea. At 1.2 a car at 150 jumped over; at 3 still where the beach is steep, west of the middle rock
local TOP = 20
if root:FindFirstChild("SeaEdge") then
	root.SeaEdge:Destroy()
end
local edge = Instance.new("Folder")
edge.Name, edge.Parent = "SeaEdge", root
local dry = RaycastParams.new()
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local function bed(x, z)
	local hit = workspace:Raycast(V3(x, 150, z), V3(0, -210, 0), dry)
	return hit and hit.Position.Y
end
local n, deep, shallow = 0, 0, 0
for i = 2, #LINE do
	local a, b = LINE[i - 1], LINE[i]
	local from, to = V3(a[1], 0, a[2]), V3(b[1], 0, b[2])
	local mid = (from + to) / 2
	local y = bed(mid.X, mid.Z)
	if y then
		deep, shallow = math.min(deep, y), if n == 0 then y else math.max(shallow, y)
	end
	local low = math.min(y or -2, -2) - 3
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = "SeaEdge", true, false, false, false, 1
	p.Size = V3(1.5, TOP - low, (to - from).Magnitude + 1)
	p.CFrame = CFrame.lookAt(mid, to) + V3(0, (TOP + low) / 2, 0)
	p.CustomPhysicalProperties = PhysicalProperties.new(1, 0.1, 0) -- smooth and not bouncy: a car slides along it
	p.CollisionGroup = "CarDoor" -- the showroom entrances' group (VehicleService makes it when a server starts): stops cars, not people
	p.Parent = edge
	n += 1
end
local moved = "not found"
for _, m in root.Things:GetChildren() do
	local p = m:GetPivot().Position
	if m.Name:find("Boulder") and (p - V3(-1815, p.Y, 4448)).Magnitude < 4 then
		local best, side = math.huge, nil -- away from the nearest piece of the way
		for _, w in root.SandWay:GetChildren() do
			local q = w.CFrame:PointToObjectSpace(p)
			if math.abs(q.Z) < w.Size.Z / 2 + 2 and math.abs(q.X) < best then
				best, side = math.abs(q.X), w.CFrame.RightVector * math.sign(q.X)
			end
		end
		if side then
			local to = p + side * 7
			m:PivotTo(m:GetPivot() + V3(to.X - p.X, (bed(to.X, to.Z) or p.Y) - (bed(p.X, p.Z) or p.Y), to.Z - p.Z))
			moved = ("moved to %.0f, %.0f"):format(to.X, to.Z)
		end
	end
end
local msg = ("FinishBeach: edge of %d pieces, sea there %.1f to %.1f deep; boulder %s"):format(n, -shallow, -deep, moved)
print(msg)
return msg
