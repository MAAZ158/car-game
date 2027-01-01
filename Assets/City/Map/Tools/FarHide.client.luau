--!nocheck
-- Whole map: things that are tiny in the distance still cost their full triangles (Ginmon alone 565,000 from Tekko Yard). Parts tagged "FarHide" aren't drawn
-- beyond their attribute FarAt (studs from the camera). Cards of far trees (NearAt): within NearAt they belong to MountainTrees.
-- LocalTransparencyModifier: only on this screen, the parts' own Transparency (night lights, rooms) stays.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. The tags come from Tools/TagFarHide.luau. Needs the ModuleScript MapCells beside it.
local CS = game:GetService("CollectionService")
local MapCells = require(script.Parent:WaitForChild("MapCells"))
local EDGE, BUDGET = 80, 0.001 -- shown again this much nearer, so that nothing flickers at the limit; seconds per frame
local parts = MapCells.new(128, 16)
local function add(p)
	local limit = p:GetAttribute("FarAt")
	if limit and not p:GetAttribute("NearAt") then -- cards of far trees: MountainTrees does all of it
		local from = p:GetAttribute("NearAt")
		-- same limit, same square: then whole squares are far from or within their limit and need no look
		parts:add(p, p:GetAttribute("Foot") or p.Position, { limit = limit, from = from and from + EDGE, shown = p.LocalTransparencyModifier < 1 }, math.floor(limit) % 65536)
	end
end
CS:GetInstanceAddedSignal("FarHide"):Connect(add)
CS:GetInstanceRemovedSignal("FarHide"):Connect(function(x)
	parts:remove(x)
end)
for _, x in CS:GetTagged("FarHide") do
	add(x)
end
local detail = 1 -- DetailCare: small things (limits to SMALL) go sooner on a screen that can't keep up
local SMALL = 1600
local function look(q, d, p)
	local limit = if q.limit <= SMALL then q.limit * detail else q.limit
	local inner = math.huge
	if q.from then
		if d < q.from then
			q.shown = nil -- not ours here
			return q.from - d
		end
		inner = d - q.from
	end
	local now = q.shown
	if d < limit - EDGE then
		now = true
	elseif d > limit then
		now = false
	elseif now == nil then
		now = true
	end
	if now ~= q.shown then
		q.shown = now
		p.LocalTransparencyModifier = if now then 0 else 1
	end
	return math.min(inner, if now then limit - d else d - (limit - EDGE))
end
game:GetService("RunService").Heartbeat:Connect(function()
	local now = script.Parent:GetAttribute("Detail") or 1
	if now ~= detail then
		detail = now
		parts:again()
	end
	parts:step(workspace.CurrentCamera.CFrame.Position, BUDGET, look)
end)
