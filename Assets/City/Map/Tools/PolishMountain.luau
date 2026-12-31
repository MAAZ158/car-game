--!nocheck
-- Corrections to the mountains that stand already (part west) and to their kit. Run once in EDIT mode in CarGame_MapV2, before BuildMountain with PART = "M". Safe to run again.
-- 1. Cards for the distance get the lighter picture. 2. Leaves, needles and cards get a fully matt roughness picture: no more white against a low sun.
-- 3. The broadleaf crowns a little darker. 4. A stronger camp fire. 5. Two trees that hide the shrine go to MountainW_Removed.
assert(game.PlaceId == 101347881120570, "PolishMountain: wrong place, only CarGame_MapV2 (101347881120570)")
local FAR_PICTURE = 73932459732785 -- Forest_Far/Export/Forest_Far_C.png (before: Forest_Far_B 138162277683781)
local MATT = 121557467423193 -- Forest_Far/Export/Matt.png
assert(FAR_PICTURE > 0 and MATT > 0, "PolishMountain: fill in the two ids")
local MATT_ON = { Card = true, FarTree = true, Leaves = true, Needles = true } -- if the picture makes it worse: set this to {} and run again, the old pictures come back
local store = game:GetService("ServerStorage")
local kit = assert(store:FindFirstChild("MountainKit"), "PolishMountain: no MountainKit")
local west = assert(workspace.City:FindFirstChild("MountainW"), "PolishMountain: no City.MountainW")
local DARKER = Color3.fromRGB(196, 200, 176)
local function kind(p, model) -- broadleaf crowns by the name of the kit's model, in the map by their picture
	return model and model.Name:find("Zelkova") ~= nil
end
local zelkova = {}
for _, m in kit:GetChildren() do
	for _, p in m:GetChildren() do
		local s = p:FindFirstChildOfClass("SurfaceAppearance")
		if s and p.Name == "Leaves" and kind(p, m) then
			zelkova[p.MeshId] = true
		end
	end
end
local STATE = ("%d %d %s"):format(FAR_PICTURE, MATT, tostring(MATT_ON.Leaves)) -- a run with other settings does all again
local looks, count, dark = {}, 0, 0
local function polish(p)
	local s = p:IsA("MeshPart") and p:FindFirstChildOfClass("SurfaceAppearance")
	if not s or not (p.Name == "Card" or p.Name == "FarTree" or p.Name == "Leaves" or p.Name == "Needles") or s:GetAttribute("Polished") == STATE then
		return
	end
	local isCard, leaf = p.Name == "Card" or p.Name == "FarTree", zelkova[p.MeshId] == true
	local key = (if isCard then "card" else s.ColorMap) .. tostring(leaf)
	local rough = s:GetAttribute("OldRough") or s.RoughnessMap
	local new = looks[key]
	if not new then -- the pictures of a SurfaceAppearance can be set only on a new one, before it is in the place
		new = Instance.new("SurfaceAppearance")
		new.Name, new.AlphaMode, new.Color = s.Name, s.AlphaMode, if leaf then DARKER else s.Color
		new.ColorMap = if isCard then "rbxassetid://" .. FAR_PICTURE else s.ColorMap
		new.NormalMap, new.MetalnessMap = s.NormalMap, s.MetalnessMap
		new.RoughnessMap = if MATT_ON[p.Name] then "rbxassetid://" .. MATT else rough
		new:SetAttribute("Polished", STATE)
		new:SetAttribute("OldRough", rough)
		looks[key] = new
	end
	s:Destroy()
	new:Clone().Parent = p
	count += 1
	dark += if leaf then 1 else 0
end
for _, root in { kit, west } do
	for i, p in root:GetDescendants() do
		polish(p)
		if i % 4000 == 0 then
			task.wait()
		end
	end
end
local fires = 0
for _, p in west:GetDescendants() do
	if p.Name == "CampFire" then
		local l = p:FindFirstChildOfClass("PointLight")
		if l then
			l.Range, l.Brightness = 54, 2.4
			fires += 1
		end
	end
end
-- the two green trees between the last gates and the shrine's court; with them their cards
local removed = store:FindFirstChild("MountainW_Removed") or Instance.new("Folder")
removed.Name, removed.Parent = "MountainW_Removed", store
local gone = 0
for _, x in west:GetDescendants() do
	local f = (x:IsA("Model") or x:IsA("BasePart")) and x:GetAttribute("Foot")
	if f then
		for _, q in { { -3376.9, -3497 }, { -3384.2, -3462.3 } } do
			if (Vector3.new(q[1], 0, q[2]) - f * Vector3.new(1, 0, 1)).Magnitude < 5 then
				local home = Instance.new("ObjectValue")
				home.Name, home.Value, home.Parent = "Home", x.Parent, x
				x.Parent = removed
				gone += 1
				break
			end
		end
	end
end
return ("PolishMountain: %d crowns and cards with new looks (%d darker), %d camp fire, %d trees and cards away from the shrine (4 the first time)"):format(count, dark, fires, gone)
