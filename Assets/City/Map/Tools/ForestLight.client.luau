--!nocheck
-- All sakura regions, on this screen only, by day: shafts of sunlight that fall between the crowns (point 9 of Docs/REALISM.md) and soft light that the bright
-- ground and blossom throw back under the trees (point 10). Roblox has neither. Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client.
-- Attributes of the script switch the parts, also while playing: Shafts, Bounce (true or false); Strength (1 = as written).
local CS, Lighting = game:GetService("CollectionService"), game:GetService("Lighting")
local touch = game:GetService("UserInputService").TouchEnabled
local V3, up = Vector3.new, Vector3.yAxis
local SHAFTS, FILLS = if touch then 3 else 7, if touch then 1 else 3
for name, value in { Shafts = true, Bounce = true, Strength = 1 } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
local terrain = workspace.Terrain
local shafts, fills = {}, {}
for i = 1, SHAFTS do
	local a, b, beams = Instance.new("Attachment"), Instance.new("Attachment"), {}
	a.Name, b.Name, a.Parent, b.Parent = "SunShaft", "SunShaft", terrain, terrain
	for k = 1, 3 do -- three, each narrower than the last: a soft edge without a picture
		local w = Instance.new("Beam")
		-- with 1 segment only the two ends count, where the shaft is quite see-through: it was never visible
		w.Attachment0, w.Attachment1, w.FaceCamera, w.Segments, w.LightEmission, w.LightInfluence = a, b, true, 10, 1, 0
		w.Color, w.Enabled, w.Parent = ColorSequence.new(Color3.fromRGB(255, 226, 190)), false, terrain
		beams[k] = w
	end
	shafts[i] = { top = a, foot = b, beams = beams, now = 0, shown = -1 }
end
for i = 1, FILLS do
	local a, l = Instance.new("Attachment"), Instance.new("PointLight")
	a.Name, a.Parent = "BounceLight", terrain
	l.Color, l.Range, l.Brightness, l.Shadows, l.Enabled, l.Parent = Color3.fromRGB(255, 212, 200), 46, 0, false, false, a
	fills[i] = { a, l }
end
local function near(at, reach) -- trees round the camera, nearest first
	local list = {}
	for _, m in CS:GetTagged("TreeSwap") do
		local foot = m:GetAttribute("Foot")
		if foot then
			local d = (foot - at).Magnitude
			if d < reach then
				table.insert(list, { d, m, foot })
			end
		end
	end
	table.sort(list, function(p, q)
		return p[1] < q[1]
	end)
	return list
end
local trees, step = {}, 0
while true do
	local cam = workspace.CurrentCamera.CFrame
	if step % 8 == 0 then
		trees = near(cam.Position, 190)
	end
	step += 1
	local sun, t = Lighting:GetSunDirection(), Lighting.ClockTime
	local day = math.clamp(math.min(t - 6, 18 - t), 0, 1) * math.clamp((sun.Y - 0.08) / 0.2, 0, 1)
	local strength = script:GetAttribute("Strength")
	-- shafts keep their tree until it is out of reach, then fade before they move
	local taken, spare = {}, {}
	for _, s in shafts do
		if s.tree then
			taken[s.tree] = true
		end
	end
	for _, q in trees do
		-- only some trees, always the same ones; none right before the eyes
		if not taken[q[2]] and q[1] > 34 and q[1] < 150 and math.noise(q[3].X * 0.37, q[3].Z * 0.37, 2) > -0.05 then
			table.insert(spare, q)
		end
	end
	for _, s in shafts do
		local d = s.spot and (s.spot - cam.Position).Magnitude or 0
		local good = s.tree and s.tree.Parent and d > 22 and d < 175
		local want = 0
		if good and script:GetAttribute("Shafts") == true then
			local look = ((s.spot + up * 12 - cam.Position).Unit):Dot(cam.LookVector)
			local towards = math.max(0, cam.LookVector:Dot(sun)) -- brighter against the sun
			want = day * strength * (0.15 + 0.17 * towards) * math.clamp((d - 22) / 14, 0, 1) * math.clamp((175 - d) / 45, 0, 1) * (if look > 0.2 then 1 else 0)
		end
		s.now += math.clamp(want - s.now, -0.03, 0.02)
		if not good and s.now <= 0.001 then
			s.tree, s.spot = nil, nil
			local q = table.remove(spare, 1)
			if q then
				local a = q[3].X * 1.7 + q[3].Z
				s.tree, s.spot = q[2], q[3] + V3(math.cos(a) * 12, 0, math.sin(a) * 12)
				s.wide = 4 + a % 3
			end
		end
		if s.spot then
			s.foot.WorldPosition = s.spot
			s.top.WorldPosition = s.spot + sun * (34 / math.max(sun.Y, 0.35))
			for k, w in s.beams do
				local part = (4 - k) / 3
				w.Width0, w.Width1 = s.wide * 0.7 * part, s.wide * 1.5 * part
			end
		end
		if math.abs(s.now - s.shown) > 0.002 then
			s.shown = s.now
			local a = s.now / 3
			local fade = NumberSequence.new({ -- full only below the crowns: the top would stand in the open sky
				NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 1), NumberSequenceKeypoint.new(0.6, 1 - a), NumberSequenceKeypoint.new(0.85, 1 - a * 0.7), NumberSequenceKeypoint.new(1, 1),
			})
			for _, w in s.beams do
				w.Transparency = fade
			end
		end
		for _, w in s.beams do
			w.Enabled = s.spot ~= nil and s.now > 0.003
		end
	end
	for i, f in fills do
		local q = trees[i * 2 - 1]
		local on = q ~= nil and q[1] < 90 and day > 0 and script:GetAttribute("Bounce") == true
		if on then
			f[2].Color = if q[2]:GetAttribute("Bamboo") or q[2]:GetAttribute("Mountain") then Color3.fromRGB(206, 232, 158) else Color3.fromRGB(255, 212, 200) -- green light under bamboo
			f[1].WorldPosition = q[3] + V3(5, 3, -4)
			f[2].Brightness = 0.42 * day * strength * math.clamp((90 - q[1]) / 40, 0, 1)
		end
		f[2].Enabled = on
	end
	task.wait(0.1)
end
