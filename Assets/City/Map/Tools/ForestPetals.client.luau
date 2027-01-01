--!nocheck
-- Forests: petals, leaves, mist and steam only from the few sources near the camera. Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client.
-- Needs the ModuleScript MapCells beside it.
local MapCells = require(script.Parent:WaitForChild("MapCells"))
local NEAR, MOST = 170, 7
local sources = MapCells.tagged("ForestPetals", function(p)
	return p.Position
end)
local on = {}
while true do
	local want = {}
	for _, q in sources:near(workspace.CurrentCamera.CFrame.Position, NEAR, MOST) do
		local e = q[2]:FindFirstChildOfClass("ParticleEmitter")
		if e then
			want[e] = true
			e.Enabled = true
		end
	end
	for e in on do
		if not want[e] then
			e.Enabled = false
		end
	end
	on = want
	task.wait(0.7)
end
