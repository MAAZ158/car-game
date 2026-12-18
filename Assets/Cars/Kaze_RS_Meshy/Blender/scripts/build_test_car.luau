-- OUTDATED: for the 30-part v1. v2 has doors (Door_FL would match the wheel pattern below), see NOTES.md "For the integration".
-- Edit mode, AssetTests only. Builds ServerStorage.AssetTests.Kaze_RS_Meshy (drivable) from the normalised import
-- (Kaze_RS_Meshy_Import) and a copy of CarModels.KazeRS: same A-Chassis, Tune, Floor/Shell, Underglow and SeatOffset.
local AT = game.ServerStorage.AssetTests
local imp = AT.Kaze_RS_Meshy_Import
local old = AT:FindFirstChild("Kaze_RS_Meshy")
if old then old:Destroy() end
local ref = game.ReplicatedStorage.CarModels.KazeRS
local car = ref:Clone()
car.Name = "Kaze_RS_Meshy"
car:SetAttribute("CarId", nil) -- a test asset, not a catalog car
local seat = car.DriveSeat.CFrame
local KEEP = { Floor = true, Shell = true, Underglow = true, Aerodynamics = true, Sounds = true }
for _, p in car.Body:GetChildren() do
	if not KEEP[p.Name] then p:Destroy() end
end
local LOOK = { -- colour, material, transparency, reflectance
	Body_Paint = { Color3.fromRGB(235, 235, 235), "SmoothPlastic" },
	Glass = { Color3.fromRGB(40, 43, 47), "SmoothPlastic", 0.25, 0.08 },
	Interior = { Color3.fromRGB(22, 22, 24), "SmoothPlastic" }, Interior_Seats = { Color3.fromRGB(170, 20, 26), "Fabric" },
	Headlight = { Color3.fromRGB(255, 245, 220), "SmoothPlastic" }, Taillight = { Color3.fromRGB(255, 30, 40), "SmoothPlastic" },
	Reverse = { Color3.fromRGB(235, 235, 235), "SmoothPlastic" },
}
local SEAMS, TRIM = "rbxassetid://95734886196008", "rbxassetid://134964561677029" -- Body_Overlay.png, Trim_Color.png
local PLAIN = { Headlight = true, Taillight = true, Reverse = true } -- lamps: plain colour, so Neon and the shop colour work
for _, src in imp:GetChildren() do
	local kind, wheel = src.Name:match("^(%a+)_([FR][LR])$")
	local p = src:Clone()
	p.Anchored, p.Massless, p.CanCollide, p.CanTouch, p.CanQuery = true, true, false, false, false
	p.CFrame = seat * src.CFrame
	if wheel then
		local from = ref.Wheels[wheel].Parts[kind]
		p.Name, p.Color, p.Material = kind, from.Color, from.Material
		car.Wheels[wheel].Parts[kind]:Destroy()
		p.Parent = car.Wheels[wheel].Parts
	else
		local base = src.Name:gsub("[LR]$", "")
		local l = LOOK[src.Name] or LOOK[base] or { Color3.new(1, 1, 1), "SmoothPlastic" }
		p.Color, p.Material, p.Transparency, p.Reflectance = l[1], Enum.Material[l[2]], l[3] or 0, l[4] or 0
		if PLAIN[base] or src.Name == "Body_Paint" then p.TextureID = "" elseif src.TextureID ~= "" then p.TextureID = TRIM end
		if src.Name == "Body_Paint" then -- seam lines over the part's own Color, so CarLook's paint just works
			local s = Instance.new("SurfaceAppearance") -- (edit mode / plugin only: ColorMap can't be set at runtime)
			s.ColorMap, s.AlphaMode = SEAMS, Enum.AlphaMode.Overlay
			s.Parent = p
		end
		local lamp = (base == "Headlight" or base == "Taillight") and ref.Body[src.Name]
		if lamp then
			p:SetAttribute("NeonColor", lamp:GetAttribute("NeonColor"))
			p:AddTag("Headlight")
			for _, c in lamp:GetChildren() do c:Clone().Parent = p end
		end
		p.Parent = car.Body
	end
end
car.Parent = AT
local n, t = 0, 0
for _, d in car:GetDescendants() do if d:IsA("MeshPart") then n += 1 end end
return "built: " .. n .. " MeshParts; seatOffset " .. tostring(car:GetAttribute("SeatOffset")) .. "; primary " .. tostring(car.PrimaryPart)
