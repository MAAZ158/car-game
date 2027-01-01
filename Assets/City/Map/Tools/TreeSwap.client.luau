--!nocheck
-- Trees of the sakura regions and the bamboo stand there twice: "Near" in full detail and "Far", the light model. Shows one of them, by the distance to the camera, and
-- neither beyond FarAt. (The mountains' trees: MountainTrees.client.luau.) Every frame, but only where something can have changed: also right at high speed.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Needs the ModuleScript MapCells beside it.
local CS = game:GetService("CollectionService")
local MapCells = require(script.Parent:WaitForChild("MapCells"))
local EDGE, BUDGET = 50, 0.0012 -- full detail again this much nearer than it went away; seconds per frame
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
local trees = MapCells.new(64, 4)
local function add(tree)
	local foot, at, last = tree:GetAttribute("Foot"), tree:GetAttribute("SwapAt"), tree:GetAttribute("FarAt")
	if foot and at and last then
		trees:add(tree, foot, { at = at, last = last })
	end
end
CS:GetInstanceAddedSignal("TreeSwap"):Connect(add)
CS:GetInstanceRemovedSignal("TreeSwap"):Connect(function(x)
	trees:remove(x)
end)
for _, x in CS:GetTagged("TreeSwap") do
	add(x)
end
local function look(q, d, tree)
	local was = q.now
	local now = if d < (if was == "near" then q.at else q.at - EDGE) then "near" elseif d < (if was == "none" then q.last - 80 else q.last) then "far" else "none"
	if now ~= was then
		local near, far = tree:FindFirstChild("Near"), tree:FindFirstChild("Far")
		if not near and not far then
			return -1 -- not all here yet
		end
		show(near, now == "near")
		show(far, now == "far")
		q.now = now
	end
	return if now == "near" then q.at - d elseif now == "far" then math.min(d - (q.at - EDGE), q.last - d) else d - (q.last - 80)
end
game:GetService("RunService").PreRender:Connect(function()
	trees:step(workspace.CurrentCamera.CFrame.Position, BUDGET, look)
end)
