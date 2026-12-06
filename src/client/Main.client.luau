-- Starts every client controller: Init() on all first, then Start() on all. Mirrors Main.server.luau.
local controllers = {}
local folder = script.Parent:FindFirstChild("Controllers") -- may not exist until the first controller is added
if folder then
	for _, module in folder:GetChildren() do
		if module:IsA("ModuleScript") then
			table.insert(controllers, require(module))
		end
	end
end

for _, controller in controllers do
	if controller.Init then
		controller.Init()
	end
end
for _, controller in controllers do
	if controller.Start then
		task.spawn(controller.Start)
	end
end
