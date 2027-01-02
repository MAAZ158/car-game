--!nocheck
-- Edit mode, CarGame_MapV2 only. Small things in the districts (lamps, signs, rails, boxes, plants ...) get the tag and the limit for FarHide.client.luau: the smaller, the
-- sooner they go, when they are only a few pixels high; and the smallest no longer throw a shadow. Houses, roads, ground and everything tagged before stay as they are.
-- Safe to run again. UNDO = true takes all of it back. Run after TagFarHide.
assert(game.PlaceId == 101347881120570, "TagSmall: wrong place, only CarGame_MapV2 (101347881120570)")
local UNDO = false
local CS = game:GetService("CollectionService")
local KEEP = { "Mountain", "Bamboo", "Forest", "Lake", "Hanamori", "Farm", "EdgeFill" } -- these set their own limits
local STEPS = { { 2, 400, true }, { 3.5, 550, true }, { 5.5, 800 }, { 8, 1100 }, { 11, 1500 } } -- longest side up to, limit, no shadow
local GROUND = { "Road", "Ground", "Kerb", "Side", "Pave", "Street", "Floor", "Terrain", "Slab", "Stair", "Step", "Water", "Path",
	-- pieces of roads, walls and trees whose neighbours are longer and stay: junctions would get holes, crowns would float
	"Pad", "Patch", "Joint", "Shoulder", "Skirt", "Tunnel", "Deck", "Driveway", "LotWall", "Rail", "Trunk", "Crown" }
local LIGHTS = 1500 -- lit things make the night skyline: not before this
local done, shadows, count = 0, 0, {}
for _, p in CS:GetTagged("SmallThing") do
	if UNDO then
		CS:RemoveTag(p, "SmallThing")
		CS:RemoveTag(p, "FarHide")
		p:SetAttribute("FarAt", nil)
		if p:GetAttribute("HadShadow") then
			p.CastShadow = true
			p:SetAttribute("HadShadow", nil)
		end
		done += 1
	end
end
if UNDO then
	for _, p in workspace.City:GetDescendants() do
		if p:IsA("MeshPart") and p:GetAttribute("OldFidelity") then
			p.RenderFidelity = Enum.RenderFidelity[p:GetAttribute("OldFidelity")]
			p:SetAttribute("OldFidelity", nil)
		end
		if p:IsA("MeshPart") and p:GetAttribute("FlatShadow") then
			p.CastShadow = true
			p:SetAttribute("FlatShadow", nil)
		end
	end
	return "TagSmall: taken back " .. done
end
local function own(name)
	for _, k in KEEP do
		if name:find(k, 1, true) then
			return true
		end
	end
	return false
end
local seen, lighter, thin = 0, 0, 0
local FLAT = { Windows = true, Awning = true, Siding = true } -- lie against the house, whose body throws the same shadow
for _, region in workspace.City:GetChildren() do
	if own(region.Name) then
		continue
	end
	for _, p in region:GetDescendants() do
		seen += 1
		if seen % 20000 == 0 then
			task.wait()
		end
		if p:IsA("MeshPart") and p.Parent:IsA("Model") and p.Size.Magnitude < 200 and not p:GetAttribute("Tokyo") then -- Shinbaya's new fronts (DressShinbaya) must stay precise
			if p.RenderFidelity ~= Enum.RenderFidelity.Automatic then -- the engine may draw it with fewer triangles in the distance
				p:SetAttribute("OldFidelity", p.RenderFidelity.Name)
				p.RenderFidelity = Enum.RenderFidelity.Automatic
				lighter += 1
			end
			if FLAT[p.Name] and p.CastShadow then
				p.CastShadow = false
				p:SetAttribute("FlatShadow", true)
				thin += 1
			end
		end
		if not p:IsA("BasePart") or p.Transparency >= 1 or not p.Anchored or CS:HasTag(p, "FarHide") then
			continue
		end
		local skip = false
		for _, k in if p:IsA("MeshPart") then {} else GROUND do
			skip = skip or p.Name:find(k, 1, true) ~= nil
		end
		local long = math.max(p.Size.X, p.Size.Y, p.Size.Z)
		for _, s in if skip then {} else STEPS do
			if long <= s[1] then
				CS:AddTag(p, "FarHide")
				CS:AddTag(p, "SmallThing")
				p:SetAttribute("FarAt", if p.Material == Enum.Material.Neon or p:GetAttribute("NeonColor") then LIGHTS else s[2])
				if s[3] and p.CastShadow then
					p.CastShadow = false
					p:SetAttribute("HadShadow", true)
					shadows += 1
				end
				done += 1
				count[region.Name] = (count[region.Name] or 0) + 1
				break
			end
		end
	end
end
local list = {}
for k, n in count do
	table.insert(list, k .. " " .. n)
end
table.sort(list)
local msg = ("TagSmall: %d small parts tagged (%s); %d without a shadow now; %d windows and awnings without a shadow; %d meshes may be drawn lighter in the distance"):format(done, table.concat(list, ", "), shadows, thin, lighter)
print(msg)
return msg
