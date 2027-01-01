--!nocheck
-- Looks at the frame rate of this screen and, when it stays low, lets small things and full trees begin nearer: attribute Detail of ReplicatedStorage.MapV2Client, 1 to 0.5.
-- FarHide and MountainTrees read it. Goes down quickly, up slowly, and never twice up to a level that was too much. Lock (attribute of the script, 0 = off) sets a fixed value for tests.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client.
local Run = game:GetService("RunService")
local home = script.Parent
local STEP, LEAST, LOW, GOOD = 0.1, 0.5, 42, 56 -- frames per second
if script:GetAttribute("Lock") == nil then
	script:SetAttribute("Lock", 0)
end
home:SetAttribute("Detail", 1)
local top, good, times = 1, 0, {}
Run.Heartbeat:Connect(function(dt)
	table.insert(times, dt)
end)
task.wait(12) -- the first seconds after joining say nothing
table.clear(times)
while true do
	task.wait(3)
	local lock = script:GetAttribute("Lock")
	local n = #times
	table.sort(times)
	local fps = if n > 20 then 1 / times[math.ceil(n * 0.6)] else nil -- single hitches don't count
	table.clear(times)
	local now = home:GetAttribute("Detail")
	if lock > 0 then
		now = math.clamp(lock, LEAST, 1)
	elseif fps and fps < LOW and now > LEAST then
		if good >= 20 then -- came back up and it was too much: stay below from now on
			top = math.max(LEAST, now - STEP)
		end
		now, good = math.max(LEAST, now - STEP), 0
	elseif fps and fps > GOOD then
		good += 1
		if good % 20 == 0 and now + STEP <= top + 0.001 then -- a good minute
			now = math.min(top, now + STEP)
		end
	else
		good = 0
	end
	now = math.floor(now * 10 + 0.5) / 10
	if now ~= home:GetAttribute("Detail") then
		home:SetAttribute("Detail", now)
	end
end
