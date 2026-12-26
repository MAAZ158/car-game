--!nocheck
-- Turns one uploaded car (tools/CarAssets.luau) into ServerStorage.CarMeshes.<id>: real size, front -Z, colours, paint
-- maps, hinge pivots. tools/BuildCars.luau then builds the drivable car from it. Studio EDIT mode, through execute_luau:
--   local t = game.ServerStorage.Tools.ImportCar:Clone(); t:SetAttribute("Car", "Kurokami"); return require(t)
-- Errors when something doesn't match tools/CarSpecs.luau; nothing is stored then. A mesh made before this tool is kept
-- as <id>_old.
local ServerStorage = game:GetService("ServerStorage")
local tools = ServerStorage.Tools

local id = script:GetAttribute("Car")
local spec = require(tools.CarSpecs:Clone())[id] -- clones: Studio caches a required module
local assets = require(tools.CarAssets:Clone())[id]
assert(spec, "no CarSpecs entry for " .. tostring(id))
assert(assets and assets.model, "no CarAssets entry for " .. id)

local WHITE = Color3.new(1, 1, 1)
local DARK = Color3.fromRGB(22, 22, 24)
local PAINT = { Body_Paint = true, Door_FL = true, Door_FR = true, Door_RL = true, Door_RR = true, Tailgate = true }
local GLASS = { color = Color3.fromRGB(40, 43, 47), transparency = 0.25, reflectance = 0.08 }
local LOOK = { -- plain parts, by name without the side: no texture
	Glass = GLASS,
	Interior = { color = DARK },
	Interior_Seats = { color = spec.seats, material = "Fabric" },
	Chrome = { color = Color3.fromRGB(215, 215, 220), reflectance = 0.35 },
	Headlight = { color = Color3.fromRGB(255, 245, 220) }, -- lamps must stay untextured, else they can't glow
	Taillight = { color = Color3.fromRGB(255, 30, 40) },
	Reverse = { color = Color3.fromRGB(235, 235, 235) },
	Rim = { color = spec.rim, reflectance = 0.1 },
	Tyre = { color = Color3.fromRGB(28, 28, 30) },
	BrakeDisc = { color = spec.disc },
	Caliper = { color = spec.caliper },
}
local SHINE = { Trim_Silver = 0.2, Trim_Gloss = 0.1 } -- textured parts that shine a little
local NO_SHADOW = { Interior = true, Interior_Seats = true, Chrome = true, Rim = true, BrakeDisc = true, Caliper = true,
	Headlight = true, Taillight = true, Reverse = true, Light_Housing = true }

local model = game:GetObjects("rbxassetid://" .. assets.model)[1]
assert(model and model:IsA("Model"), "asset " .. assets.model .. " is not a Model")
-- The upload ignores the FBX's own scale and axes: 1 metre arrives as 1 stud and the front as +Z (Assets/PIPELINE.md).
model.PrimaryPart = nil
model.WorldPivot = CFrame.new()
model:ScaleTo(1 / 0.28)
model:PivotTo(CFrame.Angles(0, math.pi, 0))

local out = Instance.new("Folder")
out.Name = id
out:SetAttribute("Asset", assets.model)
local count, problems = 0, {}
local function check(ok, text)
	if not ok then
		table.insert(problems, text)
	end
end

for _, p in model:GetDescendants() do
	if not p:IsA("MeshPart") then
		continue
	end
	count += 1
	local name = p.Name
	local base = name:match("^(%a+)_[FR][LR]$") or name
	base = if LOOK[base] then base else name:gsub("[LR]$", "")
	local look = if name:match("_Glass$") then GLASS else LOOK[name] or LOOK[base]
	p.Anchored, p.Massless = true, true
	p.CanCollide, p.CanTouch, p.CanQuery = false, false, false
	p.CollisionFidelity = Enum.CollisionFidelity.Box -- never collides: Floor and Shell do (BuildCars)
	p.RenderFidelity = Enum.RenderFidelity.Automatic -- far cars are drawn with fewer triangles
	p.Material = Enum.Material.SmoothPlastic
	p.CastShadow = not (NO_SHADOW[base] or name:match("_Glass$"))
	if PAINT[name] then
		p.TextureID = "" -- a texture would hide the shop's colour
		p.Color = spec.paint
		local map = assets.maps and assets.maps[name]
		check(map, name .. ": no paint map in CarAssets")
		if map then
			for _, old in p:GetChildren() do
				if old:IsA("SurfaceAppearance") then
					old:Destroy()
				end
			end
			local s = Instance.new("SurfaceAppearance") -- lines and black areas over the part's own colour
			s.ColorMap, s.AlphaMode = "rbxassetid://" .. map, Enum.AlphaMode.Overlay
			s.Parent = p
		end
	elseif look then
		p.TextureID = ""
		p.Color = look.color
		p.Material = Enum.Material[look.material or "SmoothPlastic"]
		p.Transparency, p.Reflectance = look.transparency or 0, look.reflectance or 0
	else -- black trim and lamp housings: Trim_Color.png, which comes inside the FBX
		check(p.TextureID ~= "", name .. ": came without its texture")
		p.Color = WHITE
		p.Reflectance = SHINE[name] or 0
	end
	local hinge = spec.hinges[name:match("^Door_[FR][LR]") or name:match("^Tailgate") or ""]
	if hinge then -- the doors will turn around these
		local off = (p:GetPivot().Position - hinge).Magnitude
		if off > 0.02 then
			p.PivotOffset = p.CFrame:Inverse() * CFrame.new(hinge)
		end
	end
end

local function at(name)
	local p = model:FindFirstChild(name, true)
	check(p, name .. ": missing")
	return if p then p.Position else Vector3.zero
end
check(count == spec.parts, ("%d parts, expected %d"):format(count, spec.parts))
check(at("HeadlightL").Z < 0 and at("TaillightL").Z > 0, "front is not -Z")
check(at("HeadlightL").X < 0 and at("HeadlightR").X > 0, "left and right are swapped")
for wheel, pos in { FL = Vector3.new(-2.9, 0, -5), FR = Vector3.new(2.9, 0, -5), RL = Vector3.new(-2.9, 0, 5), RR = Vector3.new(2.9, 0, 5) } do
	local d = at("Tyre_" .. wheel) - pos
	check(Vector3.new(0, d.Y, d.Z).Magnitude < 0.05 and math.abs(d.X) < 0.4, ("Tyre_%s is off by %s"):format(wheel, tostring(d)))
end
local body = model:FindFirstChild("Body_Paint", true)
if body then
	local s = body.Size
	check((s - spec.body).Magnitude < 0.1, ("body is %s, expected %s"):format(tostring(s), tostring(spec.body)))
end
assert(#problems == 0, id .. " not imported:\n" .. table.concat(problems, "\n"))

for _, p in model:GetDescendants() do
	if p:IsA("MeshPart") then
		p.Parent = out
	end
end
model:Destroy()
local meshes = ServerStorage:FindFirstChild("CarMeshes") or Instance.new("Folder")
meshes.Name, meshes.Parent = "CarMeshes", ServerStorage
local old = meshes:FindFirstChild(id)
if old and old:GetAttribute("Asset") then
	old:Destroy()
elseif old then
	old.Name = id .. "_old"
end
out.Parent = meshes
return ("%s imported: %d parts, all checks ok"):format(id, count)
