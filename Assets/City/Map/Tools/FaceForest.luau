--!nocheck
-- Edit mode, CarGame_MapV2 only, as the account that owns the uploads. The far trees of the mountains become one sheet that turns towards the player (MountainTrees does the
-- turning) instead of three crossed ones. Crossed sheets each had their own flat light: half of a tree white, the other half dark (owner's picture, 1 Jan 2027).
-- Changes mesh, size and place of the parts in Mountain*.FarTrees (same parts, same tags and attributes), the cards in MountainKit and ReplicatedStorage.TreeKit.
-- The old cards stay in ServerStorage.MountainKit.OldCards; UNDO = true puts them back. Run again after every BuildMountain + SlimMountains. Safe to run again.
assert(game.PlaceId == 101347881120570, "FaceForest: wrong place, only CarGame_MapV2 (101347881120570)")
local UNDO = false
local IDS = { -- branch props, Assets/Props/Forest_Far/Export/Facing_*.fbx: fill in
	Far_Cedar_V1 = { 94856267072223, 117424640251692 }, -- Facing_Cedar_V1_A, _B
	Far_Cedar_V2 = { 118233509112722, 79209854230597 },
	Far_Pine_V1 = { 136652504719594, 102704978909894 },
	Far_Pine_V2 = { 76931274736847, 91193599937266 },
	Far_Zelkova_V1 = { 112602137310176, 100502150284903 },
	Far_Maple_V1 = { 87992553307420, 122216548749725 },
}
local PICTURE, OLD_PICTURE = 86421868034493, 73932459732785 -- Forest_Far_D.png (round top of the zelkova), Forest_Far_C.png
local KIND = { Far_Cedar_V1 = "Cedar_Tree_V1", Far_Cedar_V2 = "Cedar_Tree_V2", Far_Pine_V1 = "Mountain_Pine_V1", Far_Pine_V2 = "Mountain_Pine_V2", Far_Zelkova_V1 = "Zelkova_Tree_V1", Far_Maple_V1 = "Maple_Tree_V1" }
local store, RS, Assets = game:GetService("ServerStorage"), game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local kit = assert(store:FindFirstChild("MountainKit"), "no MountainKit")
local tree = assert(RS:FindFirstChild("TreeKit"), "no TreeKit: run SlimMountains first")
local old = kit:FindFirstChild("OldCards") or Instance.new("Folder")
old.Name, old.Parent = "OldCards", kit
if not UNDO then
	assert(PICTURE > 0, "FaceForest: fill in the id of Forest_Far_D.png")
	for name, ids in IDS do
		assert(ids[1] > 0 and ids[2] > 0, "FaceForest: fill in the ids of " .. name)
		if not old:FindFirstChild(name) then
			assert(kit:FindFirstChild(name), "MountainKit has no " .. name):Clone().Parent = old
		end
		for i, letter in { "A", "B" } do
			local title = name .. "_" .. letter
			if kit:FindFirstChild(title) then
				continue
			end
			local raw = game:GetObjects("rbxassetid://" .. ids[i])[1]
			raw = if raw:IsA("MeshPart") then raw else raw:FindFirstChildWhichIsA("MeshPart", true)
			local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic })
			p.Name, p.Size, p.CFrame, p.PivotOffset = "Card", raw.Size, raw.CFrame, raw.PivotOffset
			p.Anchored, p.CanTouch, p.CanCollide, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.Material, p.Color, p.DoubleSided = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), true
			local look = old[name]:FindFirstChildWhichIsA("SurfaceAppearance", true):Clone()
			look.ColorMap, look.Parent = "rbxassetid://" .. PICTURE, p
			local m = Instance.new("Model")
			m.Name, p.Parent = title, m
			m.WorldPivot = CFrame.new()
			m:ScaleTo(1 / 0.28)
			local cf, size = m:GetBoundingBox()
			local was = old[name]:FindFirstChildWhichIsA("BasePart").Size
			assert(math.abs(size.Y - was.Y) < 1 and math.abs(cf.Y - size.Y / 2) < 0.6 and math.abs(size.X - was.X) < 1 and size.Z < 5, ("%s has the wrong size or foot: %s, foot %.1f"):format(title, tostring(size), cf.Y - size.Y / 2))
			m.Parent = kit
		end
	end
end
local function card(m)
	local p = m:FindFirstChildWhichIsA("BasePart")
	return { part = p, high = p.Size.Y, rel = m:GetPivot():ToObjectSpace(p.CFrame) }
end
-- from -> to, by mesh
local from, goal = {}, {}
for name in IDS do
	local a, b, c = card(old[name]), kit:FindFirstChild(name .. "_A"), kit:FindFirstChild(name .. "_B")
	if b and c then
		b, c = card(b), card(c)
		if UNDO then
			from[b.part.MeshId], from[c.part.MeshId] = b, c
			goal[b.part.MeshId], goal[c.part.MeshId] = { a, a }, { a, a }
		else
			from[a.part.MeshId], goal[a.part.MeshId] = a, { b, c }
		end
	end
end
local n, done, other = 0, 0, 0
for _, letter in { "W", "M", "E" } do
	local root = workspace.City:FindFirstChild("Mountain" .. letter)
	for _, p in if root then root.FarTrees:GetChildren() else {} do
		n += 1
		local a = from[p.MeshId]
		if a then
			local foot = p:GetAttribute("Foot")
			local b = goal[p.MeshId][if math.floor(foot.X * 3 + foot.Z * 7) % 2 == 0 then 1 else 2]
			local size = p.Size.Y / a.high
			local at = p.CFrame * (CFrame.new(a.rel.Position * size) * a.rel.Rotation):Inverse() -- where the tree itself stands
			p:ApplyMesh(b.part)
			p.Size = b.part.Size * size
			p.CFrame = at * CFrame.new(b.rel.Position * size) * b.rel.Rotation
			p.DoubleSided = true
			local s = p:FindFirstChildOfClass("SurfaceAppearance")
			if s then
				s.ColorMap = "rbxassetid://" .. (if UNDO then OLD_PICTURE else PICTURE)
			end
			done += 1
		else
			other += 1
		end
		if n % 400 == 0 then
			task.wait()
		end
	end
end
-- the cards by which MountainTrees knows the kinds
for _, m in tree:GetChildren() do
	if m:GetAttribute("Kind") then
		m:Destroy()
	end
end
for name, kind in KIND do
	for _, src in if UNDO then { old[name] } else { kit[name .. "_A"], kit[name .. "_B"] } do
		local m = src:Clone()
		m:SetAttribute("Kind", kind)
		m:SetAttribute("Facing", not UNDO)
		m.Parent = tree
	end
end
local msg = ("FaceForest%s: %d of %d far trees changed, %d were so already or are unknown; %d models in TreeKit"):format(if UNDO then " (UNDO)" else "", done, n, other, #tree:GetChildren())
print(msg)
return msg
