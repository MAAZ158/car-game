-- Starts every client controller: Init() on all first, then Start() on all. Mirrors Main.server.luau.
local controllers = {}
-- Roblox copies this script and its neighbours in one by one, in any order: wait for everything the controllers require
for _, name in { "CarDents", "Controllers", "FreeCam", "ListDialog", "Menus", "Pad", "Settings" } do
	script.Parent:WaitForChild(name)
end
for _, module in script.Parent.Controllers:GetChildren() do
	if module:IsA("ModuleScript") then
		table.insert(controllers, require(module))
	end
end
require(script.Parent.FreeCam) -- F7; no controller of its own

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
