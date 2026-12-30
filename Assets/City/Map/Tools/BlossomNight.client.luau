--!nocheck
-- All sakura regions, on this screen only: the blossom's colour follows the light. At night the game's blue light and longer exposure turned the crowns violet or
-- glaring white; here they get darker and warmer in small steps from sunset on, and full colour again in the morning. By day the lit side is a little calmer, too.
-- Goes into ReplicatedStorage.MapV2Client as a Script with RunContext = Client. Attributes, also while playing: On (true or false), Night (the colour at midnight).
local CS, Lighting = game:GetService("CollectionService"), game:GetService("Lighting")
local SLICE, STEPS = 250, 6 -- trees per frame; steps between day and night
if script:GetAttribute("On") == nil then
	script:SetAttribute("On", true)
end
if script:GetAttribute("Night") == nil then
	script:SetAttribute("Night", Color3.fromRGB(198, 168, 160))
end
local DAY = Color3.fromRGB(246, 242, 242)
local function tint(p, by)
	local s = p:FindFirstChildOfClass("SurfaceAppearance")
	if s then
		-- each look's own tint, as built, kept on it: a weak table forgets instances, then the darkened tint was darkened again
		local c = s:GetAttribute("OwnTint")
		if not c then
			c = s.Color
			s:SetAttribute("OwnTint", c)
		end
		s.Color = Color3.new(c.R * by.R, c.G * by.G, c.B * by.B)
	end
end
local function wanted()
	if script:GetAttribute("On") ~= true then
		return Color3.new(1, 1, 1)
	end
	local t = Lighting.ClockTime
	local day = math.clamp(math.min(t - 5.6, 18.6 - t) / 1.2, 0, 1)
	return script:GetAttribute("Night"):Lerp(DAY, math.floor(day * STEPS + 0.5) / STEPS)
end
local now = wanted()
CS:GetInstanceAddedSignal("SakuraBlossom"):Connect(function(p)
	task.defer(tint, p, now) -- streamed in later; its look arrives with it
end)
local done
while true do
	now = wanted()
	if now ~= done then
		done = now
		for i, p in CS:GetTagged("SakuraBlossom") do
			tint(p, now)
			if i % SLICE == 0 then
				task.wait()
			end
		end
	end
	task.wait(1)
end
