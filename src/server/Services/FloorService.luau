-- With the new dealerships (Config.Dealership.New) the floors come from DealershipKit.Floors; the rest of this file, except
-- Top, builds the old ones.
-- Dealership floors 2-4 and glass escalators (PHASE9_PLAN.md §3, step C). Built from code on the owner's plot, only
-- for floors they bought, and removed when they leave. Nothing here is saved in the place.
-- Plot-local frame = tools/BuildDealerships.luau's: x across the plot, z from the road side (-50) to the back, y 0 =
-- ground. The showroom is x -50..0, z -50..-10; floor 1 is 18 tall (roof 18..19, hidden once floor 2 is built).
-- Floor n (n >= 2) has its floor top at 19 + 14 (n - 2). Between two floors, in the back strip (x -45..-15,
-- z -19.2..-10): an up escalator (back lane) and stairs (front lane), both rising toward +x. Each floor's slab has an
-- opening over them; a glass railing guards it.
-- No moving parts: the escalator tread is anchored, and its AssemblyLinearVelocity carries whoever stands on it
-- (like a conveyor), so nothing is simulated or welded and nothing can fling. The client animates the step lines.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local DataService = require(script.Parent.DataService)
local DealershipKit = require(script.Parent.DealershipKit)
local DealershipService = require(script.Parent.DealershipService)

local FloorService = {}

local H = 14 -- floor to floor, above floor 2
local X0, X1 = -45, -15 -- ramp run: bottom (lower floor) to top (upper floor)
-- Lanes (z): back glass | escalator | divider glass | stairs | front glass. The slab opening is z -19.2..-10.
local LANES = {
	escalator = { -14.4, -10.4 },
	stairs = { -18.8, -14.8 },
	glass = { { -10.4, -10 }, { -14.8, -14.4 }, { -19.2, -18.8 } },
}
local PAD_X = { -43, -31, -19, -7 } -- same as floor 1
local C = {
	wall = Color3.fromRGB(200, 200, 205),
	trim = Color3.fromRGB(60, 60, 70),
	glass = Color3.fromRGB(150, 200, 230),
	neon = Color3.fromRGB(40, 200, 255),
	tread = Color3.fromRGB(35, 35, 45),
}

type Built = { plot: Model, floors: number, model: Model, parts: { Instance }, roof: BasePart?, hidden: { [BasePart]: { any } } }
local built: { [Player]: Built } = {}

local top = DealershipKit.Top -- floor n's floor top (plot-local y), old and new alike
FloorService.Top = top

local function newPart(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material?, props: { [string]: any }?): BasePart
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for k, v in props or {} do
		(p :: any)[k] = v
	end
	if p.Material == Enum.Material.Glass then
		p:SetAttribute("SeeThrough", true) -- showroom labels show through it (LabelSightController)
	end
	p.Parent = parent
	return p
end

-- Box from plot-local corners (x0,y0,z0)-(x1,y1,z1).
local function box(parent: Instance, base: CFrame, name: string, x0, y0, z0, x1, y1, z1, color: Color3, material: Enum.Material?, props: { [string]: any }?): BasePart
	return newPart(parent, name, Vector3.new(x1 - x0, y1 - y0, z1 - z0),
		base * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color, material, props)
end

-- A part whose top face runs from (xa, ya) to (xb, yb) along x, over z0..z1, t thick (treads, glass sides, rails).
local function slope(parent: Instance, base: CFrame, name: string, xa, ya, xb, yb, z0, z1, t, color: Color3, material: Enum.Material?, props: { [string]: any }?): BasePart
	local dx, dy = xb - xa, yb - ya
	local cf = base * CFrame.new((xa + xb) / 2, (ya + yb) / 2, (z0 + z1) / 2) * CFrame.Angles(0, 0, math.atan2(dy, dx))
		* CFrame.new(0, -t / 2, 0)
	return newPart(parent, name, Vector3.new(math.sqrt(dx * dx + dy * dy), t, z1 - z0), cf, color, material, props)
end

local GLASS = { Transparency = 0.5 }

