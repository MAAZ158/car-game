--!nocheck
-- Ginmon: the furnished rooms are more than half of every building's triangles. Far from the camera they are hidden, and a plain warm block behind the
-- windows (RoomsFar) shows instead. Goes into ReplicatedStorage.Ginmon as a Script with RunContext = Client.
local CS = game:GetService("CollectionService")
local NEAR, FAR, SLICE = 330, 380, 60 -- show within, hide beyond (studs, to the building's middle), buildings per step
while true do
	local list = CS:GetTagged("GinRooms")
	for i, rooms in list do
		local far = rooms.Parent and rooms.Parent:FindFirstChild("RoomsFar")
		if far then
			local d = (rooms.Position - workspace.CurrentCamera.CFrame.Position).Magnitude
			if d < NEAR and rooms.Transparency ~= 0 then
				rooms.Transparency, far.Transparency = 0, 1
			elseif d > FAR and rooms.Transparency ~= 1 then
				rooms.Transparency, far.Transparency = 1, 0
			end
		end
		if i % SLICE == 0 then
			task.wait()
		end
	end
	task.wait(0.3)
end
