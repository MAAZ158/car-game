-- Car looks (PHASE9_PLAN.md §5): body paint, rim, underglow and headlight colours from Config.Customize.Palette.
-- look = { Paint = i?, Rims = i?, Underglow = i?, Headlight = i? }: palette indexes, nil = the car's default colour
-- (its model's own; underglow = none). Purely visual: no stat, earning or value reads it.
-- The server paints every spawned car and display copy; the paint panel's live preview runs the same code on the owner's
-- screen only.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(script.Parent.Config)
local CarCatalog = require(script.Parent.CarCatalog)

local CarLook = {}

CarLook.Categories = { "Paint", "Rims", "Underglow", "Headlight" }
local BODY = { "Floor", "Shell", "SideL", "SideR", "Roof" } -- box cars
-- Mesh cars (tools/BuildCars.luau STYLE.mesh): the paint meshes. Floor/Shell are invisible collision there.
local PAINT = { "Body_Paint", "Door_FL", "Door_FR", "Door_RL", "Door_RR", "Tailgate" }
local LIGHTS = { Underglow = { "Underglow" }, Headlight = { "HeadlightL", "HeadlightR" } }

-- Real car paint never throws back all the light: pure palette colours looked like glowing plastic (owner, 31 Dec: "really
-- bright"). [TUNE] Bright colours lose up to DEEPER of their brightness, dark ones hardly any; all lose a little saturation.
local DEEPER, CALMER = 0.26, 0.08
function CarLook.PaintTone(c: Color3): Color3
	local h, s, v = c:ToHSV()
	return Color3.fromHSV(h, s * (1 - CALMER), v * (1 - DEEPER * v))
end

-- A real category and palette index.
function CarLook.Valid(category: unknown, index: unknown): boolean
	return typeof(category) == "string" and table.find(CarLook.Categories, category) ~= nil
		and typeof(index) == "number" and index == math.floor(index) and index >= 1
		and index <= #Config.Customize.Palette
end

-- Adds a rim to each wheel, in the wheel's Parts model (A-Chassis welds that to the wheel, so the rim turns with it).
-- Call on a fresh clone, before it's parented.
function CarLook.AddRims(model: Model)
	local wheels = model:FindFirstChild("Wheels")
	for _, wheel in wheels and wheels:GetChildren() or {} do
		local parts = wheel:FindFirstChild("Parts")
		if wheel:IsA("BasePart") and parts and not parts:FindFirstChild("Rim") then
			local rim = Instance.new("Part")
			rim.Name = "Rim"
			rim.Shape = Enum.PartType.Cylinder
			-- A bit wider than the tyre (its axis is X), so the rim shows on both sides.
			rim.Size = Vector3.new(wheel.Size.X + 0.06, wheel.Size.Y * 0.6, wheel.Size.Z * 0.6)
			rim.CFrame = wheel.CFrame
			rim.Color = Config.Customize.DefaultRim
			rim.Material = Enum.Material.Metal
			rim.Anchored = wheel.Anchored
			rim.CanCollide, rim.CanQuery, rim.CanTouch = false, false, false
			rim.Massless, rim.CastShadow = true, false
			rim.Parent = parts
		end
	end
end

-- Paints the model (any copy of a CarModels car: spawned, display, listing).
function CarLook.Apply(model: Model, look: { [string]: number? }?)
	local palette = Config.Customize.Palette
	local car = CarCatalog[model:GetAttribute("CarId")]
	local models = ReplicatedStorage:FindFirstChild("CarModels")
	local template = car and models and models:FindFirstChild(car.ModelName)
	local body = model:FindFirstChild("Body")
	if not template or not body then
		return
	end
	local l = look or {}
	local function colour(category: string, default: Color3): Color3
		local entry = palette[l[category] or 0]
		return if entry then entry.Color else default
	end
	for _, name in if body:FindFirstChild("Body_Paint") then PAINT else BODY do
		local p, d = body:FindFirstChild(name), template.Body:FindFirstChild(name)
		if p and d then
			p.Color = CarLook.PaintTone(colour("Paint", d.Color))
		end
	end
	local wheels = template:FindFirstChild("Wheels")
	for _, wheel in (model:FindFirstChild("Wheels") or body):GetChildren() do
		local parts = wheel:FindFirstChild("Parts")
		local part = parts and parts:FindFirstChild("Rim")
		if part then
			-- default: the template's own rim (mesh cars), else the default rim colour
			local own = wheels and wheels:FindFirstChild(wheel.Name)
			own = own and own:FindFirstChild("Parts") and own.Parts:FindFirstChild("Rim")
			part.Color = colour("Rims", if own then own.Color else Config.Customize.DefaultRim)
		end
	end
	for category, names in LIGHTS do
		for _, name in names do
			local p, d = body:FindFirstChild(name), template.Body:FindFirstChild(name)
			if p and d then
				if category == "Underglow" then -- a car glows only with a glow its owner bought
					p.Transparency = if palette[l[category] or 0] then d.Transparency else 1
				end
				local c = colour(category, d:GetAttribute("NeonColor"))
				p:SetAttribute("NeonColor", c) -- LightingController colours the part (bright at night, dimmed by day)
				local spot = p:FindFirstChildWhichIsA("SpotLight")
				if spot then
					spot.Color = c
				end
			end
		end
	end
end

-- The saved look of a car model (the server sets Look<Category> attributes), to undo a preview.
function CarLook.Read(model: Model): { [string]: number? }
	local look = {}
	for _, c in CarLook.Categories do
		look[c] = model:GetAttribute("Look" .. c)
	end
	return look
end

return CarLook
