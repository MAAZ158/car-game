--!nocheck
-- Faint shafts of light under the floodlights (point 9 of Docs/REALISM.md: Roblox has no real volumetric light). Beams tagged "LightShaft" are shown at night,
-- only the nearest ones, fewer on phones and tablets. Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client.
local CS, Lighting = game:GetService("CollectionService"), game:GetService("Lighting")
local MOST, REACH = if game:GetService("UserInputService").TouchEnabled then 3 else 7, 420
while true do
	local t, list = Lighting.ClockTime, {}
	local night = t > 18 or t < 6
	local at = workspace.CurrentCamera.CFrame.Position
	for _, b in CS:GetTagged("LightShaft") do
		local a = b.Attachment1
		table.insert(list, { if a then (a.WorldPosition - at).Magnitude else math.huge, b })
	end
	table.sort(list, function(a, b)
		return a[1] < b[1]
	end)
	for i, q in list do
		-- from inside a shaft would only be a pale film over the screen
		q[2].Enabled = night and i <= MOST and q[1] < REACH and q[1] > 26
	end
	task.wait(0.5)
end
