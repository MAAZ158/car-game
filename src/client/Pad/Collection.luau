-- SORA Car Collection app (PHASE8_PLAN.md §9): every CarCatalog car, cheapest first. Cars you've ever owned show in
-- full (picture, value, stats); the rest are black silhouettes with "???". EverOwned comes from the server.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CarCatalog = require(ReplicatedStorage.Shared.CarCatalog)
local CarLook = require(ReplicatedStorage.Shared.CarLook)
local Remotes = require(ReplicatedStorage.Shared.Remotes)
local Ui = require(script.Parent.Ui)

local Collection = { Name = "Collection", Icon = "🚘" }

local ctx
local owned: { [string]: number } = {}
local cars = {}
for _, car in CarCatalog do
	table.insert(cars, car)
end
table.sort(cars, function(a, b)
	return a.BaseValue < b.BaseValue
end)
local pictures: { [string]: ViewportFrame } = {} -- built once, moved into each render's rows

-- A still picture of the car model (only its looks: scripts, sounds and effects are left out).
local function picture(car): ViewportFrame
	if pictures[car.Id] then
		return pictures[car.Id]
	end
	local view = Instance.new("ViewportFrame")
	view.Name = "Picture"
	view.BackgroundTransparency = 1
	view.Ambient = Color3.fromRGB(150, 150, 150)
	view.LightDirection = Vector3.new(-1, -1, -0.5)
	local models = ReplicatedStorage:FindFirstChild("CarModels")
	local source = models and models:FindFirstChild(car.ModelName)
	if source then
		local model = source:Clone()
		for _, d in model:GetDescendants() do
			if d:IsA("LuaSourceContainer") or d:IsA("Sound") or d:IsA("ParticleEmitter") or d:IsA("LayerCollector")
				or d:IsA("ProximityPrompt") or d:IsA("Light") then
				d:Destroy()
			end
		end
		CarLook.Apply(model) -- the plain look: no underglow
		model.Parent = view
		local cf, size = model:GetBoundingBox()
		local camera = Instance.new("Camera")
		camera.FieldOfView = 40
		local reach = size.Magnitude * 1.15
		camera.CFrame = CFrame.lookAt(cf.Position + (cf.LookVector * -0.75 + cf.RightVector * 0.85 + Vector3.yAxis * 0.4).Unit
			* reach, cf.Position)
		camera.Parent = view
		view.CurrentCamera = camera
	end
	pictures[car.Id] = view
	return view
end

-- Takes the pictures out of the page before it is cleared (by this or the next app): they are built only once.
function Collection.Hide()
	for _, view in pictures do
		view.Parent = nil
	end
end

local function render()
	local page = ctx.page
	Collection.Hide() -- the rows are rebuilt
	Ui.clear(page)
	local n = 0
	for _, car in cars do
		n += if owned[car.Id] then 1 else 0
	end
	local head = Ui.header(page, ("%d / %d collected"):format(n, #cars), ctx.rowHeight(), 0)
	head.Name = "Count"
	local h = ctx.rowHeight()
	for i, car in cars do
		local have = owned[car.Id] ~= nil
		local row, text = Ui.row(page, h, i, 0.72)
		row.Name = "Car" .. i
		text.Position = UDim2.new(0.26, 4, 0, 4)
		local view = picture(car)
		view.Size = UDim2.new(0.25, 0, 1, -8)
		view.Position = UDim2.fromOffset(6, 4)
		view.ImageColor3 = if have then Color3.new(1, 1, 1) else Color3.new(0, 0, 0) -- silhouette
		view.Parent = row
		if have then
			text.Text = ('<b>%s</b>  ·  %s\n<font size="15">%d km/h · 0-100 %.1f s · handling %d · braking %d · %d kg · drift %d</font>'):format(
				car.Name, Ui.money(car.BaseValue), car.TopSpeed, car.Acceleration, car.Handling,
				car.Braking, car.Weight, car.DriftAbility)
		else
			text.Text = ('<b>???</b>  ·  %s\n<font size="15">Stats: ???  ·  own one to reveal it</font>'):format(
				Ui.money(car.BaseValue))
		end
	end
end

function Collection.Init(c)
	ctx = c
	Remotes.Progress.OnClientEvent:Connect(function(state)
		if typeof(state) == "table" and typeof(state.everOwned) == "table" then
			owned = state.everOwned
			if ctx.current() == Collection then
				render()
			end
		end
	end)
end

function Collection.Show()
	render()
	Remotes.GetProgress:FireServer()
end

return Collection
