-- Every RemoteEvent is declared here. The server creates them; clients wait for them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local NAMES = {
	"RequestTestCar", -- Phase 1 testing only; removed once the Phase 2 garage works
	"PickBeginnerCar", -- C->S carId: first-join beginner pick
	"SpawnOwnedCar", -- C->S carUuid: take an owned car out of your garage
	"OpenGarage", -- S->C list of { uuid, carId, out }: garage menu
	"Notify", -- S->C text: short message toast
}

local folder
if RunService:IsServer() then
	folder = ReplicatedStorage:FindFirstChild("Remotes") or Instance.new("Folder")
	folder.Name = "Remotes"
	for _, name in NAMES do
		if not folder:FindFirstChild(name) then
			local remote = Instance.new("RemoteEvent")
			remote.Name = name
			remote.Parent = folder
		end
	end
	folder.Parent = ReplicatedStorage
else
	folder = ReplicatedStorage:WaitForChild("Remotes")
end

local Remotes = {}
for _, name in NAMES do
	Remotes[name] = folder:WaitForChild(name)
end
return Remotes
