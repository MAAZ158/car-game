-- Small UI helpers shared by SORA's apps (PadController builds the shell).
local Ui = {}

Ui.BG = Color3.fromRGB(14, 12, 24)
Ui.CARD = Color3.fromRGB(32, 26, 52)
Ui.ACCENT = Color3.fromRGB(0, 200, 255)
Ui.GREY = Color3.fromRGB(70, 70, 80)
Ui.RARITY = {
	Stock = Color3.fromRGB(200, 200, 200), Street = Color3.fromRGB(80, 200, 255), Sport = Color3.fromRGB(120, 255, 120),
	Super = Color3.fromRGB(200, 120, 255), Hyper = Color3.fromRGB(255, 190, 40),
}

function Ui.commas(n: number): string
	local s = tostring(math.floor(n))
	repeat
		local k
		s, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
	until k == 0
	return s
end

function Ui.money(n: number): string
	return "$" .. Ui.commas(n)
end

-- Text that scales with its box but never past maxSize px (readable on PC, fits on phones).
function Ui.label(parent: Instance, text: string, maxSize: number?): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.TextColor3 = Color3.new(1, 1, 1)
	l.Font = Enum.Font.GothamBold
	l.TextScaled = true
	l.TextWrapped = true
	l.Text = text
	l.Parent = parent
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = maxSize or 22
	c.Parent = l
	return l
end

function Ui.button(parent: Instance, text: string, color: Color3, maxSize: number?): TextButton
	local b = Instance.new("TextButton")
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextScaled = true
	b.TextWrapped = true
	b.Text = text
	b.Parent = parent
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 8)
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = maxSize or 20
	c.Parent = b
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 6), UDim.new(0, 6)
	pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 4), UDim.new(0, 4)
	pad.Parent = b
	return b
end

-- A list row: a card with a two-line text on the left (share of the width) and room for buttons on the right.
function Ui.row(list: Instance, height: number, order: number, textShare: number): (Frame, TextLabel)
	local row = Instance.new("Frame")
	row.Size = UDim2.new(1, -10, 0, height)
	row.BackgroundColor3 = Ui.CARD
	row.LayoutOrder = order
	row.Parent = list
	Instance.new("UICorner", row).CornerRadius = UDim.new(0, 10)
	local text = Ui.label(row, "", 20)
	text.Name = "Text"
	text.Font = Enum.Font.Gotham
	text.RichText = true
	text.TextXAlignment = Enum.TextXAlignment.Left
	text.Position = UDim2.new(0, 10, 0, 4)
	text.Size = UDim2.new(textShare, -14, 1, -8)
	return row, text
end

-- A right-aligned button inside a row: slot 1 is the rightmost; share: width share of the row.
function Ui.rowButton(row: Frame, slot: number, share: number, text: string, color: Color3): TextButton
	local b = Ui.button(row, text, color, 18)
	b.AnchorPoint = Vector2.new(1, 0.5)
	b.Size = UDim2.new(share, -8, 1, -12)
	b.Position = UDim2.new(1 - share * (slot - 1), -6, 0.5, 0)
	return b
end

function Ui.header(list: Instance, text: string, height: number, order: number): TextLabel
	local l = Ui.label(list, text, 22)
	l.Size = UDim2.new(1, -10, 0, height * 0.6)
	l.TextXAlignment = Enum.TextXAlignment.Left
	l.TextColor3 = Ui.ACCENT
	l.LayoutOrder = order
	return l
end

function Ui.clear(frame: Instance)
	for _, c in frame:GetChildren() do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
end

-- "2d 23h" / "5h 12m"
function Ui.timeLeft(s: number): string
	return if s >= 86400 then ("%dd %dh"):format(s // 86400, s % 86400 // 3600) else ("%dh %dm"):format(s // 3600, s % 3600 // 60)
end

return Ui