-- The escalator and stairs from floor n-1 up to floor n, then floor n itself.
local function buildFloor(b: Built, base: CFrame, n: number)
	local m = b.model
	local y0, y1 = top(n - 1), top(n)
	local up = Vector3.new(X1 - X0, y1 - y0, 0).Unit

	local esc = slope(m, base, "Escalator", X0, y0, X1, y1, LANES.escalator[1], LANES.escalator[2], 1, C.tread)
	esc.AssemblyLinearVelocity = base:VectorToWorldSpace(up * Config.Escalator.Speed)
	esc:SetAttribute("EscalatorSpeed", Config.Escalator.Speed)
	CollectionService:AddTag(esc, "EscalatorTread")
	-- A short flat moving plate at the top carries riders a few studs onto the landing (no stopping at the edge).
	local exit = box(m, base, "EscalatorExit", X1, y1 - 0.98, LANES.escalator[1], X1 + 3, y1 + 0.02, LANES.escalator[2], C.tread)
	exit.AssemblyLinearVelocity = base:VectorToWorldSpace(Vector3.new(Config.Escalator.Speed, 0, 0))
	local stairs = slope(m, base, "Stairs", X0, y0, X1, y1, LANES.stairs[1], LANES.stairs[2], 1, C.tread)
	-- shortcut: the stairs are a smooth ramp with drawn step lines (no snagging, few parts); model real steps if the owner wants them.
	stairs:SetAttribute("EscalatorSpeed", 0) -- step lines only
	CollectionService:AddTag(stairs, "EscalatorTread")
	for _, z in LANES.glass do
		-- 4 studs of glass above the tread (and 1 below, down to the tread's underside), a neon handrail on top.
		slope(m, base, "EscalatorGlass", X0, y0 + 4, X1, y1 + 4, z[1], z[2], 5, C.glass, Enum.Material.Glass, GLASS)
		slope(m, base, "EscalatorRail", X0, y0 + 4.25, X1, y1 + 4.25, z[1] - 0.05, z[2] + 0.05, 0.25, C.neon, Enum.Material.Neon)
	end

	if n == 2 then
		-- Ground floor: a solid body under the first escalator (nobody can walk or get stuck under it), and bollards
		-- across the back entrance (x -15..-1) so cars can't drive in; people pass between them.
		local body = Instance.new("WedgePart")
		body.Name = "EscalatorBody"
		body.Anchored = true
		body.Color = C.trim
		body.Material = Enum.Material.SmoothPlastic
		-- Wedge height grows toward its +Z; turned so +Z is plot +x. Sits 0.6 under the tread's top face.
		body.Size = Vector3.new(9.2, y1 - y0, X1 - X0)
		body.CFrame = base * CFrame.new((X0 + X1) / 2, (y0 + y1) / 2 - 0.6, -14.6) * CFrame.Angles(0, math.pi / 2, 0)
		body.Parent = m
		for _, x in { -11.5, -7.5, -3.5 } do
			box(m, base, "Bollard", x - 0.5, 0, -10.5, x + 0.5, 3, -9.5, C.trim)
			box(m, base, "BollardLight", x - 0.5, 3, -10.5, x + 0.5, 3.3, -9.5, C.neon, Enum.Material.Neon)
		end
	end

	-- Floor n: slab with the opening over the lanes, walls, glass front, neon edge, display pads and spots.
	box(m, base, "FloorSlab", -50, y1 - 1, -50, 0, y1, -19.2, C.trim)
	box(m, base, "FloorSlab", -50, y1 - 1, -19.2, X0, y1, -9, C.trim) -- landing at the escalator's foot
	box(m, base, "FloorSlab", X1, y1 - 1, -19.2, 0, y1, -9, C.trim) -- landing at its top
	local ceiling = y1 + H - 1
	box(m, base, "FloorWallL", -50, y1, -50, -49, ceiling, -10, C.wall)
	box(m, base, "FloorWallR", -1, y1, -50, 0, ceiling, -10, C.wall)
	box(m, base, "FloorWallBack", -50, y1 - 1, -10, 0, ceiling, -9, C.wall)
	box(m, base, "FloorGlass", -50, y1, -50, 0, ceiling, -49, C.glass, Enum.Material.Glass, GLASS)
	box(m, base, "FloorTrim", -50, y1 - 1, -50.3, 0, y1 - 0.6, -50, C.neon, Enum.Material.Neon)
	box(m, base, "FloorRailing", X0, y1, -19.6, X1, y1 + 4, -19.2, C.glass, Enum.Material.Glass, GLASS)
	box(m, base, "FloorRailingTop", X0, y1 + 4, -19.65, X1, y1 + 4.25, -19.15, C.neon, Enum.Material.Neon)
	for i, x in PAD_X do
		local slot = (n - 1) * Config.Upgrades.DisplaysPerFloor + i
		-- Pads and spots go straight under the plot model: DealershipService.GetPlotPart finds them by name.
		table.insert(b.parts, box(b.plot, base, "DisplayPad" .. slot, x - 5.5, y1, -41, x + 5.5, y1 + 0.05, -23, C.glass, nil,
			{ CanCollide = false, CanQuery = false }))
		table.insert(b.parts, newPart(b.plot, "DisplaySpot" .. slot, Vector3.new(2, 1, 2), base * CFrame.new(x, y1 + 0.5, -32),
			C.wall, nil, { Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false }))
	end
end

-- Builds the floors the owner bought that aren't built yet (floors only go up while they're in the game).
function FloorService.Build(player: Player)
	local data = DataService.GetData(player)
	local plotBase, shell = DealershipService.GetPlotBase(player)
	if data and plotBase and shell and shell:GetAttribute("Style") then -- a new dealership; it is emptied when the owner leaves
		return DealershipKit.Floors(shell, plotBase, data.Dealership.Upgrades.Floors)
	end
	local spot1 = DealershipService.GetPlotPart(player, "DisplaySpot1")
	if not data or not spot1 then
		return
	end
	local plot = spot1.Parent :: Model
	local b = built[player]
	if b and b.plot ~= plot then
		FloorService.Clear(player)
		b = nil
	end
	local want = data.Dealership.Upgrades.Floors
	if (b and b.floors or 1) >= want then
		return
	end
	if not b then
		local model = Instance.new("Model")
		model.Name = "UpperFloors"
		model.Parent = plot
		b = { plot = plot, floors = 1, model = model, parts = {}, hidden = {} }
		built[player] = b
	end
	local base = spot1.CFrame * CFrame.new(43, -0.5, 32) -- BuildDealerships: spot1 = base * (-43, 0.5, -32)
	local b_ = b :: Built
	if b_.floors == 1 then
		local roof = plot:FindFirstChild("ShowroomRoof") :: BasePart?
		if roof then -- floor 2's slab takes its place
			b_.hidden[roof] = { roof.Transparency, roof.CanCollide, roof.CanQuery, roof.CanTouch, roof.CastShadow }
			roof.Transparency, roof.CanCollide, roof.CanQuery, roof.CanTouch, roof.CastShadow = 1, false, false, false, false
		end
	end
	for n = b_.floors + 1, want do
		buildFloor(b_, base, n)
	end
	if b_.roof then
		b_.roof:Destroy()
	end
	local y = top(want + 1)
	b_.roof = box(b_.model, base, "UpperRoof", -50, y - 1, -50, 0, y, -9, C.trim)
	box(b_.roof, base, "RoofTrim", -50, y - 1, -50.3, 0, y - 0.6, -50, C.neon, Enum.Material.Neon)
	b_.floors = want
