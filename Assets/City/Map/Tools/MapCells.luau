--!nocheck
-- Shared by the map's client scripts (ModuleScript "MapCells" in ReplicatedStorage.MapV2Client). Things that stand still, sorted into squares of the ground, so that no
-- script has to go through all of them: only squares where something can have changed since the camera last moved are looked at, and that within a time limit per frame.
-- (Before, every script walked through all 10,000 trees or 80,000 parts of the map: late swaps at high speed and a small stutter every 0.8 s.)
local CS = game:GetService("CollectionService")
local MapCells = {}
MapCells.__index = MapCells
function MapCells.new(size, least) -- least: studs the camera has to move before a square is looked at again
	return setmetatable({ size = size, least = least or 4, cells = {}, list = {}, where = {}, at = 1, count = 0 }, MapCells)
end
function MapCells:add(id, pos, item, group)
	if self.where[id] then
		self:remove(id)
	end
	local key = math.floor(pos.X / self.size) * 65536 + math.floor(pos.Z / self.size) + (group or 0) * 2 ^ 34
	local cell = self.cells[key]
	if not cell then
		cell = { key = key, items = {}, slack = -1, slot = #self.list + 1, x = (math.floor(pos.X / self.size) + 0.5) * self.size, z = (math.floor(pos.Z / self.size) + 0.5) * self.size }
		self.cells[key] = cell
		self.list[cell.slot] = cell
	end
	local q = { id, pos, item }
	table.insert(cell.items, q)
	self.where[id] = { cell, #cell.items }
	self.count += 1
	cell.slack = -1
end
function MapCells:remove(id)
	local w = self.where[id]
	if not w then
		return
	end
	local items, i = w[1].items, w[2]
	local last = items[#items]
	items[i] = last
	self.where[last[1]][2] = i
	items[#items] = nil
	self.where[id] = nil
	self.count -= 1
	if #items == 0 then
		local cell, tail = w[1], self.list[#self.list]
		self.list[cell.slot], tail.slot = tail, cell.slot
		self.list[#self.list] = nil
		self.cells[cell.key] = nil
	end
end
-- look(item, distance, id) does what is due and returns how far the camera may move before anything can change; -1: not ready, ask again in the next frame
function MapCells:step(eye, seconds, look)
	local list, start = self.list, os.clock()
	for _ = 1, #list do
		if self.at > #list then
			self.at = 1
		end
		local cell = list[self.at]
		self.at += 1
		if cell and (cell.slack < 0 or (eye - cell.eye).Magnitude >= cell.slack) then
			local slack, again = math.huge, false
			for _, q in cell.items do
				local s = look(q[3], (q[2] - eye).Magnitude, q[1])
				if s < 0 then
					again = true
				elseif s < slack then
					slack = s
				end
			end
			cell.eye, cell.slack = eye, if again then -1 else math.max(slack, self.least)
			if os.clock() - start > seconds then
				return false
			end
		end
	end
	return true
end
function MapCells:again() -- limits changed: everything is looked at once more
	for _, cell in self.list do
		cell.slack = -1
	end
end
function MapCells:near(at, reach, most) -- { distance, id, position, item }, nearest first
	local found, size = {}, self.size
	for x = math.floor((at.X - reach) / size), math.floor((at.X + reach) / size) do
		for z = math.floor((at.Z - reach) / size), math.floor((at.Z + reach) / size) do
			local cell = self.cells[x * 65536 + z]
			for _, q in if cell then cell.items else {} do
				local d = (q[2] - at).Magnitude
				if d < reach then
					table.insert(found, { d, q[1], q[2], q[3] })
				end
			end
		end
	end
	table.sort(found, function(a, b)
		return a[1] < b[1]
	end)
	for i = #found, (most or #found) + 1, -1 do
		found[i] = nil
	end
	return found
end
local shared_ = {}
function MapCells.tagged(tag, spot, size) -- everything with a tag, kept up to date; one index for all scripts that ask for the same tag
	local index = shared_[tag]
	if not index then
		index = MapCells.new(size or 64)
		shared_[tag] = index
		local function add(x)
			local p = spot(x)
			if p then
				index:add(x, p, x)
			end
		end
		CS:GetInstanceAddedSignal(tag):Connect(add)
		CS:GetInstanceRemovedSignal(tag):Connect(function(x)
			index:remove(x)
		end)
		for _, x in CS:GetTagged(tag) do
			add(x)
		end
	end
	return index
end
return MapCells
