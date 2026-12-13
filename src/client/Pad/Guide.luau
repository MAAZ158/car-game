-- SORA Guide app (PHASE9_PLAN.md §1): simple, visual how-to pages for every mechanic. Topics and texts live in
-- shared/Guides.luau; every number is filled from Config / CarCatalog when a page opens. Diagrams are drawn from
-- frames (no images). "New" pill per topic until opened (data GuideSeen, via SeenGuide).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local Guides = require(ReplicatedStorage.Shared.Guides)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Settings = require(script.Parent.Parent.Settings)
local Ui = require(script.Parent.Ui)

local Guide = { Name = "Guide", Icon = "📖" }

local ctx
local tab = "Start"
local openTopic: Guides.Topic? = nil

local RARITIES = { "Stock", "Street", "Sport", "Super", "Hyper" }
local WHITE, DIM = Color3.new(1, 1, 1), Color3.fromRGB(170, 170, 190)
local GREEN, RED, GOLD = Color3.fromRGB(60, 220, 110), Color3.fromRGB(255, 80, 90), Color3.fromRGB(255, 190, 40)

local function isNew(t: Guides.Topic): boolean
	return not t.Soon and (Settings.GuideSeen[t.Id] or 0) < t.Version
end

function Guide.Badge(): string?
	if not Settings.Loaded then
		return nil
	end
	for _, t in Guides.Topics do
		if isNew(t) then
			return "New"
		end
	end
	return nil
end

-- Sizes from SORA's row height (62-88 px), so text stays readable on a phone and isn't huge on PC.
local function h(): number
	return ctx.rowHeight()
end
local function textSize(): number
	return math.clamp(math.floor(h() * 0.25), 15, 21)
end

local function corner(g: GuiObject, r: number?)
	Instance.new("UICorner", g).CornerRadius = if r then UDim.new(r, 0) else UDim.new(0, 10)
end

local function stroke(g: GuiObject, color: Color3, thickness: number?)
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thickness or 2
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = g
end

-- A fixed-size text that wraps and grows downward (paragraphs).
local function para(parent: Instance, text: string, size: number?, color: Color3?): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.Font = Enum.Font.GothamMedium
	l.TextSize = size or textSize()
	l.TextColor3 = color or WHITE
	l.TextWrapped = true
	l.RichText = true
	l.TextXAlignment = Enum.TextXAlignment.Left
	l.TextYAlignment = Enum.TextYAlignment.Top
	l.AutomaticSize = Enum.AutomaticSize.Y
	l.Size = UDim2.new(1, 0, 0, 0)
	l.Text = text
	l.Parent = parent
	return l
end

local function box(parent: Instance, color: Color3, size: UDim2, pos: UDim2?): Frame
	local f = Instance.new("Frame")
	f.BackgroundColor3 = color
	f.BorderSizePixel = 0
	f.Size = size
	f.Position = pos or UDim2.new()
	f.Parent = parent
	return f
end

local function scaledText(parent: Instance, text: string, size: UDim2, pos: UDim2?, maxSize: number?, color: Color3?): TextLabel
	local l = Ui.label(parent, text, maxSize or 20)
	l.Size = size
	l.Position = pos or UDim2.new()
	l.TextColor3 = color or WHITE
	return l
end

-- The diagram card every drawing sits in (height in px).
local function diagramCard(order: number, height: number, title: string): Frame
	local card = box(ctx.page, Ui.CARD, UDim2.new(1, -10, 0, height), nil)
	card.Name = "Diagram"
	card.LayoutOrder = order
	corner(card)
	stroke(card, Ui.ACCENT, 1)
	local t = scaledText(card, title, UDim2.new(1, -20, 0, math.floor(h() * 0.32)), UDim2.fromOffset(10, 6), 18, Ui.ACCENT)
	t.TextXAlignment = Enum.TextXAlignment.Left
	local body = box(card, Ui.CARD, UDim2.new(1, -20, 1, -math.floor(h() * 0.32) - 16), UDim2.fromOffset(10, math.floor(h() * 0.32) + 10))
	body.Name = "Body"
	body.BackgroundTransparency = 1
	return body