end

-- Removes the floors and shows floor 1's roof again (the owner left).
function FloorService.Clear(player: Player)
	local b = built[player]
	if not b then
		return
	end
	built[player] = nil
	-- Visitors still upstairs (or on an escalator) are put down at the back entrance instead of dropping onto floor 1's roof.
	local spot1 = b.plot:FindFirstChild("DisplaySpot1") :: BasePart?
	if spot1 then
		local base = spot1.CFrame * CFrame.new(43, -0.5, 32)
		for _, other in Players:GetPlayers() do
			local root = other.Character and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			local l = root and base:PointToObjectSpace(root.Position)
			if root and l and l.X > -51 and l.X < 1 and l.Z > -51 and l.Z < -8 and l.Y > 6 then
				other.Character:PivotTo(base * CFrame.new(-8, 3, -4) * CFrame.Angles(0, math.pi, 0))
			end
		end
	end
	b.model:Destroy()
	for _, p in b.parts do
		p:Destroy()
	end
	for roof, v in b.hidden do
		roof.Transparency, roof.CanCollide, roof.CanQuery, roof.CanTouch, roof.CastShadow = v[1], v[2], v[3], v[4], v[5]
	end
end

function FloorService.Init()
	Players.PlayerRemoving:Connect(FloorService.Clear)
	-- Floor 1's glass front is in the place: mark it at runtime, like the glass built here.
	for _, d in (workspace:FindFirstChild("Dealerships") or Instance.new("Folder")):GetDescendants() do
		if d.Name == "ShowroomGlass" then
			d:SetAttribute("SeeThrough", true)
		end
	end
end

return FloorService
