import sys,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
def lu(o):
    if isinstance(o,dict): return '{'+','.join(f'["{k}"]={lu(v)}' for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)): return '{'+','.join(map(lu,o))+'}'
    return json.dumps(o)
t=open('/home/claude/rb/t/nishi.t.luau').read();pre=t[:t.index('local LS=loadstring')].replace('local function rot(c,a)','mkcf=m\nlocal function rot(c,a)',1)
g=','.join(str(round(gy(min(-200+a*8,4740),min(3820+b*8,4740)),2)) for b in range(118) for a in range(622))
mock=f'local GS=[[{g}]] local DATA={lu(json.load(open(D+"hanamori_forest.json")))}\n'+r'''
local G={} for q in GS:gmatch("[^,]+") do G[#G+1]=tonumber(q) end
local function hh(x,z) return G[math.clamp(math.floor((z-3820)/8+.5),0,117)*622+math.clamp(math.floor((x+200)/8+.5),0,621)+1] end
CM.__add=function(a,b) return mkcf(a.p+b,a.x,a.y,a.z) end
CFrame.fromAxisAngle=function(k,a) local function r(q) return q*math.cos(a)+k:Cross(q)*math.sin(a)+k*(k:Dot(q)*(1-math.cos(a))) end return mkcf(v(0,0,0),r(v(1,0,0)),r(v(0,1,0)),r(v(0,0,1))) end
local mat=setmetatable({},{__index=function(_,k) return k end}) Enum={Material=mat,RaycastFilterType={Include=1,Exclude=2},NormalId={Bottom=1}}
local cells,VC={},{} local V0=Vector3.new
RAW=0 local real=v VK={} do local o=CM.__index CM.__index=function(q,k) if k=='X' or k=='Y' or k=='Z' then return q.p[k] end return o(q,k) end end Vector3={yAxis=real(0,1,0),new=function(a,b,c) return real(a,b,c) end} V_=getmetatable(real(0,0,0)) V_.Lerp=function(p,q,t) return p+(q-p)*t end
local TER={SetMaterialColor=function() end,CopyRegion=function() RAW+=1 return Instance.new("Folder") end}
function TER:ReadVoxels(r) local A,O={}, {} for x=1,64 do A[x],O[x]={},{} for y=1,16 do A[x][y],O[x][y]={},{} for z=1,64 do local h=hh(r.a.X+x*4-2,r.a.Z+z*4-2) local o=math.clamp((h+16-(y-1)*4)/4,0,1) A[x][y][z],O[x][y][z]=if o>0 then "LeafyGrass" else "Air",o end end end return A,O end
PAINT={} function TER:WriteVoxels(r,_,A,O) for x=1,64 do for y=1,16 do for z=1,64 do local q=A[x][y][z] if q=="Salt" or q=="Ground" then PAINT[q]=(PAINT[q] or 0)+1 end end end end end
Region3={new=function(a,b) return {a=a,b=b} end} Region3int16={new=function() return {} end} Vector3int16=Region3int16 Vector2={new=function() return {} end}
RaycastParams={new=function() return {} end} OverlapParams=RaycastParams NumberRange=Vector2 NumberSequence=Vector2 ColorSequence=Vector2
workspace={Terrain=TER,City=Instance.new("Folder"),Raycast=function(_,o) local y=hh(o.X,o.Z) return {Position=real(o.X,y,o.Z),Normal=real(0,1,0),Material="LeafyGrass"} end,GetPartBoundsInBox=function() return {} end}
game.PlaceId=101347881120570 NAMES={} LEANS={}

CFrame.fromMatrix=function(p,x,y,z) return mkcf(p,x,y,z or x:Cross(y)) end
CFrame.lookAt=function(a,b,upv) local f=(b-a).Unit if math.abs(f.Y)>.999 then f=real(0.01,f.Y,0).Unit end local rr=f:Cross(upv or real(0,1,0)).Unit local u=rr:Cross(f) return mkcf(a,rr,u,f*-1) end
for _,k in {"Fabric"} do end Enum.PartType={Cylinder=1,Ball=2} Enum.SurfaceType={Smooth=1} Enum.NormalId={Top=1,Bottom=2,Front=3} Enum.ModelStreamingMode={Atomic=1}
Color3=Color3 or {} Color3.fromRGB=Color3.fromRGB or function(a,b,c) return {a,b,c} end
ALL={} ROAD={}
local function RP(name,id,size,cf,mt) local at={RoadId=id} local p p={Name=name,Size=size,CFrame=cf,Position=cf.Position or cf.p,Transparency=0,Material=mt,Color=1,GetAttribute=function(_,k) return at[k] end,SetAttribute=function(_,k,x) at[k]=x end,IsDescendantOf=function() return true end} table.insert(ROAD,p) return p end
for x=332,4400,60 do for _,sg in {-1,1} do local a,b=real(x,hh(x,3998),3998+sg*40.6),real(x+60,hh(x+60,3998),3998+sg*40.6) RP("GuardRail","sakura_coast_2",real(.8,3,(b-a).Magnitude+.1),CFrame.lookAt(a,b)*CFrame.new(0,1.5,-(b-a).Magnitude/2),"Metal") end RP("Slab","sakura_coast_2",real(80,2,60),CFrame.new(x+30,hh(x+30,3998),3998),"Asphalt") end
RP("TurnaroundPad","sf_2",real(2,128,128),CFrame.new(4354,10,4354),"Asphalt")
RP("Slab","sf_2",real(64,2,60),CFrame.new(4320,10,4364),"Asphalt")
for _,o in {-32.6,32.6} do local a=real(4354-.956*150+.294*o,11.9,4354+.294*150+.956*o) local b=real(4354-.956*60+.294*o,11.5,4354+.294*60+.956*o) RR=RP("GuardRail","sf_2",real(.8,3,90),CFrame.lookAt(a,b)*CFrame.new(0,1.5,-45),"Metal") end
workspace.Raycast=function(_,o,d,q) local y=hh(o.X,o.Z) if q and q.FilterDescendantsInstances and q.FilterDescendantsInstances[1]~=TER then y=11.2+.00625*((o.X-4354)*-.956+(o.Z-4354)*.294) if o.Z<4100 then if math.abs(o.Z-3998)>40.5 then return nil end y=hh(o.X,3998) end end return {Position=real(o.X,y,o.Z),Normal=real(0,1,0),Material="LeafyGrass"} end
local function tree(n) return {GetPivot=function() return CFrame.new(0,0,0) end,GetScale=function() return 1 end,Clone=function() NAMES[n]=(NAMES[n] or 0)+1 return {GetPivot=function() return CFrame.new(0,0,0) end,ScaleTo=function() end,GetChildren=function() return {} end,GetDescendants=function() return {} end,PivotTo=function(_,cf) table.insert(LEANS,cf) end} end} end
local kit={FindFirstChild=function(_,n) return tree(n) end,GetAttribute=function() return "rbxassetid://1" end,GetChildren=function() return {} end} kit.Clone=function() return kit end
local STO={FindFirstChild=function(_,n) if n=="ForestKit" then return kit elseif n=="KitaKit" or n=="CityKit" then return {FindFirstChild=function(_,m) return tree(m) end} end end,WaitForChild=function(s) return s end,Value="x"}
game.GetService=function(_,q) if q=="ServerStorage" then return STO end return {JSONDecode=function() return DATA end,AddTag=function() end,GetTagged=function() return ROAD end} end task={wait=function() end}
Random={new=function(sd) math.randomseed(sd) return {NextInteger=function(_,a,b) return math.random(a,b) end,NextNumber=function(_,a,b) a=a or 0 b=b or 1 return a+(b-a)*math.random() end} end}
local NEWI=Instance.new CNT={} Instance.new=function(c) local o=NEWI(c) table.insert(ALL,o) return o end
local function run()
'''
src=open('/home/claude/car-game/Assets/City/Map/Tools/BuildForest.luau').read().replace('local paint = {}','local paint = setmetatable({},{__newindex=function(t,k,x) local s=k.X.."|"..k.Z VK[s]=VK[s] or k rawset(t,VK[s],x) end})').replace('	tiles[t] = tiles[t] or {}','	local s=t.X.."/"..t.Z VK[s]=VK[s] or t t=VK[s] tiles[t] = tiles[t] or {}')
post='''
end
print(run()) for k,n in NAMES do print(k,n) end print(PAINT.Salt,PAINT.Ground)
for _,o in ALL do local n=rawget(o,"Name") or o.Name if type(n)=="string" then CNT[n]=(CNT[n] or 0)+1 end end for k,n in CNT do if n>2 then print("part",k,n) end end
for _,o in ALL do if o.Name=="CirclePad" then print("pad",o.CFrame.p.X,o.CFrame.p.Y,o.CFrame.p.Z,"axis",o.CFrame.x.X,o.CFrame.x.Y,o.CFrame.x.Z) end end
print("rail left",RR.Size.Z,RR.CFrame.p.X,RR.CFrame.p.Z)
local c=0 for _,o in ALL do if (o.Name=="PostCap" or o.Name=="Chain" or o.Name=="Rope" or o.Name=="StoneEdge") and c<400 then c+=1 if c%60==1 then print(o.Name,o.CFrame.p.X,o.CFrame.p.Y,o.CFrame.p.Z,o.Size.Z) end end end
'''
open('/tmp/fm.luau','w').write(pre+mock+src+post)
