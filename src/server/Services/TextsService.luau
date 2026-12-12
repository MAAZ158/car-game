-- SORA Texts app (PHASE8_PLAN.md §5): private texts to FRIENDS in this server, sent through TextChatService (Roblox
-- filters each message for its receiver and applies chat privacy and blocking; TextFilterResult:GetChatForUserAsync
-- is deprecated and returns ""). For every pair of friends here who may chat (IsFriendsWith, cached per pair, and
-- TextService:CanUsersDirectChatAsync) the server makes a TextChannel "SORA_<low>_<high>" with just those two in it.
-- Its ShouldDeliverCallback refuses a message unless SORA is allowed, it is <= Texts.MaxLength characters, the
-- sender keeps to the rate (Texts.Cooldown) and the two are still friends; refusals go back to the sender as
-- TextResult. Nothing is stored.
-- Studio: test players (UserId <= 0) can't be real friends, so they count as friends unless a test marks a pair in
-- StudioNotFriends; Roblox's chat-permission service doesn't serve test players.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local TextChatService = game:GetService("TextChatService")
local TextService = game:GetService("TextService")

local Config = require(ReplicatedStorage.Shared.Config)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local RateLimit = require(ServerScriptService.Util.RateLimit)
local PadService = require(script.Parent.PadService)

local cfg = Config.Texts
local TextsService = {}

TextsService.StudioNotFriends = {} :: { [string]: boolean } -- "lowId:highId" (Studio tests only)

local friendCache: { [string]: boolean } = {}
local chatCache: { [string]: boolean } = {}
local decided: { [string]: boolean } = {} -- MessageId -> deliver? (the callback runs once per receiver)

local function pair(a: number, b: number): string
	return if a < b then a .. ":" .. b else b .. ":" .. a
end

local function channelName(a: number, b: number): string
	return "SORA_" .. pair(a, b):gsub(":", "_")
end
TextsService.ChannelName = channelName

local function testPlayers(a: Player, b: Player): boolean
	return RunService:IsStudio() and a.UserId <= 0 and b.UserId <= 0
end

function TextsService.AreFriends(a: Player, b: Player): boolean
	local key = pair(a.UserId, b.UserId)
	if testPlayers(a, b) then
		return not TextsService.StudioNotFriends[key]
	end
	if friendCache[key] == nil then
		local ok, friends = pcall(a.IsFriendsWith, a, b.UserId)
		if not ok then
			return false -- not cached: try again next time
		end
		friendCache[key] = friends
	end
	return friendCache[key]
end

local function canChat(a: Player, b: Player): boolean
	if testPlayers(a, b) then
		return true
	end
	local key = pair(a.UserId, b.UserId)
	if chatCache[key] == nil then
		local ok, allowed = pcall(TextService.CanUsersDirectChatAsync, TextService, a.UserId, { b.UserId })
		if not ok or typeof(allowed) ~= "table" then
			return false
		end
		chatCache[key] = table.find(allowed, b.UserId) ~= nil
	end
	return chatCache[key]
end

local function folder(): Instance
	return TextChatService:WaitForChild("TextChannels")
end

local function refuse(message: TextChatMessage, why: string)
	local from = message.TextSource and Players:GetPlayerByUserId(message.TextSource.UserId)
	local a, b = message.TextChannel.Name:match("^SORA_(-?%d+)_(-?%d+)$")
	if from then
		local to = if tonumber(a) == from.UserId then tonumber(b) else tonumber(a)
		Remotes.TextResult:FireClient(from, { ok = false, why = why, to = to })
	end
end

-- Server-side gate for one message (decided once, then reused for each receiver).
local function allow(message: TextChatMessage): (boolean, string?)
	local from = message.TextSource and Players:GetPlayerByUserId(message.TextSource.UserId)
	local a, b = message.TextChannel.Name:match("^SORA_(-?%d+)_(-?%d+)$")
	local other = from and Players:GetPlayerByUserId(if tonumber(a) == from.UserId then tonumber(b) :: number else tonumber(a) :: number)
	if not from or not other then
		return false, "They're not in this server."
	elseif not RateLimit.Allow(from, "SendText", cfg.Cooldown) then
		return false, "Slow down: one text every " .. cfg.Cooldown .. " s."
	elseif not PadService.Allowed(from) then
		return false, "SORA is off right now."
	elseif (utf8.len(message.Text) or math.huge) > cfg.MaxLength then
		return false, ("Too long (max %d characters)."):format(cfg.MaxLength)
	elseif not TextsService.AreFriends(from, other) then
		return false, "You can only text friends."
	end
	return true
end

local function shouldDeliver(message: TextChatMessage, _target: TextSource): boolean
	local id = message.MessageId
	if decided[id] == nil then
		local ok, why = allow(message)
		decided[id] = ok
		if not ok then
			refuse(message, why :: string)
		end
		task.delay(30, function()
			decided[id] = nil
		end)
	end
	return decided[id]
end

-- Make the private channel for a and b if they're friends who may chat (idempotent).
function TextsService.Link(a: Player, b: Player)
	if a == b or not TextsService.AreFriends(a, b) or not canChat(a, b) then
		return
	end
	local name = channelName(a.UserId, b.UserId)
	if folder():FindFirstChild(name) then
		return
	end
	local channel = Instance.new("TextChannel")
	channel.Name = name
	channel.ShouldDeliverCallback = shouldDeliver
	channel.Parent = folder()
	for _, p in { a, b } do
		local ok, _source, added = pcall(channel.AddUserAsync, channel, p.UserId)
		if not ok or added == false or not p.Parent then
			channel:Destroy() -- one of them can't use chat: no channel
			return
		end
	end
end

local function contacts(player: Player)
	local list = {}
	for _, p in Players:GetPlayers() do
		if p ~= player and TextsService.AreFriends(player, p) then
			TextsService.Link(player, p)
			if folder():FindFirstChild(channelName(player.UserId, p.UserId)) then
				table.insert(list, { userId = p.UserId, name = p.DisplayName })
			end
		end
	end
	return list
end

function TextsService.Init()
	Remotes.GetContacts.OnServerEvent:Connect(function(player)
		if RateLimit.Allow(player, "GetContacts", 1) and PadService.Allowed(player) then
			Remotes.Contacts:FireClient(player, contacts(player))
		end
	end)
	Players.PlayerAdded:Connect(function(player)
		for _, p in Players:GetPlayers() do
			task.spawn(TextsService.Link, player, p)
		end
	end)
	Players.PlayerRemoving:Connect(function(player)
		local id = tostring(player.UserId)
		for _, cache in { friendCache, chatCache } do
			for key in cache do
				local a, b = key:match("^(-?%d+):(-?%d+)$")
				if a == id or b == id then
					cache[key] = nil
				end
			end
		end
		for _, ch in folder():GetChildren() do
			local a, b = ch.Name:match("^SORA_(-?%d+)_(-?%d+)$")
			if a == id or b == id then
				ch:Destroy()
			end
		end
	end)
end

-- Players already here when the service starts (Studio Play).
function TextsService.Start()
	for _, p in Players:GetPlayers() do
		for _, q in Players:GetPlayers() do
			task.spawn(TextsService.Link, p, q)
		end
	end
end

return TextsService
