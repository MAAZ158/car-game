-- Applies the settings that belong to no single controller (PHASE8_PLAN.md §10): sound group volumes (Music, Effects,
-- Engine), field of view, Low effects (bloom and sun rays off on this screen) and the left-handed layout of the
-- A-Chassis touch controls (mirrored left to right). Car sounds go to Engine, our own sounds in SoundService to Effects.
-- shortcut: the game has no music yet; the Music slider sets the "Music" SoundGroup, ready for it.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")

local Settings = require(script.Parent.Parent.Settings)

local player = Players.LocalPlayer
local SettingsController = {}

local groups: { [string]: SoundGroup } = {}

local function group(name: string): SoundGroup
	local g = SoundService:FindFirstChild(name) :: SoundGroup?
	if not g or not g:IsA("SoundGroup") then
		g = Instance.new("SoundGroup")
		g.Name = name
		g.Parent = SoundService
	end
	groups[name] = g :: SoundGroup
	return g :: SoundGroup
end

-- Mirrors every touch button of an A-Chassis Mobile frame (X -> 1 - X) when on ~= the frame's current state.
local function mirrorChassis(ui: Instance, on: boolean)
	local mobile = ui:FindFirstChild("Mobile")
	if not mobile or (mobile:GetAttribute("Mirrored") == true) == on then
		return
	end
	mobile:SetAttribute("Mirrored", on)
	-- Only the drive buttons (Tap/Tilt); Jump (get out) stays top right, clear of the mini map on the left.
	for _, b in mobile:GetDescendants() do
		if b:IsA("GuiObject") and b.Parent.Parent == mobile and (b.Parent.Name == "Tap" or b.Parent.Name == "Tilt") then
			local p = b.Position
			b.Position = UDim2.new(1 - p.X.Scale, -p.X.Offset, p.Y.Scale, p.Y.Offset)
			b.AnchorPoint = Vector2.new(1 - b.AnchorPoint.X, b.AnchorPoint.Y)
		end
	end
	-- Mirroring swaps the steer pair's order; swap them back so the left arrow stays on the left.
	local tap = mobile:FindFirstChild("Tap")
	local l, r = tap and tap:FindFirstChild("Left") :: GuiObject?, tap and tap:FindFirstChild("Right") :: GuiObject?
	if l and r then
		l.Position, r.Position = r.Position, l.Position
	end
end

function SettingsController.Start()
	local engine, effects, music = group("Engine"), group("Effects"), group("Music")
	local function toEngine(d: Instance)
		if d:IsA("Sound") then
			d.SoundGroup = engine
		end
	end
	local cars = workspace:WaitForChild("Cars", 30)
	if cars then
		cars.DescendantAdded:Connect(toEngine)
		for _, d in cars:GetDescendants() do
			toEngine(d)
		end
	end
	local function toEffects(d: Instance)
		if d:IsA("Sound") then
			d.SoundGroup = effects -- crash sound, steal alarm (clones keep it)
		end
	end
	SoundService.ChildAdded:Connect(toEffects)
	for _, d in SoundService:GetChildren() do
		toEffects(d)
	end

	local playerGui = player:WaitForChild("PlayerGui")
	Settings.OnChanged(function(s)
		music.Volume, effects.Volume, engine.Volume = s.MusicVolume, s.EffectsVolume, s.EngineVolume
		local camera = workspace.CurrentCamera
		if camera then
			camera.FieldOfView = s.FieldOfView
		end
		for _, e in Lighting:GetChildren() do
			-- Not DepthOfField: this would switch on the map's (off) and the showcase camera's (CarBeautyController's own)
			if e:IsA("BloomEffect") then
				e.Enabled = not s.LowEffects
			elseif e:IsA("SunRaysEffect") then
				e.Enabled = false -- a white veil over the whole screen when you drive towards the sun (owner, 2027-01-02)
			end
		end
		local ui = playerGui:FindFirstChild("A-Chassis Interface")
		if ui then
			mirrorChassis(ui, s.LeftHanded)
		end
	end)
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
		if workspace.CurrentCamera then
			workspace.CurrentCamera.FieldOfView = Settings.Get("FieldOfView")
		end
	end)
	playerGui.ChildAdded:Connect(function(ui)
		if ui.Name == "A-Chassis Interface" then
			ui:WaitForChild("Mobile", 5)
			mirrorChassis(ui, Settings.Get("LeftHanded"))
		end
	end)
end

return SettingsController
