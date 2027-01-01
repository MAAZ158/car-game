--!nocheck
-- Edit mode, CarGame_MapV2 only. Leaves and needles of the mountain trees turned white towards a low sun: their roughness picture was fully matt. This gives them a grey one.
-- Only the models in ReplicatedStorage.TreeKit and ServerStorage.MountainKit change (every near tree is made from them), not the far sheets. UNDO = true: fully matt again.
assert(game.PlaceId == 101347881120570, "CalmLeaves: wrong place, only CarGame_MapV2 (101347881120570)")
local UNDO = false
local MATT, GREY = 121557467423193, 125772314882694 -- Matt.png; Matt_75 (image id), the chosen one of Matt_65, Matt_75, Matt_85 (branch props, Forest_Far/Export)
assert(UNDO or GREY > 0, "CalmLeaves: fill in the id of the grey picture")
local n = 0
for _, kit in { game:GetService("ReplicatedStorage"):FindFirstChild("TreeKit"), game:GetService("ServerStorage"):FindFirstChild("MountainKit") } do
	for _, s in kit:GetDescendants() do
		if s:IsA("SurfaceAppearance") and (s.Parent.Name == "Needles" or s.Parent.Name == "Leaves") and (s:GetAttribute("Calm") or s.RoughnessMap:find(tostring(MATT), 1, true)) then
			s.RoughnessMap = "rbxassetid://" .. (if UNDO then MATT else GREY)
			s:SetAttribute("Calm", if UNDO then nil else true)
			n += 1
		end
	end
end
local msg = ("CalmLeaves%s: %d leaf pictures changed"):format(if UNDO then " (UNDO)" else "", n)
print(msg)
return msg
