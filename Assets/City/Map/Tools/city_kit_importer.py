# writes Tools/ImportCityKit.luau from the models' studio.json
import json
P='/home/claude/propswt/Assets/Props/'
N="Shin_ParkingGarage Shin_ConvenienceStore Shin_BasketballCourt Shin_Capsule Phone_Booth Street_Bench_Wood Race_TyreWall Road_Cone Road_CurveMirror Kiri_ParkingLamp Kiri_WheelStop Kiri_Lamp_Festival Cart_Sushi Cart_Soba Cart_Oden Cart_Sweets Cart_IceCream Cart_HotDog Traffic_Taxi Traffic_KeiVan Shin_WallSet Shin_RoofSet Shin_Billboard Rail_Track Rail_Train".split()
KNOWN=dict(Shinbaya_Sheet=94210476574121,Shinbaya_Sheet_Normal=109644047633490,Shinbaya_Sheet_Rough=82036930257884)
SKIP=('_Palette',)                                       # one-colour pictures: a plain colour looks the same
img={};defs=[]
for n in N:
    s=json.load(open(P+n+'/Export/studio.json'))
    for f in s['files']:
        parts=[]
        for k,v in s['parts'].items():
            sa=v.get('SurfaceAppearance',{});c=sa.get('ColorMap','')[:-4];q=[]
            if v['CollisionFidelity']!='Box': q.append('fit = "%s"'%v['CollisionFidelity'])
            if v['CanCollide']: q.append('solid = true')
            if v['Material']=='Neon': q.append('neon = true')
            if c and not c.endswith('_Palette'):
                q.append('map = "%s"'%c)
                for a in('ColorMap','NormalMap','RoughnessMap','MetalnessMap'):
                    if a in sa: img[sa[a][:-4]]=KNOWN.get(sa[a][:-4],0)
                if 'MetalnessMap' in sa: q.append('metal = true')
                if sa.get('AlphaMode')=='Transparency': q.append('clear = true')
                if k in('Art','Screen') and n=='Rail_Train': q.append('glow = "Rail_Train_%s_Emissive"'%k);img['Rail_Train_%s_Emissive'%k]=0
            else: q.append('color = { %d, %d, %d }'%tuple(v['Color']))
            if 'Light' in v and k!='Lantern':
                l=v['Light'];q.append('light = { "%s", %s, %s, %s }'%(l['type'],l['range'],min(l['brightness'],1.5),l.get('angle',0)))
            parts.append('%s = { %s }'%(k,', '.join(q)))
        defs.append('\t%s = { id = 0, %s },'%(f[:-4],', '.join(parts)))
base=sorted(img)
t='''--!nocheck
-- N2: fills ServerStorage.CityKit, the finished models for the lanes, courtyards and the railway of Shinbaya. Run in EDIT mode in CarGame_MapV2 as the account
-- that owns the uploads (they are private). Ids that are 0 have to be filled in after uploading; a model whose id is 0 is left out and listed.
-- A rerun only adds what is missing. Values come from each model's Export/studio.json on branch props. The FBX files (1 m = 1 stud) arrive with
-- their front at -Z and their pivot at the foot. Surfaces with the same picture are clones of one prototype (rate limit, see ImportShinKit).
assert(game.PlaceId == 101347881120570, "ImportCityKit: wrong place, only CarGame_MapV2 (101347881120570)")
local Assets, store = game:GetService("AssetService"), game:GetService("ServerStorage")
local IMAGES = {
'''+'\n'.join('\t%s = %d,'%(k,img[k]) for k in base)+'''
}
local MODELS = { -- file name on branch props = name in the kit
'''+'\n'.join(defs)+'''
}

local kit = store:FindFirstChild("CityKit") or Instance.new("Folder")
kit.Name, kit.Parent = "CityKit", store
local prototypes = {}
for _, s in kit:GetDescendants() do
	if s:IsA("SurfaceAppearance") then
		prototypes[s.Name] = prototypes[s.Name] or s
	end
end
local function url(name: string): string
	local id = IMAGES[name]
	assert(id and id > 0, "ImportCityKit: no picture id for " .. name)
	return "rbxassetid://" .. id
end
local function appearance(p: MeshPart, d)
	local s = prototypes[d.map]
	if s then
		s = s:Clone()
	else
		s = Instance.new("SurfaceAppearance")
		s.Name = d.map
		s.ColorMap, s.NormalMap, s.RoughnessMap = url(d.map), url(d.map .. "_Normal"), url(d.map .. "_Rough")
		if d.metal then
			s.MetalnessMap = url(d.map .. "_Metal")
		end
		if d.clear then
			s.AlphaMode = Enum.AlphaMode.Transparency
		end
		if d.glow then
			s.EmissiveMaskContent, s.EmissiveStrength = Content.fromUri(url(d.glow)), 0.6
		end
		prototypes[d.map] = s
	end
	s.Parent = p
end
local report, waiting = {}, {}
for name, def in MODELS do
	if kit:FindFirstChild(name) then
		continue
	elseif def.id == 0 then
		table.insert(waiting, name)
		continue
	end
	local m = Instance.new("Model")
	m.Name = name
	local count, want = 0, -1 -- id is no part
	for _ in def do
		want += 1
	end
	for _, raw in game:GetObjects("rbxassetid://" .. def.id)[1]:GetDescendants() do
		if not raw:IsA("MeshPart") then
			continue
		end
		local d = assert(def[raw.Name], name .. " has an unexpected part " .. raw.Name)
		count += 1
		-- CollisionFidelity can't be changed on an existing MeshPart, so the part is made anew
		local p = Assets:CreateMeshPartAsync(Content.fromUri(raw.MeshId), { CollisionFidelity = Enum.CollisionFidelity[d.fit or "Box"] })
		p.Name, p.Size, p.CFrame, p.PivotOffset = raw.Name, raw.Size, raw.CFrame, raw.PivotOffset
		p.Anchored, p.CanTouch, p.CanCollide, p.CastShadow = true, false, d.solid == true, d.solid == true
		p.Material = if d.neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
		p.Color = if d.color then Color3.fromRGB(table.unpack(d.color)) else Color3.new(1, 1, 1)
		if d.map then
			appearance(p, d)
			p.DoubleSided = d.clear == true
		end
		p.Parent = m
	end
	if count < want then -- some variants of a set have fewer parts
		table.insert(report, ("NOTE %s: %d parts, the list has %d"):format(name, count, want))
	end
	m.WorldPivot = CFrame.new()
	m:ScaleTo(1 / 0.28)
	for part, d in def do -- after scaling, so the ranges stay in studs
		local p = part ~= "id" and d.light and m:FindFirstChild(part)
		if p then
			local l = Instance.new(d.light[1])
			l.Range, l.Brightness, l.Color, l.Shadows = d.light[2], d.light[3], Color3.fromRGB(255, 196, 128), false
			if d.light[1] == "SpotLight" then
				l.Face, l.Angle = Enum.NormalId.Bottom, d.light[4]
			end
			l.Parent = p
		end
	end
	m.Parent = kit
	local cf, s = m:GetBoundingBox()
	table.insert(report, ("%s %.1f x %.1f x %.1f, foot %.2f"):format(name, s.X, s.Z, s.Y, cf.Y - s.Y / 2))
end
table.sort(report)
table.sort(waiting)
return "ImportCityKit, added (W x D x H):\\n" .. table.concat(report, "\\n") .. "\\nwithout id: " .. table.concat(waiting, ", ")
'''
open('/home/claude/car-game/Assets/City/Map/Tools/ImportCityKit.luau','w').write(t);print(len(defs),'models',len(base),'pictures')
