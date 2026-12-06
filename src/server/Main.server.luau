-- Starts every service: Init() on all first, then Start() on all.
local services = {}
for _, module in script.Parent.Services:GetChildren() do
	if module:IsA("ModuleScript") then
		table.insert(services, require(module))
	end
end

for _, service in services do
	if service.Init then
		service.Init()
	end
end
for _, service in services do
	if service.Start then
		task.spawn(service.Start)
	end
end
