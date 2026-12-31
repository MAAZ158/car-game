--!nocheck
-- Whole map: things that are tiny in the distance still cost their full triangles (Ginmon alone 565,000 from Tekko Yard). Parts tagged "FarHide" aren't drawn
-- beyond their attribute FarAt (studs from the camera). Cards of far trees (NearAt): within NearAt TreeSwap switches them, together with the tree. LocalTransparencyModifier: only on this screen, the parts' own Transparency (night lights, rooms) stays.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. The tags come from Tools/TagFarHide.luau.
local CS = game:GetService("CollectionService")
local EDGE, SLICE = 80, 900 -- shown again this much nearer, so that nothing flickers at the limit; parts per step
-- Fixed values are read once, when a thing streams in (asking 35,000 parts again on every round cost 5 ms and more per frame)
local list, slot = {}, {}
local function add(p)
	local limit = p:GetAttribute("FarAt")
	if limit and not slot[p] then
		table.insert(list, { p, p:GetAttribute("Foot") or p.Position, limit, p:GetAttribute("NearAt") })
		slot[p] = #list
	end
end
CS:GetInstanceAddedSignal("FarHide"):Connect(add)
CS:GetInstanceRemovedSignal("FarHide"):Connect(function(x)
	local i, last = slot[x], list[#list]
	if i then
		list[i], slot[last[1]] = last, i
		list[#list], slot[x] = nil, nil
	end
end)
for _, x in CS:GetTagged("FarHide") do
	add(x)
end
while true do
	local eye = workspace.CurrentCamera.CFrame.Position
	local i = 1
	while i <= #list do -- the list can change during task.wait
		local q = list[i]
		local limit, from = q[3], q[4]
		local d = (q[2] - eye).Magnitude
		if from and d < from + EDGE then
			-- TreeSwap's
		elseif d < limit - EDGE then
			if q[1].LocalTransparencyModifier == 1 then
				q[1].LocalTransparencyModifier = 0
			end
		elseif d > limit and q[1].LocalTransparencyModifier ~= 1 then
			q[1].LocalTransparencyModifier = 1
		end
		if i % SLICE == 0 then
			task.wait()
			eye = workspace.CurrentCamera.CFrame.Position
		end
		i += 1
	end
	task.wait(0.4)
end
