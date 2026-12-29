--!nocheck
-- Whole map: things that are tiny in the distance still cost their full triangles (Ginmon alone 565,000 from Tekko Yard). Parts tagged "FarHide" aren't drawn
-- beyond their attribute FarAt (studs from the camera). LocalTransparencyModifier: only on this screen, the parts' own Transparency (night lights, rooms) stays.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. The tags come from Tools/TagFarHide.luau.
local CS = game:GetService("CollectionService")
local EDGE, SLICE = 80, 900 -- shown again this much nearer, so that nothing flickers at the limit; parts per step
while true do
	for i, p in CS:GetTagged("FarHide") do
		local limit = p:GetAttribute("FarAt")
		if limit then
			local d = (p.Position - workspace.CurrentCamera.CFrame.Position).Magnitude
			local hidden = p.LocalTransparencyModifier == 1
			if hidden and d < limit - EDGE then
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
