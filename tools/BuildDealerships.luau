--!nocheck
-- Builds a greybox dealership (showroom + office + mini garage) on every DealershipPlot marker.
-- Run in edit mode: loadstring this file. Re-running rebuilds workspace.Dealerships only.
-- Plot-local frame: x across the plot (-55..55), z from the road side (-60) to the back (+60); the marker's -Z faces the road.
local CollectionService = game:GetService("CollectionService")

-- false: only list street lamps that block a garage driveway. true: also remove them (approved by the owner).
local REMOVE_LAMPS = true

local MARKER_UP = 0.75 -- PlotPad top sits this far below the DealershipPlot marker centre (BuildCity: ground + 0.05 vs ground + 0.8)
local WALL = 1
local C = {
	wall = Color3.fromRGB(200, 200, 205),
	trim = Color3.fromRGB(60, 60, 70),
	glass = Color3.fromRGB(150, 200, 230),
	garage = Color3.fromRGB(150, 150, 160),
	terminal = Color3.fromRGB(40, 200, 255),
}
-- Garage inner space (plot-local): x 19..41, z -50..-20, 11 tall. Open bay at z = -50 facing the road.
local G = { x0 = 19, x1 = 41, z0 = -50, z1 = -20, h = 11 }

local old = workspace:FindFirstChild("Dealerships")
if old then
	old:Destroy()
end
local root = Instance.new("Folder")
root.Name = "Dealerships"

local report = {}
local removedLamps = 0
local seenLamps = {}

local function build(marker)
	local id = marker:GetAttribute("PlotId")
	local base = CFrame.new(marker.Position.X, marker.Position.Y - MARKER_UP, marker.Position.Z) * marker.CFrame.Rotation
	local model = Instance.new("Model")
	model.Name = tostring(id)
	model:SetAttribute("PlotId", id)

	-- Box from plot-local min/max corners (x0,y0,z0)-(x1,y1,z1).
	local function box(name, x0, y0, z0, x1, y1, z1, color, material, props)
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored = true
		p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0)
		p.CFrame = base * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
		p.Color = color or C.wall
		p.Material = material or Enum.Material.SmoothPlastic
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		for k, v in props or {} do
			p[k] = v
		end
		p.Parent = model
		return p
	end

	local marker_ = { Transparency = 1, CanCollide = false, CanQuery = false, CanTouch = false }

	-- Showroom: x -50..0, z -50..-10, 18 tall; glass front.
	box("ShowroomGlass", -50, 0, -50, 0, 18, -50 + WALL, C.glass, Enum.Material.Glass, { Transparency = 0.5 })
	box("ShowroomWallL", -50, 0, -50, -50 + WALL, 18, -10, C.wall)
	box("ShowroomWallR", -WALL, 0, -50, 0, 18, -10, C.wall)
	box("ShowroomRoof", -50, 18, -50, 0, 19, -10, C.trim)
	-- Display spots (Phase 7): one row of 4 facing the glass; buyers walk in through the open back (x -15..0).
	-- ListingService uses the first Dealership.DisplaySlots of them. A spot marker's -Z is the car's front.
	for i, x in { -43, -31, -19, -7 } do
		box("DisplayPad" .. i, x - 5.5, 0, -41, x + 5.5, 0.05, -23, C.glass, Enum.Material.SmoothPlastic, { CanCollide = false, CanQuery = false })
		local spot = box("DisplaySpot" .. i, x - 1, 0, -33, x + 1, 1, -31, nil, nil, marker_)
		spot.CFrame = base * CFrame.new(x, 0.5, -32)
	end
	-- Office: behind the showroom, x -50..-15, z -10..20, 12 tall.
	box("Office", -50, 0, -10, -15, 12, 20, C.wall)
	box("OfficeRoof", -51, 12, -11, -14, 13, 21, C.trim)

	-- Mini garage: walls left/right/back + roof, open front bay.
	box("GarageWallL", G.x0 - WALL, 0, G.z0, G.x0, G.h, G.z1 + WALL, C.garage)
	box("GarageWallR", G.x1, 0, G.z0, G.x1 + WALL, G.h, G.z1 + WALL, C.garage)
	box("GarageWallBack", G.x0, 0, G.z1, G.x1, G.h, G.z1 + WALL, C.garage)
	box("GarageRoof", G.x0 - WALL, G.h, G.z0, G.x1 + WALL, G.h + 1, G.z1 + WALL, C.trim)
	box("GarageHeader", G.x0, G.h - 1.5, G.z0, G.x1, G.h, G.z0 + 0.6, C.terminal, Enum.Material.Neon)

	-- Markers read by DealershipService.
	box("GarageZone", G.x0, 0, G.z0, G.x1, G.h, G.z1, nil, nil, marker_)
	local spawn = box("GarageSpawn", 29, 0, -36, 31, 1, -34, nil, nil, marker_)
	spawn.CFrame = base * CFrame.new(30, 0.5, -34) -- car faces -Z (out of the bay)
	box("GarageTerminal", G.x0, 1, G.z0 + 3, G.x0 + 1.2, 5, G.z0 + 5, C.terminal, Enum.Material.Neon)
	local ps = box("PlayerSpawn", 9, 0, -41, 11, 1, -39, nil, nil, marker_)
	ps.CFrame = base * CFrame.new(10, 3, -40) * CFrame.Angles(0, -math.pi / 2, 0) -- faces +X, toward the bay

	model.Parent = root

	-- Driveway corridor: bay front to road edge (plot front z -60, road 8 further), as wide as the bay (22; sign pole at x 18 is outside).
	local corridor = base * CFrame.new(30, 10, -60)
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { model, workspace.Terrain }
	local others = {}
	for _, p in workspace:GetPartBoundsInBox(corridor, Vector3.new(22, 19.5, 20), params) do
		if p.Name == "LampPole" or p.Name == "LampHead" then
			-- A lamp is a LampPole + LampHead pair at the same X/Z in City.Lights: handle both together, once.
			local key = ("%d,%d"):format(math.round(p.Position.X), math.round(p.Position.Z))
			if not seenLamps[key] then
				seenLamps[key] = true
				removedLamps += 1
				table.insert(report, ("plot %s: %s lamp at x %s z %s"):format(id, REMOVE_LAMPS and "removed" or "blocking",
					key:match("^(.-),"), key:match(",(.*)$")))
				if REMOVE_LAMPS then
					for _, part in p.Parent:GetChildren() do
						if (part.Name == "LampPole" or part.Name == "LampHead")
							and ("%d,%d"):format(math.round(part.Position.X), math.round(part.Position.Z)) == key then
							part:Destroy()
						end
					end
				end
			end
		elseif p.Name ~= "PlotPad" and p.Name ~= "DealershipPlot" and not p.Name:find("Road") and p.Parent and p.Parent.Name ~= "Roads" then
			table.insert(others, p:GetFullName())
		end
	end
	if #others > 0 then
		table.insert(report, ("plot %s: OTHER BLOCKERS (left alone): %s"):format(id, table.concat(others, ", ")))
	end
end

local n = 0
for _, marker in CollectionService:GetTagged("DealershipPlot") do
	build(marker)
	n += 1
end
root.Parent = workspace
return ("Dealerships built: %d | driveway lamps %s: %d\n%s"):format(n, REMOVE_LAMPS and "removed" or "found (not removed)", removedLamps, table.concat(report, "\n"))
