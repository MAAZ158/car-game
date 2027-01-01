--!nocheck
-- Shared by the map's client scripts (ModuleScript "MapCells" in ReplicatedStorage.MapV2Client). Things that stand still, sorted into squares of the ground, so that no
-- script has to go through all of them: only squares where something can have changed since the camera last moved are looked at, and that within a time limit per frame.
-- Squares wait in a queue by how far the camera still has to travel before they are due, so squares that are not due cost nothing at all.
-- (Before, every script walked through all 10,000 trees or 80,000 parts of the map: late swaps at high speed and a small stutter every 0.8 s.)
local CS = game:GetService("CollectionService")
local MapCells = {}
MapCells.__index = MapCells
local NOTCH = 2 -- studs of travel per place in the queue; smaller than every "least"
function MapCells.new(size, least) -- least: studs the camera has to move before a square is looked at again
	return setmetatable({ size = size, least = least or 4, cells = {}, list = {}, where = {}, count = 0, queue = {}, fresh = {}, way = 0, done = 0 }, MapCells)
end
local function file(self, cell, notch)
	if cell.due ~= notch then
		cell.due = notch -- an older entry of this square no longer counts
		local q = self.queue[notch]
		if not q then
			q = {}
			self.queue[notch] = q
		end
		table.insert(q, cell)
	end
end
function MapCells:add(id, pos, item, group)
	if self.where[id] then
		self:remove(id)
	end
	local key = math.floor(pos.X / self.size) * 65536 + math.floor(pos.Z / self.size) + (group or 0) * 2 ^ 34
	local cell = self.cells[key]
	if not cell then
		cell = { key = key, items = {}, slot = #self.list + 1, x = (math.floor(pos.X / self.size) + 0.5) * self.size, z = (math.floor(pos.Z / self.size) + 0.5) * self.size }
		self.cells[key] = cell
		self.list[cell.slot] = cell
	end
	local q = { id, pos, item, cell }
	table.insert(cell.items, q)
	self.where[id] = { cell, #cell.items }
	self.count += 1
	if not self.still then
		table.insert(self.fresh, q) -- only this one is looked at, not its whole square
	end
end
function MapCells:remove(id)
	local w = self.where[id]
	if not w then
		return
	end
	local items, i = w[1].items, w[2]
	local last = items[#items]
	items[i][4] = nil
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
		cell.due = nil
	end
end
-- look(item, distance, id) does what is due and returns how far the camera may move before anything can change; -1: not ready, ask again in the next frame
function MapCells:step(eye, seconds, look)
	local start = os.clock()
	self.way += if self.eye then (eye - self.eye).Magnitude else 0
	self.eye = eye
	local now, queue, fresh = self.way // NOTCH, self.queue, self.fresh
	local late = {} -- not ready: again in the next frame
	local function over()
		table.sort(late, function(a, b) -- the last one filed is the first one looked at: the nearest
			return (a.x - eye.X) ^ 2 + (a.z - eye.Z) ^ 2 > (b.x - eye.X) ^ 2 + (b.z - eye.Z) ^ 2
		end)
		for _, cell in late do
			file(self, cell, now)
		end
		return #fresh == 0 and self.done == now
	end
	for i = #fresh, 1, -1 do
		local q = fresh[i]
		fresh[i] = nil
		local cell = q[4]
		if cell then
			local s = look(q[3], (q[2] - eye).Magnitude, q[1])
			if s < 0 then
				table.insert(late, cell)
			elseif s < math.huge then
				local notch = (self.way + math.max(s, self.least)) // NOTCH
				if not cell.due or notch < cell.due then
					file(self, cell, notch)
				end
			end
			if i % 8 == 0 and os.clock() - start > seconds then
				return over()
			end
		end
	end
	while self.done <= now do
		local due = queue[self.done]
		while due and #due > 0 do
			local cell = table.remove(due)
			if cell.due == self.done then
				cell.due = nil
				local slack, again = math.huge, false
				for _, q in cell.items do
					local s = look(q[3], (q[2] - eye).Magnitude, q[1])
					if s < 0 then
						again = true
					elseif s < slack then
						slack = s
					end
				end
				if again then
					table.insert(late, cell)
				elseif slack < math.huge then
					file(self, cell, (self.way + math.max(slack, self.least)) // NOTCH)
				end
				if os.clock() - start > seconds then
					return over()
				end
			end
		end
		queue[self.done] = nil
		if self.done == now then
			break
		end
		self.done += 1
	end
	return over()
end
function MapCells:again() -- limits changed: everything is looked at once more
	for _, cell in self.list do
		file(self, cell, self.done)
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
		index.still = true -- only asked with near(), never stepped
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
