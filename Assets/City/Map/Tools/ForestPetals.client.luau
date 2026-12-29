--!nocheck
-- Sakura forests: petals fall only from the few crowns near the camera. Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client.
local CS = game:GetService("CollectionService")
local NEAR, MOST = 170, 7
while true do
	local at = workspace.CurrentCamera.CFrame.Position
	local list = {}
	for _, p in CS:GetTagged("ForestPetals") do
		table.insert(list, { (p.Position - at).Magnitude, p })
	end
	table.sort(list, function(a, b)
		return a[1] < b[1]
	end)
	for i, q in list do
		local e = q[2]:FindFirstChildOfClass("ParticleEmitter")
		if e then
			e.Enabled = i <= MOST and q[1] < NEAR
		end
	end
	task.wait(0.7)
end
