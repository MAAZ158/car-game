--!nocheck
-- Yuhi Beach, on this screen only: shells, pebbles and bits of weed near the camera, always the same ones in the same places, and sand that sprays from the wheels.
-- Nothing is made while you drive: a store of pieces is moved about. Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes: On, Reach (studs).
local RS, Run = game:GetService("ReplicatedStorage"), game:GetService("RunService")
local touch = game:GetService("UserInputService").TouchEnabled
local kit, data = RS:WaitForChild("BeachKit"), RS:WaitForChild("BeachData")
if not kit:GetAttribute("Fine") then
	return
end
for name, value in { On = true, Reach = if touch then 60 else 105 } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local V3, M = Vector3.new, Enum.Material
local X0, Z0, X1, Z1 = data:GetAttribute("X0"), data:GetAttribute("Z0"), data:GetAttribute("X1"), data:GetAttribute("Z1")
local CELL, MOST, AWAY = 17, if touch then 22 else 64, CFrame.new(0, 21500, 0)
local SHARE = { [M.Ice] = 0.34, [M.CrackedLava] = 0.16, [M.Glacier] = 0.62 } -- how many squares have some: loose, firm, wet (the tide line)
local home = Instance.new("Folder")
home.Name, home.Parent = "BeachSand", workspace
local free = {}
for i = 1, MOST do
	local p = kit["Beach_Bits_V" .. i % 3 + 1]:FindFirstChildWhichIsA("BasePart"):Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CFrame, p.Parent = true, false, false, false, AWAY, home
	free[i] = p
end
local ground = RaycastParams.new()
ground.FilterType, ground.FilterDescendantsInstances, ground.IgnoreWater = Enum.RaycastFilterType.Include, { workspace.Terrain }, true
local used, empty = {}, {} -- by square
local function lay(eye)
	local reach = script:GetAttribute("Reach")
	for key, q in used do
		if (q[2] - eye).Magnitude > reach + 14 then
			q[1].CFrame = AWAY
			table.insert(free, q[1])
			used[key] = nil
		end
	end
	local casts = 0
	local n = math.ceil(reach / CELL)
	local cx, cz = math.floor(eye.X / CELL), math.floor(eye.Z / CELL)
	for ring = 0, n do -- nearest first
		for i = -ring, ring do
			for j = -ring, ring do
				if math.max(math.abs(i), math.abs(j)) == ring and #free > 0 and casts < 14 then
					local a, b = cx + i, cz + j
					local key = a * 65536 + b
					if not used[key] and not empty[key] then
						local r = Random.new(a * 7919 + b * 104729)
						local x, z = (a + r:NextNumber()) * CELL, (b + r:NextNumber()) * CELL
						if (V3(x, eye.Y, z) - eye).Magnitude < reach then
							casts += 1
							local hit = workspace:Raycast(V3(x, 60, z), V3(0, -90, 0), ground)
							if hit and (r:NextNumber() > (SHARE[hit.Material] or 0) or hit.Position.Y < 0.5 or hit.Normal.Y < 0.9) then
								empty[key] = true
							elseif hit then
								local p = table.remove(free)
								local turn = r:NextNumber() * 6.28
								local right = V3(math.cos(turn), 0, math.sin(turn)):Cross(hit.Normal).Unit
								p.CFrame = CFrame.fromMatrix(hit.Position + hit.Normal * (p.Size.Y * 0.5 - 0.05), right, hit.Normal)
								used[key] = { p, hit.Position }
							end
						end
					end
				end
			end
		end
	end
end
-- sand from the wheels of the two nearest fast cars
local K = NumberSequenceKeypoint.new
local sprays = {}
for i = 1, if touch then 1 else 2 do
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency, p.Size, p.CFrame, p.Parent = "WheelSand", true, false, false, false, 1, V3(7, 0.3, 1), AWAY, home
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Rate, e.Enabled, e.LightInfluence = "rbxasset://textures/particles/smoke_main.dds", if touch then 14 else 34, false, 1
	e.Lifetime, e.Speed, e.SpreadAngle, e.Acceleration = NumberRange.new(0.4, 0.9), NumberRange.new(6, 15), Vector2.new(24, 16), V3(0, -26, 0)
	e.Size, e.Color = NumberSequence.new(0.5, 2.6), ColorSequence.new(Color3.fromRGB(206, 178, 136))
	e.Transparency = NumberSequence.new({ K(0, 0.55), K(0.5, 0.8), K(1, 1) })
	e.Parent = p
	sprays[i] = { p, e }
end
local last, wait_, was = {}, 0, false
Run.Heartbeat:Connect(function(dt)
	wait_ -= dt
	if wait_ > 0 then
		return
	end
	wait_ = 0.05
	local eye = workspace.CurrentCamera.CFrame.Position
	local here = script:GetAttribute("On") and eye.X > X0 - 60 and eye.X < X1 + 60 and eye.Z > Z0 - 60 and eye.Z < Z1 and eye.Y < 130
	if not here then
		if was then
			for key, q in used do
				q[1].CFrame = AWAY
				table.insert(free, q[1])
				used[key] = nil
			end
			for _, q in sprays do
				q[2].Enabled = false
			end
			table.clear(empty)
			table.clear(last)
		end
		was = false
		return
	end
	was = true
	lay(eye)
	local cars, near = workspace:FindFirstChild("Cars"), {}
	for _, m in if cars then cars:GetChildren() else {} do
		if m:IsA("Model") then
			local cf = m:GetPivot()
			local q = last[m]
			last[m] = cf.Position
			local d = (cf.Position - eye).Magnitude
			if q and d < 220 then
				local way = (cf.Position - q) * V3(1, 0, 1)
				if way.Magnitude > 1.3 and way.Magnitude < 60 then -- faster than about 25
					table.insert(near, { d, cf.Position, way.Unit, m })
				end
			end
		end
	end
	table.sort(near, function(a, b)
		return a[1] < b[1]
	end)
	for i, q in sprays do
		local c = near[i]
		local hit = c and workspace:Raycast(c[2] + V3(0, 2, 0) - c[3] * 6, V3(0, -8, 0), ground)
		if hit and SHARE[hit.Material] then
			q[1].CFrame = CFrame.lookAt(hit.Position + V3(0, 0.3, 0), hit.Position + V3(0, 0.3, 0) - c[3] + V3(0, 0.9, 0)) * CFrame.Angles(-math.pi / 2, 0, 0) -- upwards and back
			q[2].Enabled = true
		else
			q[2].Enabled = false
		end
	end
	for m in last do
		if not m.Parent then
			last[m] = nil
		end
	end
end)
