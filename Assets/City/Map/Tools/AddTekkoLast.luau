--!nocheck
-- Edit mode, CarGame_MapV2 only. Puts the last two models of Tekko Yard on the concrete feet that BuildTekko.luau already made for them, without building the
-- district again. Safe to run again: it replaces its own two models. After a new run of BuildTekko (parts 3 and 4) it isn't needed.
assert(game.PlaceId == 101347881120570, "AddTekkoLast: wrong place")
local CS = game:GetService("CollectionService")
local store = game:GetService("ServerStorage")
local kit = assert(store:FindFirstChild("TekkoKit"), "AddTekkoLast: no TekkoKit")
local district = assert(workspace.City:FindFirstChild("Tekko"), "AddTekkoLast: no City.Tekko")
local LAST = { -- place and angle as in Data/tekko.json; foot = the model's footprint + 5
	{ "Tekko_ScrapCrane", "Part3", -3950, 3330, 12, 110, 65 },
	{ "Tekko_Diner", "Part4", -2720, 3330, 80, 75, 35 },
}
local report = {}
local function ghost(name, size, cf, color, material, parent)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = name, true, false, false, false, false
	p.Size, p.CFrame, p.Color, p.Material, p.Transparency = size, cf, color, material, 1
	p.Parent = parent
	return p
end
for _, q in LAST do
	local name, folder, x, z, angle, w, d = table.unpack(q)
	local src, home = kit:FindFirstChild(name), district:FindFirstChild(folder)
	if not src or not home then
		table.insert(report, name .. ": not in the kit, or no " .. folder)
		continue
	end
	local foot
	for _, p in home:GetDescendants() do
		if p:IsA("BasePart") and p.Name == "Foot" and math.abs(p.Position.X - x) < 1 and math.abs(p.Position.Z - z) < 1 and math.abs(p.Size.X - w) < 1 and math.abs(p.Size.Z - d) < 1 then
			foot = p
		end
	end
	if not foot then
		table.insert(report, name .. ": its concrete foot wasn't found")
		continue
	end
	for _, old in home:GetChildren() do
		if old:IsA("Model") and old.Name == name then
			old:Destroy()
		end
	end
	local m = src:Clone()
	m:PivotTo(CFrame.new(x, foot.Position.Y + foot.Size.Y / 2, z) * CFrame.Angles(0, math.rad(angle), 0))
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Material == Enum.Material.Neon then
			p:SetAttribute("NeonColor", p.Color)
			CS:AddTag(p, "StreetLight")
		end
	end
	local rooms = m:FindFirstChild("Rooms")
	if rooms then -- far away a plain warm block shows behind the windows (GinRooms.client.luau)
		CS:AddTag(rooms, "GinRooms")
		ghost("RoomsFar", rooms.Size * Vector3.new(0.94, 0.7, 0.86), rooms.CFrame, Color3.fromRGB(150, 122, 88), Enum.Material.Neon, m)
		for _, u in { -0.28, 0.28 } do
			local at = ghost("DinerLight", Vector3.one * 0.4, rooms.CFrame * CFrame.new(rooms.Size.X * u, rooms.Size.Y * 0.3, 0), Color3.fromRGB(200, 120, 70), Enum.Material.SmoothPlastic, m)
			local l = Instance.new("PointLight")
			l.Range, l.Brightness, l.Color, l.Shadows, l.Parent = 30, 0.35, Color3.fromRGB(255, 180, 60), false, at -- weak and warm: the walls are nearly white and burn out
		end
	end
	m.Parent = home
	local others = OverlapParams.new()
	others.FilterType, others.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { m, foot, workspace.Terrain }
	local cf, size = m:GetBoundingBox()
	local hit = {}
	for _, p in workspace:GetPartBoundsInBox(cf * CFrame.new(0, 1, 0), size - Vector3.new(1, 2.5, 1), others) do
		hit[p.Name] = (hit[p.Name] or 0) + 1
	end
	local list = {}
	for k, n in hit do
		table.insert(list, k .. " " .. n)
	end
	table.insert(report, ("%s placed, foot at %.2f, in its box: %s"):format(name, m:GetPivot().Y, if #list > 0 then table.concat(list, ", ") else "nothing"))
end
return "AddTekkoLast:\n" .. table.concat(report, "\n")
