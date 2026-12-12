-- SORA Texts app (PHASE8_PLAN.md §5): your friends in this server, a chat view per friend, unread counts. Texts go
-- through the private TextChannel TextsService made for the two of you (Roblox filters them for the receiver; the
-- server refuses non-friends, spam and long texts). History lives in memory for this session only. Texts from players
-- you've blocked are dropped here too.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local TextChatService = game:GetService("TextChatService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Texts = { Name = "Texts", Icon = "💬" }

local ctx
local contacts: { { userId: number, name: string } } = {}
local chats: { [number]: { { mine: boolean?, text: string, error: boolean? } } } = {}
local names: { [number]: string } = {}
local unread: { [number]: number } = {}
local open: number? = nil -- the friend whose chat is shown (nil: the contact list)
local draft = ""

local function blocked(userId: number): boolean
	local ok, ids = pcall(StarterGui.GetCore, StarterGui, "GetBlockedUserIds")
	return ok and typeof(ids) == "table" and table.find(ids, userId) ~= nil
end

local function total(): number
	local n = 0
	for _, c in unread do
		n += c
	end
	return n
end

local render, add

local function renderContacts()
	local page = ctx.page
	local h = ctx.rowHeight() * 0.75
	Ui.header(page, ("Friends in this server: %d"):format(#contacts), ctx.rowHeight(), 0)
	for i, c in contacts do
		local row, text = Ui.row(page, h, i, 0.6)
		row.Name = "Contact" .. i
		local n = unread[c.userId] or 0
		text.Text = ("🟢 <b>%s</b>%s"):format(c.name, if n > 0 then ('  <font color="#ff6464">%d new</font>'):format(n) else "")
		local b = Ui.rowButton(row, 1, 0.3, "Text", Color3.fromRGB(30, 90, 150))
		b.Name = "Open"
		b.Activated:Connect(function()
			open = c.userId
			render()
		end)
	end
	if #contacts == 0 then
		local l = Ui.label(page, "No friends in this server right now. Only friends can text each other.", 18)
		l.Font = Enum.Font.Gotham
		l.Size = UDim2.new(1, -10, 0, h)
		l.LayoutOrder = 1
	end
end

local function renderChat(userId: number)
	local page = ctx.page
	local h = ctx.rowHeight()
	unread[userId] = nil
	ctx.badgeChanged()
	local back = Ui.button(page, "‹ Friends   ·   " .. (names[userId] or "Friend"), Ui.CARD, 20)
	back.Name = "Contacts"
	back.Size = UDim2.new(1, -10, 0, h * 0.55)
	back.LayoutOrder = 0
	back.Activated:Connect(function()
		open = nil
		render()
	end)
	for i, m in chats[userId] or {} do
		local bubble = Ui.label(page, m.text, 18)
		bubble.Name = "Message" .. i
		bubble.TextScaled = false
		bubble.TextSize = 17
		bubble.Font = Enum.Font.Gotham
		bubble.AutomaticSize = Enum.AutomaticSize.Y
		bubble.Size = UDim2.new(1, -10, 0, 0)
		bubble.LayoutOrder = i
		bubble.BackgroundTransparency = 0
		bubble.BackgroundColor3 = if m.error then Color3.fromRGB(90, 30, 40) elseif m.mine then Color3.fromRGB(30, 80, 140) else Ui.CARD
		bubble.TextXAlignment = if m.mine then Enum.TextXAlignment.Right else Enum.TextXAlignment.Left
		Instance.new("UICorner", bubble).CornerRadius = UDim.new(0, 8)
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 10), UDim.new(0, 10)
		pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 6)
		pad.Parent = bubble
	end
	local bar = Instance.new("Frame")
	bar.Name = "Compose"
	bar.BackgroundTransparency = 1
	bar.Size = UDim2.new(1, -10, 0, h * 0.6)
	bar.LayoutOrder = 10000
	bar.Parent = page
	local box = Instance.new("TextBox")
	box.Name = "Input"
	box.Size = UDim2.new(0.74, 0, 1, 0)
	box.BackgroundColor3 = Color3.fromRGB(45, 35, 65)
	box.TextColor3 = Color3.new(1, 1, 1)
	box.PlaceholderText = ("Message (max %d)"):format(Config.Texts.MaxLength)
	box.Text = draft
	box.Font = Enum.Font.Gotham
	box.TextScaled = true
	box.ClearTextOnFocus = false
	box.TextXAlignment = Enum.TextXAlignment.Left
	box.Parent = bar
	Instance.new("UICorner", box).CornerRadius = UDim.new(0, 8)
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = 20
	c.Parent = box
	box:GetPropertyChangedSignal("Text"):Connect(function()
		local n = utf8.len(box.Text)
		if n and n > Config.Texts.MaxLength then
			box.Text = box.Text:sub(1, utf8.offset(box.Text, Config.Texts.MaxLength + 1) - 1)
		end
		draft = box.Text
	end)
	local send = Ui.button(bar, "Send", Color3.fromRGB(30, 120, 70), 20)
	send.Name = "Send"
	send.AnchorPoint = Vector2.new(1, 0)
	send.Position = UDim2.fromScale(1, 0)
	send.Size = UDim2.fromScale(0.24, 1)
	local function go()
		if not draft:match("%S") then
			return
		end
		local me = Players.LocalPlayer.UserId
		local name = "SORA_" .. math.min(me, userId) .. "_" .. math.max(me, userId)
		local channels = TextChatService:FindFirstChild("TextChannels")
		local channel = channels and channels:FindFirstChild(name)
		if not channel then
			add(userId, { error = true, text = "Not sent: you can't text them right now." })
			return render()
		end
		local text = draft
		draft = ""
		box.Text = ""
		task.spawn(function()
			if not pcall(channel.SendAsync, channel, text) then
				add(userId, { error = true, text = "Not sent: try again." })
				render()
			end
		end)
	end
	send.Activated:Connect(go)
	box.FocusLost:Connect(function(enter)
		if enter then
			go()
		end
	end)
	task.defer(function()
		page.CanvasPosition = Vector2.new(0, math.max(0, page.AbsoluteCanvasSize.Y - page.AbsoluteWindowSize.Y))
	end)
