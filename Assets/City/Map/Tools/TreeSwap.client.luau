--!nocheck
-- Trees beside the sakura roads stand there twice: "Near" in full detail and "Far", the light model. Shows one of them, by the distance to the camera, and
-- neither beyond FarAt (mountain trees: from there on their card). All change in the same step, so there is never a gap. Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client.
local CS = game:GetService("CollectionService")
local EDGE, SLICE = 50, 260 -- full detail again this much nearer than it went away; trees per step
local cards = {} -- foot of a mountain tree -> its card (FarHide hides cards only far away)
local function card(p)
	local foot = p:GetAttribute("NearAt") and p:GetAttribute("Foot")
	if foot then
		cards[tostring(foot)] = p
	end
end
CS:GetInstanceAddedSignal("FarHide"):Connect(card)
for _, p in CS:GetTagged("FarHide") do
	card(p)
end
local function show(m, on)
	for _, p in if m then m:GetChildren() else {} do
		if p:IsA("BasePart") then
			p.LocalTransparencyModifier = if on then 0 else 1
			local petals = p:FindFirstChildOfClass("Decal")
			if petals then
				petals.LocalTransparencyModifier = if on then 0 else 1
			end
		end
	end
end
-- Fixed values are read once, when a thing streams in (asking 35,000 parts again on every round cost 5 ms and more per frame)
local list, slot = {}, {}
local function add(tree)
	local foot, at, last = tree:GetAttribute("Foot"), tree:GetAttribute("SwapAt"), tree:GetAttribute("FarAt")
	if foot and at and last and not slot[tree] then
		table.insert(list, { tree, foot, at, last, nil }) -- 5: what is shown now
		slot[tree] = #list
	end
end
CS:GetInstanceAddedSignal("TreeSwap"):Connect(add)
CS:GetInstanceRemovedSignal("TreeSwap"):Connect(function(x)
	local i, last = slot[x], list[#list]
	if i then
		list[i], slot[last[1]] = last, i
		list[#list], slot[x] = nil, nil
	end
end)
for _, x in CS:GetTagged("TreeSwap") do
	add(x)
end
while true do
	local i = 1
	while i <= #list do -- the list can change during task.wait
		local q = list[i]
		local tree, foot, at, last, was = q[1], q[2], q[3], q[4], q[5]
		local d = (foot - workspace.CurrentCamera.CFrame.Position).Magnitude
		local now = if d < (if was == "near" then at else at - EDGE) then "near" elseif d < (if was == "none" then last - 80 else last) then "far" else "none"
		if now ~= was then
			show(tree:FindFirstChild("Near"), now == "near")
			show(tree:FindFirstChild("Far"), now == "far")
			local c = tree:GetAttribute("Mountain") and cards[tostring(foot)]
			if c then
				c.LocalTransparencyModifier = if now == "none" then 0 else 1
			end
			q[5] = now
		end
		if i % SLICE == 0 then
			task.wait()
		end
		i += 1
	end
	task.wait(0.25)
end
