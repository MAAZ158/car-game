--!nocheck
-- Edit mode, CarGame_MapV2 only. Houses that are further away than the streaming radius stay visible as Roblox's own light picture of the whole model (LevelOfDetail = SLIM),
-- so that the radius can be smaller without an empty horizon. Sets it on the whole buildings of the districts and says what it could not cover (loose parts, not in a model).
-- Works only after the place was published (Roblox prepares the light versions, a few minutes). UNDO = true takes it back. Safe to run again.
assert(game.PlaceId == 101347881120570, "SetSlim: wrong place, only CarGame_MapV2 (101347881120570)")
local UNDO = false
local LEAST, MOST = 16, 420 -- longest side of a building in studs
local KEEP = { "Mountain", "Bamboo", "Forest", "Lake", "Hanamori", "Farm", "Road", "Junction", "Expressway", "EdgeFill", "Markers" }
local SLIM = Enum.ModelLevelOfDetail.SLIM
local n, parts, out = 0, 0, {}
if UNDO then
	for _, m in workspace.City:GetDescendants() do
		if m:IsA("Model") and m:GetAttribute("OldLod") then
			m.LevelOfDetail = Enum.ModelLevelOfDetail[m:GetAttribute("OldLod")]
			m:SetAttribute("OldLod", nil)
			n += 1
		end
	end
	return "SetSlim: taken back " .. n
end
for _, region in workspace.City:GetChildren() do
	local own = false
	for _, k in KEEP do
		own = own or region.Name:find(k, 1, true) ~= nil
	end
	if own then
		continue
	end
	local covered, loose, tall, models = 0, 0, {}, 0
	local function walk(x)
		for _, c in x:GetChildren() do
			if c:IsA("Model") then
				local size = c:GetExtentsSize()
				local long = math.max(size.X, size.Y, size.Z)
				if long > MOST and c:FindFirstChildWhichIsA("Model", true) then -- the sky tower (614), the cargo ships and the Kaiko bridge are one building each
					walk(c) -- a whole quarter in one model: its buildings one by one
				elseif long >= LEAST then
					if c.LevelOfDetail ~= SLIM then
						c:SetAttribute("OldLod", c.LevelOfDetail.Name)
						c.LevelOfDetail = SLIM
					end
					models += 1
					for _, p in c:GetDescendants() do
						covered += if p:IsA("BasePart") then 1 else 0
					end
				end
			elseif c:IsA("BasePart") then
				loose += 1
				if c.Size.Y > 60 and c.Transparency < 1 then
					tall[c.Name] = (tall[c.Name] or 0) + 1
				end
			elseif c:IsA("Folder") then
				walk(c)
			end
		end
	end
	walk(region)
	local names = {}
	for k, q in tall do
		table.insert(names, k .. " " .. q)
	end
	n, parts = n + models, parts + covered
	table.insert(out, ("%s: %d buildings with %d parts; loose %d%s"):format(region.Name, models, covered, loose, if #names > 0 then ", TALL and loose: " .. table.concat(names, ", ") else ""))
	task.wait()
end
table.sort(out)
local msg = ("SetSlim: %d buildings, %d parts\n"):format(n, parts) .. table.concat(out, "\n")
print(msg)
return msg