end

local function money(n: number): string
	return Ui.money(n)
end

local DIAGRAMS: { [string]: (order: number) -> () } = {}

-- Key caps with what they do.
function DIAGRAMS.keys(order)
	local keys = {
		{ "W A S D", "Drive" }, { "Shift", "Drift" }, { "R", "Flip" }, { "E", "Get in / Garage" }, { "F", "Steal" },
		{ Config.Pad.Key, "SORA" }, { Config.Map.BigMapKey, "Big map" }, { "G", "Contracts" }, { "J", "Join chase" },
		{ "📱", "Phone: screen buttons" },
	}
	local cell = math.floor(h() * 0.95)
	local body = diagramCard(order, cell * 2 + 8 + math.floor(h() * 0.32) + 18, "Keys")
	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.new(0.2, -6, 0, cell)
	grid.CellPadding = UDim2.fromOffset(6, 8)
	grid.Parent = body
	for _, k in keys do
		local c = box(body, Ui.CARD, UDim2.new(), nil)
		c.BackgroundTransparency = 1
		local cap = box(c, Color3.fromRGB(22, 18, 40), UDim2.new(1, -8, 0.58, 0), UDim2.fromOffset(4, 0))
		corner(cap, 0.18)
		stroke(cap, Ui.ACCENT, 2)
		scaledText(cap, k[1], UDim2.new(1, -8, 1, -6), UDim2.fromOffset(4, 3), 26)
		scaledText(c, k[2], UDim2.new(1, 0, 0.38, 0), UDim2.fromScale(0, 0.62), 15, DIM)
	end
end

-- Rarity chips (how many cars of each).
function DIAGRAMS.rarities(order)
	local body = diagramCard(order, math.floor(h() * 1.3), "Rarities: rare = hard to get")
	for i, r in RARITIES do
		local n = 0
		for _, car in CarCatalog do
			if car.Rarity == r then
				n += 1
			end
		end
		local chip = box(body, Color3.fromRGB(22, 18, 40), UDim2.new(0.2, -6, 1, 0), UDim2.new((i - 1) * 0.2, 3, 0, 0))
		corner(chip)
		stroke(chip, Ui.RARITY[r], 2)
		scaledText(chip, r, UDim2.new(1, -6, 0.5, 0), UDim2.fromOffset(3, 2), 20, Ui.RARITY[r])
		scaledText(chip, ("%d car%s"):format(n, if n == 1 then "" else "s"), UDim2.new(1, -6, 0.4, 0), UDim2.fromScale(0, 0.55), 15, DIM)
	end
end

-- How often each rarity spawns (Config.RarityWeights).
function DIAGRAMS.chances(order)
	local total = 0
	for _, r in RARITIES do
		total += Config.RarityWeights[r] or 0
	end
	local row = math.floor(h() * 0.42)
	local body = diagramCard(order, row * 5 + 4 * 6 + math.floor(h() * 0.32) + 18, "How often each kind appears")
	for i, r in RARITIES do
		local share = (Config.RarityWeights[r] or 0) / math.max(total, 1)
		local y = (i - 1) * (row + 6)
		scaledText(body, r, UDim2.new(0.22, -6, 0, row), UDim2.fromOffset(0, y), 18, Ui.RARITY[r]).TextXAlignment = Enum.TextXAlignment.Left
		local track = box(body, Color3.fromRGB(22, 18, 40), UDim2.new(0.6, 0, 0, row), UDim2.new(0.22, 0, 0, y))
		corner(track, 0.3)
		local fill = box(track, Ui.RARITY[r], UDim2.fromScale(math.max(share, 0.02), 1), nil)
		corner(fill, 0.3)
		scaledText(body, ("%d%%"):format(math.round(share * 100)), UDim2.new(0.18, -4, 0, row), UDim2.new(0.82, 4, 0, y), 18)
	end
