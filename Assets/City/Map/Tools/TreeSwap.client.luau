--!nocheck
-- Trees beside the sakura roads stand there twice: "Near" in full detail and "Far", the light model. Shows one of them, by the distance to the camera, and
-- neither beyond FarAt (mountain trees: from there on their card). All change in the same step, so there is never a gap. Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client.
local CS = game:GetService("CollectionService")
local EDGE, SLICE = 50, 260 -- full detail again this much nearer than it went away; trees per step
local shown = setmetatable({}, { __mode = "k" })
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
while true do
	for i, tree in CS:GetTagged("TreeSwap") do
		local foot, at, last = tree:GetAttribute("Foot"), tree:GetAttribute("SwapAt"), tree:GetAttribute("FarAt")
		if foot and at and last then
			local d = (foot - workspace.CurrentCamera.CFrame.Position).Magnitude
			local was = shown[tree]
			local now = if d < (if was == "near" then at else at - EDGE) then "near" elseif d < (if was == "none" then last - 80 else last) then "far" else "none"
			if now ~= was then
				show(tree:FindFirstChild("Near"), now == "near")
				show(tree:FindFirstChild("Far"), now == "far")
				local c = tree:GetAttribute("Mountain") and cards[tostring(foot)]
				if c then
					c.LocalTransparencyModifier = if now == "none" then 0 else 1
				end
				shown[tree] = now
			end
		end
		if i % SLICE == 0 then
			task.wait()
		end
	end
	task.wait(0.25)
end
