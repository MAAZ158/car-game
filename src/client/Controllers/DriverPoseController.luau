-- Low sitting pose in the mesh cars (SeatOffset attribute, tools/BuildCars.luau): legs stretched to the front, back
-- leaning, head upright. With Roblox's own sitting pose the feet come through the floor of a low car and hats through
-- its roof. Each client poses every driver it sees, after the animations of that frame, so nothing is sent or stored.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local DriverPoseController = {}

-- [TUNE] degrees about each joint's X axis. Roblox's own pose is hip 90, knee -90, the rest 0.
-- Waist: + leans back. Hip: + lifts the thigh to the front. Knee: - bends the shin back down.
local POSE = { Waist = 15, Neck = -15, LeftHip = 105, RightHip = 105, LeftKnee = -20, RightKnee = -20 }

local TURN = {}
for name, degrees in POSE do
	TURN[name] = CFrame.Angles(math.rad(degrees), 0, 0)
end

-- In a car with the HideHats attribute (roof too low for one) these are hidden while driving. Hair stays.
local HATS = { [Enum.AccessoryType.Hat] = true, [Enum.AccessoryType.Shoulder] = true, [Enum.AccessoryType.Back] = true,
	[Enum.AccessoryType.Unknown] = true }

type Pose = { character: Model, joints: { [Instance]: CFrame }, hats: { BasePart } }
local posed: { [Player]: Pose } = {}

-- The joints are Motor6Ds, or AnimationConstraints on newer avatars: same names, same Transform. None on R6.
local function jointsOf(character: Model): { [Instance]: CFrame }
	local joints = {}
	for _, d in character:GetDescendants() do
		if TURN[d.Name] and (d:IsA("Motor6D") or d:IsA("AnimationConstraint")) then
			joints[d] = TURN[d.Name]
		end
	end
	return joints
end

local function hatsOf(character: Model): { BasePart }
	local hats = {}
	for _, a in character:GetChildren() do
		local handle = a:IsA("Accessory") and HATS[a.AccessoryType] and a:FindFirstChild("Handle")
		if handle and handle:IsA("BasePart") then
			table.insert(hats, handle)
		end
	end
	return hats
end

local function meshCar(character: Model?): Instance?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local seat = humanoid and humanoid.SeatPart
	local car = seat and seat:IsA("VehicleSeat") and seat.Parent
	return if car and car:GetAttribute("SeatOffset") ~= nil then car else nil
end

local function release(player: Player)
	for joint in posed[player].joints do
		(joint :: any).Transform = CFrame.identity -- the next animation frame takes over
	end
	for _, hat in posed[player].hats do
		hat.LocalTransparencyModifier = 0
	end
	posed[player] = nil
end

function DriverPoseController.Start()
	Players.PlayerRemoving:Connect(function(player)
		posed[player] = nil
	end)
	RunService.PreSimulation:Connect(function() -- runs after the animations have set Transform
		for _, player in Players:GetPlayers() do
			local character = player.Character
			local pose = posed[player]
			if pose and pose.character ~= character then
				posed[player], pose = nil, nil
			end
			local car = meshCar(character)
			if car then
				if not pose or next(pose.joints) == nil then -- a character can stream in after its driver sat down
					pose = {
						character = character :: Model,
						joints = jointsOf(character :: Model),
						hats = if car:GetAttribute("HideHats") then hatsOf(character :: Model) else {},
					}
					posed[player] = pose
				end
				for joint, turn in (pose :: Pose).joints do
					(joint :: any).Transform = turn
				end
				for _, hat in (pose :: Pose).hats do -- every frame: the camera script resets it for the own character
					hat.LocalTransparencyModifier = 1
				end
			elseif pose then
				release(player)
			end
		end
	end)
end

return DriverPoseController
