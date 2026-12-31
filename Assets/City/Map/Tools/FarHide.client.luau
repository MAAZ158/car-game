--!nocheck
-- Whole map: things that are tiny in the distance still cost their full triangles (Ginmon alone 565,000 from Tekko Yard). Parts tagged "FarHide" aren't drawn
-- beyond their attribute FarAt (studs from the camera), nor nearer than NearAt, if they have one (cards of far trees). LocalTransparencyModifier: only on this screen, the parts' own Transparency (night lights, rooms) stays.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. The tags come from Tools/TagFarHide.luau.
local CS = game:GetService("CollectionService")
local EDGE, SLICE = 80, 900 -- shown again this much nearer, so that nothing flickers at the limit; parts per step
while true do
	for i, p in CS:GetTagged("FarHide") do
		local limit, from = p:GetAttribute("FarAt"), p:GetAttribute("NearAt")
		if limit then
			local d = ((p:GetAttribute("Foot") or p.Position) - workspace.CurrentCamera.CFrame.Position).Magnitude
			local hidden = p.LocalTransparencyModifier == 1
			if from and d < (if hidden then from else from - EDGE) then -- a card of a far tree: the real tree stands there now (same limits as TreeSwap)
				p.LocalTransparencyModifier = 1
			elseif hidden and d < limit - EDGE then
				p.LocalTransparencyModifier = 0
			elseif not hidden and d > limit then
				p.LocalTransparencyModifier = 1
			end
		end
		if i % SLICE == 0 then
			task.wait()
		end
	end
	task.wait(0.4)
end
