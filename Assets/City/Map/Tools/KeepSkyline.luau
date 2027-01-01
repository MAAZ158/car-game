--!nocheck
-- Edit mode, CarGame_MapV2 only. Keeps the tall towers loaded on every device, so that the skyline stays whole with a small streaming radius.
-- Changes only ModelStreamingMode of the towers. Safe to run again; UNDO = true puts back what it was.
assert(game.PlaceId == 101347881120570, "KeepSkyline: wrong place")
local UNDO, COUNT_ONLY = false, false
local TALL, WIDE = 110, 700 -- studs; wider models are whole quarters, not towers
local AREAS = { "Shinbaya", "Midtown", "MidtownDistrict", "Docks" }
for _, m in workspace.City:GetDescendants() do
	if m:IsA("Model") and m:GetAttribute("SkylineWas") then
		m.ModelStreamingMode = Enum.ModelStreamingMode[m:GetAttribute("SkylineWas")]
		m:SetAttribute("SkylineWas", nil)
	end
end
if UNDO then
	return "KeepSkyline: taken back"
end
local out = {}
local function look(parent, c)
	for _, m in parent:GetChildren() do
		if m:IsA("Model") then
			local _, size = m:GetBoundingBox()
			if size.Y > TALL and size.X < WIDE and size.Z < WIDE then
				c.towers += 1
				for _, p in m:GetDescendants() do
					c.parts += p:IsA("BasePart") and 1 or 0
				end
				if not COUNT_ONLY then
					m:SetAttribute("SkylineWas", m.ModelStreamingMode.Name)
					m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
				end
				continue
			end
		end
		if m:IsA("Model") or m:IsA("Folder") then
			look(m, c)
		end
	end
end
for _, name in AREAS do
	local c = { towers = 0, parts = 0 }
	look(workspace.City[name], c)
	table.insert(out, `{name}: {c.towers} towers, {c.parts} parts`)
end
return "KeepSkyline: " .. table.concat(out, "; ")