end

-- The unlock bar for each rarity: the green zone's real width (Config.Steal.UnlockZone).
function DIAGRAMS.unlock(order)
	local row = math.floor(h() * 0.42)
	local body = diagramCard(order, row * 5 + 4 * 6 + math.floor(h() * 0.32) + 18, "Press in the green zone!")
	for i, r in RARITIES do
		local y = (i - 1) * (row + 6)
		scaledText(body, r, UDim2.new(0.22, -6, 0, row), UDim2.fromOffset(0, y), 18, Ui.RARITY[r]).TextXAlignment = Enum.TextXAlignment.Left
		local bar = box(body, Color3.fromRGB(60, 30, 40), UDim2.new(0.78, 0, 0, row), UDim2.new(0.22, 0, 0, y))
		corner(bar, 0.25)
		local zone = Config.Steal.UnlockZone[r] or 0.1
		local green = box(bar, GREEN, UDim2.fromScale(zone, 1), UDim2.fromScale(0.62 - zone / 2, 0))
		corner(green, 0.25)
		box(bar, WHITE, UDim2.new(0, 3, 1, 4), UDim2.new(0.3 + i * 0.05, 0, 0, -2)).Name = "Marker"
	end
end

-- Chase timeline (0:00 -> chasers stop -> deadlines) and phase 1 -> phase 2.
function DIAGRAMS.chase(order)
	local marks = {}
	local function mark(t: number, text: string)
		for _, m in marks do
			if m.t == t then
				m.text ..= "\n" .. text
				return
			end
		end
		table.insert(marks, { t = t, text = text })
	end
	mark(0, "Chase starts")
	mark(Config.Chase.MaxDuration, "Chasers stop")
	mark(Config.Steal.DeliverTime, "Car must be home")
	mark(Config.Steal.DeliverTimeRare, "Super / Hyper must be home")
	local last = math.max(Config.Steal.DeliverTimeRare, Config.Chase.MaxDuration, Config.Steal.DeliverTime)
	local line = math.floor(h() * 1.5)
	local body = diagramCard(order, line + math.floor(h() * 0.32) + 18, "Chase timeline")
	local axis = box(body, Ui.ACCENT, UDim2.new(0.84, 0, 0, 4), UDim2.new(0.08, 0, 0, math.floor(line * 0.35)))
	corner(axis, 1)
	for _, m in marks do
		local x = 0.08 + 0.84 * (m.t / last)
		local dot = box(body, if m.t == 0 then GREEN else RED, UDim2.fromOffset(16, 16), UDim2.new(x, -8, 0, math.floor(line * 0.35) - 6))
		corner(dot, 1)
		scaledText(body, ("%d:%02d"):format(m.t // 60, m.t % 60), UDim2.new(0.2, 0, 0, math.floor(line * 0.25)),
			UDim2.new(x - 0.1, 0, 0, 0), 18, GOLD)
		scaledText(body, m.text, UDim2.new(0.28, 0, 0, math.floor(line * 0.45)), UDim2.new(math.clamp(x - 0.14, 0, 0.72), 0, 0, math.floor(line * 0.52)), 14, DIM)
	end

	-- Phase 1 -> phase 2.
	local ph = math.floor(h() * 1.5)
	local body2 = diagramCard(order + 1, ph + math.floor(h() * 0.32) + 18, "Phase 1 → Phase 2")
	local function phase(x: number, title: string, hp: number, line2: string, color: Color3)
		local card = box(body2, Color3.fromRGB(22, 18, 40), UDim2.new(0.44, 0, 1, 0), UDim2.fromScale(x, 0))
		corner(card)
		stroke(card, color, 2)
		scaledText(card, title, UDim2.new(1, -10, 0.28, 0), UDim2.fromOffset(5, 4), 18, color)
		local bar = box(card, Color3.fromRGB(60, 30, 40), UDim2.new(0.86, 0, 0.16, 0), UDim2.fromScale(0.07, 0.34))
		corner(bar, 0.4)
		corner(box(bar, color, UDim2.fromScale(hp / Config.Chase.StolenCarHP, 1), nil), 0.4)
		scaledText(card, ("%d HP"):format(hp), UDim2.new(1, -10, 0.18, 0), UDim2.new(0, 5, 0.52, 0), 16)
		scaledText(card, line2, UDim2.new(1, -10, 0.26, 0), UDim2.new(0, 5, 0.71, 0), 14, DIM)
	end
	phase(0, "1. Ram the thief", Config.Chase.StolenCarHP, "At 0 HP the top rammer gets the car", RED)
	scaledText(body2, "→", UDim2.new(0.12, 0, 1, 0), UDim2.fromScale(0.44, 0), 34, Ui.ACCENT)
	phase(0.56, "2. Last chance", Config.Chase.Phase2HP,
		("Owner wins it back with %d rams"):format(Config.Chase.OwnerHitsToRecover), GOLD)
end

-- Normal vs Hot contracts.
function DIAGRAMS.contracts(order)
	local lo, hi = math.huge, 0
	for _, pay in Config.Contracts.Pay do
		lo, hi = math.min(lo, pay), math.max(hi, pay)
	end
	local m = Config.Contracts.HotMultiplier
	local hh = math.floor(h() * 1.7)
	local body = diagramCard(order, hh + math.floor(h() * 0.32) + 18, "Normal or Hot?")
	local function card(x: number, title: string, color: Color3, lines: { string })
		local c = box(body, Color3.fromRGB(22, 18, 40), UDim2.new(0.48, 0, 1, 0), UDim2.fromScale(x, 0))
		corner(c)
		stroke(c, color, 2)
		scaledText(c, title, UDim2.new(1, -10, 0.26, 0), UDim2.fromOffset(5, 4), 22, color)
		scaledText(c, table.concat(lines, "\n"), UDim2.new(1, -14, 0.68, 0), UDim2.new(0, 7, 0.3, 0), 17)
	end
	card(0, "🟢 Normal", GREEN, { ("Pay %s – %s"):format(money(lo), money(hi)), "Safe: no ramming" })
	card(0.52, "🔥 Hot", RED, { ("Pay %s – %s"):format(money(lo * m), money(hi * m)),
		("%d HP · anyone can ram you"):format(Config.Contracts.HotHP) })
end

-- What each car makes and how far to drive to collect.
function DIAGRAMS.earnings(order)
	local e = Config.CarEarnings
	local rows = { { "Beginner", "First car", Ui.ACCENT } }
	for _, r in RARITIES do
		table.insert(rows, { r, r, Ui.RARITY[r] })
	end
	local row = math.floor(h() * 0.4)
	local body = diagramCard(order, (row + 4) * (#rows + 1) + math.floor(h() * 0.32) + 18, "What cars make")
	local function line(y: number, a: string, b: string, c: string, color: Color3, head: boolean?)
		local col = if head then DIM else WHITE
		scaledText(body, a, UDim2.new(0.28, 0, 0, row), UDim2.fromOffset(0, y), 17, color).TextXAlignment = Enum.TextXAlignment.Left
		scaledText(body, b, UDim2.new(0.36, 0, 0, row), UDim2.new(0.28, 0, 0, y), 17, col)
		scaledText(body, c, UDim2.new(0.36, 0, 0, row), UDim2.new(0.64, 0, 0, y), 17, col)
	end
	line(0, "Car", ("Every %s"):format(Guides.Fill("{CarEarnings.Tick:time}")), "Drive to collect", DIM, true)
	for i, r in rows do
		line(i * (row + 4), r[2], "+" .. money(e.PerTick[r[1]] or 0), Ui.commas(e.CollectDistance[r[1]] or 0) .. " studs", r[3])
	end
end

-- List -> buy -> tax, with an example price.
function DIAGRAMS.sale(order)
	local price = 10000 -- an example, not a rule
	local tax = math.floor(price * Config.Economy.SalesTax)
	local hh = math.floor(h() * 1.2)
	local body = diagramCard(order, hh + math.floor(h() * 0.32) + 18, "Example: you sell a car for " .. money(price))
	local steps = {
		{ "🏷️ You list it", money(price), Ui.ACCENT },
		{ "🧾 Tax " .. Guides.Fill("{Economy.SalesTax:pct}"), "−" .. money(tax), RED },
		{ "💰 You get", money(price - tax), GREEN },
	}
	for i, s in steps do
		local x = (i - 1) * 0.35
		local c = box(body, Color3.fromRGB(22, 18, 40), UDim2.new(0.28, 0, 1, 0), UDim2.fromScale(x, 0))
		corner(c)
		stroke(c, s[3], 2)
		scaledText(c, s[1], UDim2.new(1, -8, 0.45, 0), UDim2.fromOffset(4, 4), 16, DIM)
		scaledText(c, s[2], UDim2.new(1, -8, 0.45, 0), UDim2.new(0, 4, 0.5, 0), 22, s[3])
		if i < #steps then
			scaledText(body, "→", UDim2.new(0.07, 0, 1, 0), UDim2.fromScale(x + 0.28, 0), 30, Ui.ACCENT)
		end
	end
end

-- Floors and displays: what's free, what each display and floor costs (Config.Upgrades).
function DIAGRAMS.displays(order)
	local u = Config.Upgrades
	local row = math.floor(h() * 0.55)
	local body = diagramCard(order, (row + 6) * u.MaxFloors + math.floor(h() * 0.32) + 18,
		"Your showroom: floors and displays (more floors coming soon)")
	for f = 1, u.MaxFloors do
		local y = (u.MaxFloors - f) * (row + 6) -- floor 1 at the bottom
		local floorPrice = u.FloorPrices[f] or 0
		scaledText(body, if floorPrice == 0 then ("Floor %d"):format(f) else ("Floor %d\n%s"):format(f, money(floorPrice)),
			UDim2.new(0.2, -6, 0, row), UDim2.fromOffset(0, y), 16, if f == 1 then GREEN else GOLD)
		for d = 1, u.DisplaysPerFloor do
			local n = (f - 1) * u.DisplaysPerFloor + d
			local free = n <= u.StartDisplays
			local cell = box(body, Color3.fromRGB(22, 18, 40), UDim2.new(0.2, -6, 0, row), UDim2.new(0.2 * d, 0, 0, y))
			corner(cell)
			stroke(cell, if free then GREEN else Ui.ACCENT, if free then 2 else 1)
			scaledText(cell, if free then "🚗 Free" else money(u.DisplayPrices[n] or 0), UDim2.new(1, -6, 1, -4),
				UDim2.fromOffset(3, 2), 16, if free then GREEN else WHITE)
		end
	end
end

-- The three daily rewards.
function DIAGRAMS.daily(order)
	local hh = math.floor(h() * 1.1)
	local body = diagramCard(order, hh + math.floor(h() * 0.32) + 18, "Rewards")
	for i, d in { { "Easy", GREEN }, { "Medium", GOLD }, { "Hard", RED } } do
		local c = box(body, Color3.fromRGB(22, 18, 40), UDim2.new(0.32, 0, 1, 0), UDim2.fromScale((i - 1) * 0.34, 0))
		corner(c)
		stroke(c, d[2], 2)
		scaledText(c, d[1], UDim2.new(1, -8, 0.42, 0), UDim2.fromOffset(4, 4), 18, d[2])
		scaledText(c, money(Config.Daily.Reward[d[1]] or 0), UDim2.new(1, -8, 0.46, 0), UDim2.new(0, 4, 0.48, 0), 24)
	end
end

local render: () -> ()

local function showTopic(t: Guides.Topic)
	openTopic = t
	ctx.page.CanvasPosition = Vector2.zero
	render()
end

local function renderList()
	local page = ctx.page
	local rh = h()
	-- Tabs.
	local bar = box(page, Ui.BG, UDim2.new(1, -10, 0, math.floor(rh * 0.62)), nil)
	bar.Name = "Tabs"
	bar.BackgroundTransparency = 1
	bar.LayoutOrder = 0
	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.Padding = UDim.new(0, 6)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = bar
	for i, tb in Guides.Tabs do
		local newCount = 0
		for _, t in Guides.Topics do
			if t.Tab == tb.Id and isNew(t) then
				newCount += 1
			end
		end
		local b = Ui.button(bar, ("%s %s"):format(tb.Icon, tb.Name), if tb.Id == tab then Ui.ACCENT else Ui.CARD, 18)
		b.Name = "Tab" .. tb.Id
		b.LayoutOrder = i
		b.Size = UDim2.new(1 / #Guides.Tabs, -5, 1, 0)
		if tb.Id == tab then
			b.TextColor3 = Ui.BG
		end
		if newCount > 0 then
			local dot = box(b, RED, UDim2.fromOffset(10, 10), UDim2.new(1, -8, 0, -2))
			dot.Name = "NewDot"
			corner(dot, 1)
		end
		b.Activated:Connect(function()
			tab = tb.Id
			render()
		end)
	end

	-- Topic cards, two per row.
	local grid = box(page, Ui.BG, UDim2.new(1, -10, 0, 0), nil)
	grid.Name = "Topics"
	grid.BackgroundTransparency = 1
	grid.AutomaticSize = Enum.AutomaticSize.Y
	grid.LayoutOrder = 1
	local layout = Instance.new("UIGridLayout")
	layout.CellSize = UDim2.new(0.5, -5, 0, math.floor(rh * 0.95))
	layout.CellPadding = UDim2.fromOffset(10, 10)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = grid
	for i, t in Guides.Topics do
		if t.Tab ~= tab then
			continue
		end
		local color = t.Color or Ui.ACCENT
		local card = Ui.button(grid, "", if t.Soon then Color3.fromRGB(40, 36, 56) else Ui.CARD, 18)
		card.Name = "Topic" .. t.Id
		card.LayoutOrder = i
		stroke(card, color, if t.Soon then 1 else 2)
		local icon = scaledText(card, t.Icon, UDim2.new(0.26, 0, 0.8, 0), UDim2.fromScale(0.02, 0.1), 44)
		icon.TextTransparency = if t.Soon then 0.4 else 0
		local title = scaledText(card, t.Title, UDim2.new(0.66, 0, 0.62, 0), UDim2.fromScale(0.3, 0.08), 21,
			if t.Soon then DIM else WHITE)
		title.TextXAlignment = Enum.TextXAlignment.Left
		local sub = scaledText(card, if t.Soon then "Coming soon" else "Tap to learn", UDim2.new(0.66, 0, 0.26, 0),
			UDim2.fromScale(0.3, 0.68), 15, if t.Soon then GOLD else DIM)
		sub.TextXAlignment = Enum.TextXAlignment.Left
		sub.Font = Enum.Font.Gotham
		if isNew(t) then
			local pill = Ui.label(card, "NEW", 14)
			pill.Name = "NewPill"
			pill.BackgroundTransparency = 0
			pill.BackgroundColor3 = RED
			pill.AnchorPoint = Vector2.new(1, 1) -- bottom right, beside the short sub line: long titles stay clear
			pill.Size = UDim2.new(0.2, 0, 0.26, 0)
			pill.Position = UDim2.new(1, -6, 1, -6)
			corner(pill, 0.4)
		end
		card.Activated:Connect(function()
			showTopic(t)
		end)
	end
end

local function renderTopic(t: Guides.Topic)
	if isNew(t) then -- seen once its page shows (a card tap or SORA opening straight on it)
		Settings.GuideSeen[t.Id] = t.Version
		Remotes.SeenGuide:FireServer(t.Id)
		ctx.badgeChanged()
	end
	local page = ctx.page
	local rh = h()
	local color = t.Color or Ui.ACCENT
	local back = Ui.button(page, "‹ All guides", Ui.CARD, 18)
	back.Name = "AllGuides"
	back.Size = UDim2.new(0, math.floor(rh * 2.2), 0, math.floor(rh * 0.5))
	back.LayoutOrder = 0
	back.Activated:Connect(function()
		openTopic = nil
		ctx.page.CanvasPosition = Vector2.zero
		render()
	end)

	-- Hero: big icon and title on the topic's colour.
	local hero = box(page, Ui.BG:Lerp(color, 0.22), UDim2.new(1, -10, 0, math.floor(rh * 1.25)), nil)
	hero.Name = "Hero"
	hero.LayoutOrder = 1
	corner(hero, 0.12)
	stroke(hero, color, 3)
	scaledText(hero, t.Icon, UDim2.new(0.2, 0, 0.84, 0), UDim2.fromScale(0.02, 0.08), 72)
	local title = scaledText(hero, t.Title, UDim2.new(0.74, 0, if t.Soon then 0.5 else 0.7, 0), UDim2.fromScale(0.24, 0.12), 34)
	title.Font = Enum.Font.GothamBlack
	title.TextXAlignment = Enum.TextXAlignment.Left
	if t.Soon then
		local soon = scaledText(hero, "🔜 Coming soon", UDim2.new(0.74, 0, 0.26, 0), UDim2.fromScale(0.24, 0.64), 20, GOLD)
		soon.TextXAlignment = Enum.TextXAlignment.Left
		local teaser = para(page, Guides.Fill(t.Soon), textSize() + 1, WHITE)
		teaser.Name = "Teaser"
		teaser.Size = UDim2.new(1, -10, 0, 0)
		teaser.LayoutOrder = 2
		return
	end

	-- Steps: a numbered circle and a short sentence each.
	local circle = math.floor(rh * 0.46)
	for i, step in t.Steps or {} do
		local row = box(page, Ui.CARD, UDim2.new(1, -10, 0, 0), nil)
		row.Name = "Step" .. i
		row.LayoutOrder = 1 + i
		row.AutomaticSize = Enum.AutomaticSize.Y
		corner(row)
		local pad = Instance.new("UIPadding")
		pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 8), UDim.new(0, 8)
		pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 8), UDim.new(0, 10)
		pad.Parent = row
		local num = box(row, color, UDim2.fromOffset(circle, circle), nil)
		corner(num, 1)
		local n = scaledText(num, tostring(i), UDim2.fromScale(1, 1), nil, 22, Ui.BG)
		n.Font = Enum.Font.GothamBlack
		local text = para(row, Guides.Fill(step))
		text.Name = "Text"
		text.Position = UDim2.fromOffset(circle + 12, math.max(0, math.floor((circle - textSize() * 1.2) / 2)))
		text.Size = UDim2.new(1, -(circle + 12), 0, 0)
		-- The row is at least as tall as its circle.
		local min = Instance.new("UISizeConstraint")
		min.MinSize = Vector2.new(0, circle)
		min.Parent = row
	end
	if t.Diagram and DIAGRAMS[t.Diagram] then
		DIAGRAMS[t.Diagram](20)
	end
end

render = function()
	Ui.clear(ctx.page)
	if openTopic then
		renderTopic(openTopic)
	else
		renderList()
	end
end

function Guide.Init(c)
	ctx = c
	Settings.OnChanged(function()
		ctx.badgeChanged()
	end)
end

function Guide.Show()
	render()
end

function Guide.Hide()
	openTopic = nil
end

-- Opens straight on one topic (the new-player hint).
function Guide.Open(id: string?)
	local t = id and Guides.ById[id]
	if t then
		tab = t.Tab
	end
	openTopic = t or nil
end

return Guide
