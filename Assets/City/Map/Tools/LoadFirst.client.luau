--!nocheck
-- Once, after joining: a dark screen until the models and pictures of the forests are downloaded, the trees stand ready in their store and the ground around the player is there
-- (owner, 1 Jan 2027: first load, then play). Behind the screen every tree model is drawn once before the camera, so that the graphics card has it too.
-- The whole map cannot be loaded beforehand: more than half a million parts, a phone would crash. Streaming goes on for houses and roads.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes: On (false = no screen), Most (seconds, then the game begins anyway).
local RS, Run, Players, Content = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("Players"), game:GetService("ContentProvider")
for name, value in { On = true, Most = 25 } do
	if script:GetAttribute(name) == nil then
		script:SetAttribute(name, value)
	end
end
if not script:GetAttribute("On") then
	return
end
local began = os.clock()
local player = Players.LocalPlayer
local gui = Instance.new("ScreenGui")
gui.Name, gui.DisplayOrder, gui.IgnoreGuiInset, gui.ResetOnSpawn = "LoadFirst", 10000, true, false
local back = Instance.new("Frame")
back.Size, back.BackgroundColor3, back.BorderSizePixel, back.Active, back.Parent = UDim2.fromScale(1, 1), Color3.fromRGB(13, 14, 22), 0, true, gui
local text = Instance.new("TextLabel")
text.AnchorPoint, text.Position, text.Size, text.BackgroundTransparency = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.48), UDim2.new(0.8, 0, 0, 34), 1
text.Font, text.TextSize, text.TextColor3, text.Text, text.Parent = Enum.Font.GothamBold, 24, Color3.fromRGB(240, 232, 218), "Loading the city", back
local line = Instance.new("Frame")
line.AnchorPoint, line.Position, line.Size, line.BackgroundColor3, line.BorderSizePixel, line.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.55), UDim2.new(0.4, 0, 0, 4), Color3.fromRGB(50, 52, 66), 0, back
local bar = Instance.new("Frame")
bar.Size, bar.BackgroundColor3, bar.BorderSizePixel, bar.Parent = UDim2.fromScale(0, 1), Color3.fromRGB(255, 176, 92), 0, line
gui.Parent = player:WaitForChild("PlayerGui")
local function left()
	return script:GetAttribute("Most") - (os.clock() - began)
end
local steps, done = 4, 0
local function part(share) -- share of the step that is running
	bar.Size = UDim2.fromScale(math.clamp((done + share) / steps, 0, 1), 1)
end
-- 1. models and pictures
local kit = RS:WaitForChild("TreeKit", 10)
local list = if kit then kit:GetDescendants() else {}
local corn = RS:FindFirstChild("FarmCorn")
for _, x in if corn then corn:GetDescendants() else {} do
	table.insert(list, x)
end
local loaded, ready = 0, #list == 0
task.spawn(function()
	pcall(function()
		for i = 1, #list, 12 do
			Content:PreloadAsync(table.move(list, i, math.min(i + 11, #list), 1, {}))
			loaded = math.min(i + 11, #list)
		end
	end)
	ready = true
end)
while not ready and left() > 6 do
	part(loaded / math.max(#list, 1))
	task.wait()
end
done = 1
-- 2. the store of trees
local trees = script.Parent:WaitForChild("MountainTrees", 5)
while trees and not trees:GetAttribute("Ready") and left() > 4 do
	part(0.5)
	task.wait()
end
done = 2
-- 3. the ground around the player
while left() > 3 do
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if root then
		local rays = RaycastParams.new()
		rays.FilterType, rays.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, { player.Character }
		if game:IsLoaded() and workspace:Raycast(root.Position + Vector3.yAxis * 4, Vector3.yAxis * -60, rays) then
			break
		end
	end
	part(0.5)
	task.wait(0.1)
end
done = 3
-- 4. draw each model once, behind the screen
local show = Instance.new("Folder")
show.Name, show.Parent = "LoadFirst", workspace
local models = {}
for _, m in if kit then kit:GetChildren() else {} do
	if m:IsA("Model") then
		local c = m:Clone()
		for _, p in c:GetDescendants() do
			if p:IsA("BasePart") then
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			end
		end
		c.Parent = show
		table.insert(models, c)
	end
end
local from = os.clock()
while os.clock() - from < 1.5 and left() > 0 do
	local cam = workspace.CurrentCamera.CFrame
	for i, m in models do
		m:PivotTo(cam * CFrame.new((i - #models / 2) * 7, -25, -75))
	end
	part((os.clock() - from) / 1.5)
	Run.PreRender:Wait()
end
show:Destroy()
part(1)
for i = 1, 20 do
	back.BackgroundTransparency, text.TextTransparency, line.BackgroundTransparency, bar.BackgroundTransparency = i / 20, i / 20, i / 20, i / 20
	task.wait(0.02)
end
gui:Destroy()
script:SetAttribute("Took", math.floor((os.clock() - began) * 10) / 10)
