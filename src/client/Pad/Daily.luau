-- SORA Daily Challenges app (PHASE8_PLAN.md §8): your 3 challenges (ProgressService tracks them on the server),
-- with difficulty, progress, reward and a countdown to the next set. Rewards are paid automatically.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Challenges = require(ReplicatedStorage.Shared.Challenges)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Daily = { Name = "Daily Challenges", Icon = "🎯" }

local COLORS = { Easy = Color3.fromRGB(90, 210, 110), Medium = Color3.fromRGB(255, 190, 60), Hard = Color3.fromRGB(240, 80, 90) }

local ctx
local state: any = nil
local countdown: TextLabel? = nil

local function amount(def, n: number): string
	n = math.floor(n)
	return if def.Unit == "$" then Ui.money(n) elseif def.Unit then Ui.commas(n) .. " " .. def.Unit else tostring(n)
end

local function updateCountdown()
	if countdown and countdown.Parent and state then
		local left = math.max(0, math.floor(state.endsAt - workspace:GetServerTimeNow()))
		countdown.Text = ("New challenges in %s"):format(
			if left >= 3600 then ("%dh %02dm"):format(left // 3600, left % 3600 // 60) else ("%dm %02ds"):format(left // 60, left % 60))
	end
end

local function render()
	local page = ctx.page
	Ui.clear(page)
	countdown = nil
	if not state then
		return
	end
	countdown = Ui.header(page, "", ctx.rowHeight(), 0)
	countdown.Name = "Countdown"
	updateCountdown()
	local h = ctx.rowHeight() * 1.15
	for i, e in state.set do
		local def = Challenges.ById[e.id]
		if not def then
			continue
		end
		local row, text = Ui.row(page, h, i, 1)
		row.Name = "Challenge" .. i
		text.Size = UDim2.new(1, -20, 0.62, -4)
		local color = COLORS[def.Difficulty]:ToHex()
		text.Text = ('<font color="#%s"><b>%s</b></font>  ·  reward <b>%s</b>\n%s'):format(color, def.Difficulty,
			Ui.money(Config.Daily.Reward[def.Difficulty]), def.Text)
		local back = Instance.new("Frame")
		back.Name = "Bar"
		back.BackgroundColor3 = Color3.fromRGB(20, 16, 34)
		back.Position = UDim2.new(0, 10, 0.66, 0)
		back.Size = UDim2.new(1, -20, 0.26, 0)
		back.Parent = row
		Instance.new("UICorner", back).CornerRadius = UDim.new(0, 6)
		local fill = Instance.new("Frame")
		fill.Name = "Fill"
		fill.BackgroundColor3 = if e.done then Color3.fromRGB(70, 220, 110) else COLORS[def.Difficulty]
		fill.Size = UDim2.fromScale(math.clamp(e.progress / def.Goal, 0, 1), 1)
		fill.Parent = back
		Instance.new("UICorner", fill).CornerRadius = UDim.new(0, 6)
		local label = Ui.label(back, if e.done then "✓ Done, reward paid"
			else ("%s / %s"):format(amount(def, e.progress), amount(def, def.Goal)), 16)
		label.Name = "Progress"
		label.Size = UDim2.fromScale(1, 1)
		label.ZIndex = 2
	end
end

function Daily.Init(c)
	ctx = c
	Remotes.Progress.OnClientEvent:Connect(function(s)
		if typeof(s) == "table" and typeof(s.daily) == "table" then
			state = s.daily
			if ctx.current() == Daily then
				render()
			end
		end
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			if ctx.current() == Daily then
				updateCountdown()
			end
		end
	end)
end

function Daily.Show()
	render()
	Remotes.GetProgress:FireServer()
end

return Daily