end

function render()
	if ctx.current() ~= Texts then
		return
	end
	Ui.clear(ctx.page)
	if open then
		renderChat(open)
	else
		renderContacts()
	end
end

function add(userId: number, message)
	chats[userId] = chats[userId] or {}
	table.insert(chats[userId], message)
	if #chats[userId] > 50 then
		table.remove(chats[userId], 1)
	end
end

function Texts.Badge(): string?
	local n = total()
	return if n > 0 then tostring(n) else nil
end

function Texts.Init(c)
	ctx = c
	Remotes.Contacts.OnClientEvent:Connect(function(list)
		if typeof(list) ~= "table" then
			return
		end
		contacts = list
		for _, p in list do
			names[p.userId] = p.name
		end
		if not open then
			render()
		end
	end)
	-- Public so a Studio test can feed it a message shape (Studio test players get no filtered text back).
	function Texts.OnMessage(m: TextChatMessage)
		if not m.TextChannel or not m.TextSource then
			return
		end
		local a, b = m.TextChannel.Name:match("^SORA_(-?%d+)_(-?%d+)$")
		if not a then
			return
		end
		local me = Players.LocalPlayer.UserId
		local friend = if tonumber(a) == me then tonumber(b) :: number else tonumber(a) :: number
		if m.TextSource.UserId == me then
			add(friend, { mine = true, text = m.Text })
			return render()
		end
		if blocked(friend) then
			return
		end
		local from = Players:GetPlayerByUserId(friend)
		names[friend] = if from then from.DisplayName else (names[friend] or "Friend")
		add(friend, { text = m.Text })
		if ctx.current() == Texts and open == friend then
			render()
		else
			unread[friend] = (unread[friend] or 0) + 1
			ctx.badgeChanged()
			ctx.alert("💬", "Text from " .. names[friend])
			render()
		end
	end
	TextChatService.MessageReceived:Connect(Texts.OnMessage)
	Remotes.TextResult.OnClientEvent:Connect(function(r)
		if typeof(r) ~= "table" or typeof(r.to) ~= "number" then
			return
		end
		add(r.to, { error = true, text = "Not sent: " .. tostring(r.why) })
		render()
	end)
	task.spawn(function()
		while true do
			task.wait(5)
			if ctx.current() == Texts and not open then
				Remotes.GetContacts:FireServer()
			end
		end
	end)
end

function Texts.Show()
	render()
	Remotes.GetContacts:FireServer()
end

return Texts
