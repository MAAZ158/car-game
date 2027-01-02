--!nocheck
-- Yuhi Beach: real sand instead of flat colour. Run in EDIT mode in CarGame_MapV2 after BuildBeach and FinishBeach, as the account that owns the uploads. Safe to run again.
-- Three kinds of sand as the map's own ground (MaterialVariants set as override of three base materials that no other ground on the map uses): loose with wind ripples, firm where
-- cars drive, wet at the water. Roblox blends them by itself; the borders are ragged (Data/beach_5.json), so there is no strip and no straight edge. Low mounds in the loose sand
-- (beach_6.json). The old FirmSand parts stay as the smooth surface for the wheels, but can't be seen. Old ruts on top, soft on all sides. UNDO = true: everything as before.
assert(game.PlaceId == 101347881120570, "SandBeach: wrong place, only CarGame_MapV2 (101347881120570)")
local UNDO = false
local TRIAL = false -- true: only makes the three materials and one trial patch of each beside (-2250, 4400); look at it first
local PICTURES = { -- IMAGE ids (not decal ids); branch props, Assets/Props/Coast_Kit/Sand
	Sand_Loose = 87234081148575, Sand_Loose_Normal = 119585785685538, Sand_Loose_Rough = 105562592694637, Sand_Firm = 85778530884661, Sand_Firm_Normal = 71433512912211, Sand_Firm_Rough = 119347218363432, Sand_Wet = 97061022830625, Sand_Wet_Normal = 72390733563422, Sand_Wet_Rough = 78357551984969,
	Sand_Rut_A = 107091441286810, Sand_Rut_A_Normal = 140368954717268, Sand_Rut_B = 109655239388650, Sand_Rut_B_Normal = 121326494857066, Sand_Rut_C = 99924259488572, Sand_Rut_C_Normal = 122706954280895, Sand_Rut_Rough = 106015481011496, Sand_Print = 109822331748686, Beach_Bits = 96412478787613,
}
local MODELS = { Rut_Sheet = 94538574963733, Beach_Bits_V1 = 140459087094009, Beach_Bits_V2 = 97116252452654, Beach_Bits_V3 = 84055588563225 }
local CS, HS, MS, store, RS, Assets = game:GetService("CollectionService"), game:GetService("HttpService"), game:GetService("MaterialService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local M, V3, terrain, rgb = Enum.Material, Vector3.new, workspace.Terrain, Color3.fromRGB
-- base material, studs per tile. Nothing else on the map uses these three (parts and ground counted). The tyre script counts Glacier as snow (bumps, a little less grip, like grass;
-- not slower), so it has the wet strip, where cars drive least. Brick would be free as ground, but Kita's tunnel is made of it and would turn to sand.
local KINDS = { l = { "BeachLoose", M.Ice, "Sand_Loose", 12 }, f = { "BeachFirm", M.CrackedLava, "Sand_Firm", 14 }, w = { "BeachWet", M.Glacier, "Sand_Wet", 16 } }
local root, waves = assert(workspace.City:FindFirstChild("Beach"), "SandBeach: run BuildBeach first"), RS.BeachKit
local way = root.SandWay
local D = {}
for k = 1, 6 do
	D[k] = HS:JSONDecode(assert(store.MapV2Data:FindFirstChild("Beach" .. k), "SandBeach: MapV2Data.Beach" .. k .. " is missing").Value)
end
if root:FindFirstChild("Ruts") then
	root.Ruts:Destroy()
end
for _, p in way:GetChildren() do
	p.Transparency = if UNDO then 0 else 1
end
if not UNDO then
	for _, list in { PICTURES, MODELS } do
		for name, id in list do
			assert(id > 0, "SandBeach: fill in the id of " .. name)
		end
	end
	for _, k in KINDS do
		local v = MS:FindFirstChild(k[1]) or Instance.new("MaterialVariant")
		v.Name, v.BaseMaterial, v.StudsPerTile, v.MaterialPattern = k[1], k[2], k[4], Enum.MaterialPattern.Organic
		v.ColorMap, v.NormalMap, v.RoughnessMap = "rbxassetid://" .. PICTURES[k[3]], "rbxassetid://" .. PICTURES[k[3] .. "_Normal"], "rbxassetid://" .. PICTURES[k[3] .. "_Rough"]
		v.CustomPhysicalProperties = PhysicalProperties.new(1.6, 0.6, 0.05) -- not as slippery as ice
		v.Parent = MS
		MS:SetBaseMaterialOverride(k[2], k[1])
		if not store:GetAttribute("BeachColour" .. k[1]) then
			store:SetAttribute("BeachColour" .. k[1], terrain:GetMaterialColor(k[2]))
		end
		terrain:SetMaterialColor(k[2], rgb(255, 255, 255)) -- the colour tints the picture
	end
	-- models for the players' screens
	for name, id in MODELS do
		if not waves:FindFirstChild(name) then
			local raw = game:GetObjects("rbxassetid://" .. id)[1]
			raw = if raw:IsA("MeshPart") then raw else raw:FindFirstChildWhichIsA("MeshPart", true)
			local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic })
			p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Material, p.Color = true, false, false, false, name ~= "Rut_Sheet", M.SmoothPlastic, Color3.new(1, 1, 1)
			if name ~= "Rut_Sheet" then
				local s = Instance.new("SurfaceAppearance")
				s.ColorMap, s.Parent = "rbxassetid://" .. PICTURES.Beach_Bits, p
				p.DoubleSided = true
			end
			local m = Instance.new("Model")
			m.Name, p.Parent = name, m
			m.WorldPivot = CFrame.new()
			m:ScaleTo(1 / 0.28)
			m.Parent = waves
		end
	end
	if not waves:GetAttribute("OldTrack") then
		waves:SetAttribute("OldTrack", waves:GetAttribute("Sand_Track"))
	end
	waves:SetAttribute("Sand_Track", "rbxassetid://" .. PICTURES.Sand_Print)
else
	waves:SetAttribute("Sand_Track", waves:GetAttribute("OldTrack") or waves:GetAttribute("Sand_Track"))
end
waves:SetAttribute("Fine", not UNDO) -- BeachLife and BeachSand look at it
if TRIAL and not UNDO then
	local n = 0
	for _, k in KINDS do
		terrain:FillBlock(CFrame.new(-2290 + 28 * n, 16, 4240), V3(28, 4, 28), k[2])
		n += 1
	end
	return "SandBeach: three trial patches at (-2290 to -2234, 16, 4240). Look, then take them away with FillBlock Air and run again with TRIAL = false"
end

-- the ground
local X0, Z0, NX, NZ = D[1].x0, D[1].z0, #D[1].rows[1] // 2, #D[1].rows + #D[2].rows
local CODE = {}
for i = 0, 63 do
	CODE[("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"):byte(i + 1)] = i
end
local KIND, OLD, CHANGE, half = D[5].rows, D[3].rows, D[6], #D[1].rows
local function plan(i, j)
	local row = if j <= half then D[1].rows[j] else D[2].rows[j - half]
	return D[1].low + D[1].unit * (CODE[row:byte(2 * i - 1)] * 64 + CODE[row:byte(2 * i)])
end
local BEFORE = { s = M.Sand, w = M.Sand, b = M.Sand, g = M.Grass }
local OURS = { [M.Glacier] = true, [M.CrackedLava] = true, [M.Ice] = true }
local dry = RaycastParams.new()
dry.FilterType, dry.FilterDescendantsInstances, dry.IgnoreWater = Enum.RaycastFilterType.Include, { terrain }, true
local LOW, TOP = -16, 48
-- Under the way the ground follows the surface for the wheels (0.1 below it): higher it would jolt, lower the cars would seem to hover. Beside it, it runs out into the beach over 12 studs.
local LEVEL = {} -- [column] = { height, distance from the middle of the way, correction }
for _, p in if UNDO then {} else way:GetChildren() do
	local reach = 32 + p.Size.Z / 2
	local ci, cj = (p.Position.X - X0) / 4 + 1, (p.Position.Z - Z0) / 4 + 1
	for i = math.max(math.floor(ci - reach / 4), 1), math.min(math.ceil(ci + reach / 4), NX) do
		for j = math.max(math.floor(cj - reach / 4), 1), math.min(math.ceil(cj + reach / 4), NZ) do
			local at = V3(X0 + (i - 1) * 4, p.Position.Y, Z0 + (j - 1) * 4)
			local q = p.CFrame:PointToObjectSpace(at)
			local z = math.clamp(q.Z, -p.Size.Z / 2, p.Size.Z / 2)
			local away = math.sqrt(q.X ^ 2 + (q.Z - z) ^ 2)
			local key = j * 4096 + i
			if away < 32 and (not LEVEL[key] or away < LEVEL[key][2]) then
				LEVEL[key] = { (p.CFrame * V3(0, 0.5, z)).Y - 0.1, away, 0 }
			end
		end
	end
end
local count, foreign = { l = 0, f = 0, w = 0 }, 0
-- Roblox's ground does not lie exactly where the filling says: measure it under the way and fill again, twice
for round = 1, if UNDO then 1 else 3 do
	for x0 = 0, NX - 1, 64 do
		for z0 = 0, NZ - 1, 64 do
			local nx, nz = math.min(64, NX - x0), math.min(64, NZ - z0)
			local a = V3(X0 - 2 + x0 * 4, LOW, Z0 - 2 + z0 * 4)
			local region = Region3.new(a, a + V3(nx * 4, TOP - LOW, nz * 4))
			local vox = terrain:ReadVoxelChannels(region, 4, { "SolidMaterial", "SolidOccupancy", "LiquidOccupancy" })
			local mats, occ = vox.SolidMaterial, vox.SolidOccupancy
			for ix = 1, nx do
				for iz = 1, nz do
					local i, j = x0 + ix, z0 + iz
					local kind = KIND[j]:sub(i, i)
					if kind == "." then
						continue
					end
					local h = plan(i, j) - 2 + (if UNDO then 0 else CHANGE.low + CHANGE.unit * CODE[CHANGE.rows[j]:byte(i)])
					local level = LEVEL[j * 4096 + i]
					if level then
						local t = math.clamp((level[2] - 20) / 12, 0, 1)
						h = (level[1] - 2 + level[3]) + (h - level[1] + 2 - level[3]) * t * t * (3 - 2 * t)
					end
					local face = if UNDO then BEFORE[OLD[j]:sub(i, i)] or M.Sand else KINDS[kind][2]
					for iy = 1, (TOP - LOW) // 4 do
						local y0 = LOW + (iy - 1) * 4
						local m = mats[ix][iy][iz]
						local o = math.clamp((h - y0) / 4, 0, 1)
						occ[ix][iy][iz] = o
						if o == 0 then
							mats[ix][iy][iz] = M.Air
						elseif h - y0 < 12 then
							if m ~= M.Air and m ~= M.Water and m ~= M.Sand and m ~= M.Grass and m ~= M.LeafyGrass and not OURS[m] then
								foreign += if round == 1 then 1 else 0
							end
							mats[ix][iy][iz] = face
						end
					end
					if round == 1 then
						count[kind] += 1
					end
				end
			end
			terrain:WriteVoxelChannels(region, 4, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = vox.LiquidOccupancy })
		end
		task.wait()
	end
	if round < 3 and not UNDO then
		task.wait(0.8)
		for key, level in LEVEL do
			if level[2] < 21 then
				local x, z = X0 + (key % 4096 - 1) * 4, Z0 + (key // 4096 - 1) * 4
				local hit = workspace:Raycast(V3(x, level[1] + 12, z), V3(0, -24, 0), dry)
				if hit then
					level[3] = math.clamp(level[3] + (level[1] - hit.Position.Y) * 0.8, -1, 1)
				end
			end
		end
	end
end
if UNDO then
	for _, k in KINDS do
		MS:SetBaseMaterialOverride(k[2], "")
		terrain:SetMaterialColor(k[2], store:GetAttribute("BeachColour" .. k[1]) or terrain:GetMaterialColor(k[2]))
	end
	return "SandBeach: as before"
end

-- old ruts along the way, crossing and overlapping
local ruts, r, W, n = Instance.new("Folder"), Random.new(5), D[4].way, 0
ruts.Name, ruts.Parent = "Ruts", root
local src = waves.Rut_Sheet:FindFirstChildWhichIsA("BasePart")
local LETTER = { "A", "B", "C" }
for i = 1, #W - 2 do
	local a, b = W[i], W[i + 1]
	local from, to = V3(a[1], a[3], a[2]), V3(b[1], b[3], b[2])
	local flat = (to - from) * V3(1, 0, 1)
	local side = V3(-flat.Z, 0, flat.X).Unit
	for _ = 1, 2 do
		local c = LETTER[n % 3 + 1]
		local off = math.clamp((r:NextNumber(-1, 1) + r:NextNumber(-1, 1)) * 5.5, -8, 8)
		local p = src:Clone()
		p.Name, p.Size = "Rut", V3(r:NextNumber(34, 46), 0.05, r:NextNumber(17, 20))
		local mid = from:Lerp(to, r:NextNumber()) + side * off + Vector3.yAxis * (0.21 + 0.01 * (n % 8))
		local cf = CFrame.lookAt(mid, mid + (to - from)) * CFrame.Angles(0, math.pi / 2 + (r:NextNumber(-1, 1)) * 0.06 + (if r:NextNumber() < 0.5 then math.pi else 0), 0)
		p.CFrame = cf
		local s = Instance.new("SurfaceAppearance")
		s.ColorMap, s.NormalMap, s.RoughnessMap, s.AlphaMode = "rbxassetid://" .. PICTURES["Sand_Rut_" .. c], "rbxassetid://" .. PICTURES["Sand_Rut_" .. c .. "_Normal"], "rbxassetid://" .. PICTURES.Sand_Rut_Rough, Enum.AlphaMode.Transparency
		s.Parent = p
		p.DoubleSided, p.Transparency = true, 0.45 -- softer: at 0 the ruts were dark strips
		p:SetAttribute("FarAt", 420)
		CS:AddTag(p, "FarHide")
		p.Parent = ruts
		n += 1
	end
end
task.wait(0.8)
-- is the ground where it should be, and does it stay below the smooth surface for the wheels?
local above, at = -99, ""
for _, p in way:GetChildren() do
	for _, x in { -14, -7, 0, 7, 14 } do
		local q = (p.CFrame * CFrame.new(x, 0.5, 0)).Position
		local hit = workspace:Raycast(q + V3(0, 30, 0), V3(0, -60, 0), dry)
		if hit and hit.Position.Y - q.Y > above then
			above, at = hit.Position.Y - q.Y, ("%d, %d"):format(q.X, q.Z)
		end
	end
end
local msg = ("SandBeach: %d columns loose, %d firm, %d wet; %d ruts; %d cells of other ground replaced; the ground is %.2f above the wheels' surface at most (%s)"):format(count.l, count.f, count.w, n, foreign, above, at)
print(msg)
return msg
