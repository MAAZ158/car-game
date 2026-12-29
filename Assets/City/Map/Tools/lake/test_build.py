import sys,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
def lu(o):
    if isinstance(o,dict): return '{'+','.join(f'["{k}"]={lu(v)}' for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)): return '{'+','.join(map(lu,o))+'}'
    return json.dumps(o)
t=open('/home/claude/rb/t/nishi.t.luau').read();pre=t[:t.index('local LS=loadstring')].replace('local function rot(c,a)','mkcf=m\nlocal function rot(c,a)',1)
import pickle
TR=pickle.load(open('/home/claude/lake/terrain.pkl','rb'))
def hq(x,z):
    a,b=int((x-TR['X0'])/4),int((z-TR['Z0'])/4)
    return float(TR['H'][b,a]) if 0<=a<TR['H'].shape[1] and 0<=b<TR['H'].shape[0] else float(gy(max(-4740,x),z))
g=','.join(str(round(hq(-4864+a*16,-3328+b*16),1)) for b in range(177) for a in range(209))
mock=f'local GS=[[{g}]] local DATA={lu(json.load(open(D+"lake_forest.json")))}\n'+r'''
local G={} for q in GS:gmatch("[^,]+") do G[#G+1]=tonumber(q) end
local function hh(x,z) return G[math.clamp(math.floor((z+3328)/16+.5),0,176)*209+math.clamp(math.floor((x+4864)/16+.5),0,208)+1] end
CM.__add=function(a,b) return mkcf(a.p+b,a.x,a.y,a.z) end
CFrame.fromAxisAngle=function(k,a) local function r(q) return q*math.cos(a)+k:Cross(q)*math.sin(a)+k*(k:Dot(q)*(1-math.cos(a))) end return mkcf(v(0,0,0),r(v(1,0,0)),r(v(0,1,0)),r(v(0,0,1))) end
local mat=setmetatable({},{__index=function(_,k) return k end}) Enum={Material=mat,RaycastFilterType={Include=1,Exclude=2},NormalId={Bottom=1}}
local cells,VC={},{} local V0=Vector3.new
RAW=0 local real=v VK={} do local o=CM.__index CM.__index=function(q,k) if k=='X' or k=='Y' or k=='Z' then return q.p[k] end return o(q,k) end end Vector3={yAxis=real(0,1,0),new=function(a,b,c) return real(a,b,c) end} V_=getmetatable(real(0,0,0)) V_.Lerp=function(p,q,t) return p+(q-p)*t end
local TER={SetMaterialColor=function() end,CopyRegion=function() RAW+=1 return Instance.new("Folder") end}
function TER:ReadVoxels(r) local n=(r.b.X-r.a.X)//4 local ny=(r.b.Y-r.a.Y)//4 local A,O={}, {} for x=1,n do A[x],O[x]={},{} for y=1,ny do A[x][y],O[x][y]={},{} for z=1,n do local h=hh(r.a.X+x*4-2,r.a.Z+z*4-2) local o=math.clamp((h-r.a.Y-(y-1)*4)/4,0,1) A[x][y][z],O[x][y][z]=if o>0 then "LeafyGrass" else "Air",o end end end return A,O end
PAINT={} function TER:WriteVoxels(r,_,A,O) for x=1,#A do for y=1,#A[1] do for z=1,#A do local q=A[x][y][z] if q=="Salt" then PAINT[q]=(PAINT[q] or 0)+1 end end end end end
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
for x=-3400,-2000,60 do for _,sg in {-1,1} do local a,b=real(x,60,-1662+sg*24.6),real(x+60,60,-1662+sg*24.6) RP("GuardRail","lake_loop",real(.8,3,60),CFrame.lookAt(a,b)*CFrame.new(0,1.5,-30),"Metal") end RP("Slab","lake_loop",real(48,2,60),CFrame.new(x+30,60,-1662),"Asphalt") end
for _,c in {{"hz_s1",-2375,47.7,-1187.5},{"hz_w3",-3997.9,78.2,-3071.7}} do RP("TurnaroundPad",c[1],real(2,96,96),CFrame.new(c[2],c[3]-1,c[4]),"Asphalt") RP("Slab",c[1],real(48,2,60),CFrame.new(c[2],c[3]-1,c[4]),"Asphalt") end
RR=RP("GuardRail","hz_s1",real(.8,3,90),CFrame.new(-2470,49,-1160)*CFrame.Angles(0,math.pi/2,0),"Metal")
workspace.Raycast=function(_,o,d,q) local y=hh(o.X,o.Z) local m="LeafyGrass" if q and q.FilterDescendantsInstances and q.FilterDescendantsInstances[1]~=TER then if math.abs(o.X+2375)<90 and math.abs(o.Z+1187)<90 then y=47.7 elseif math.abs(o.X+3998)<90 and math.abs(o.Z+3072)<90 then y=78.2 elseif math.abs(o.Z+1662)<24 then y=60 else return nil end elseif not q.IgnoreWater and y<44 then y=44.6 m="Water" end return {Position=real(o.X,y,o.Z),Normal=real(0,1,0),Material=m} end
local function tree(n) return {GetPivot=function() return CFrame.new(0,0,0) end,GetScale=function() return 1 end,Clone=function() NAMES[n]=(NAMES[n] or 0)+1 return {GetPivot=function() return CFrame.new(0,0,0) end,ScaleTo=function() end,GetChildren=function() return {} end,GetDescendants=function() return {} end,PivotTo=function(_,cf) table.insert(LEANS,cf) end} end} end
local kit={FindFirstChild=function(_,n) return tree(n) end,GetAttribute=function() return "rbxassetid://1" end,GetChildren=function() return {} end} kit.Clone=function() return kit end
local STO={FindFirstChild=function(_,n) if n=="ForestKit" then return kit elseif n=="KitaKit" or n=="CityKit" or n=="KiriKit" then return {FindFirstChild=function(_,m) return tree(m) end} end end,WaitForChild=function(s) return s end,Value="x"}
game.GetService=function(_,q) if q=="ServerStorage" then return STO end return {JSONDecode=function() return DATA end,AddTag=function() end,GetTagged=function() return ROAD end} end task={wait=function() end}
Random={new=function(sd) math.randomseed(sd) return {NextInteger=function(_,a,b) return math.random(a,b) end,NextNumber=function(_,a,b) a=a or 0 b=b or 1 return a+(b-a)*math.random() end} end}
local NEWI=Instance.new CNT={} Instance.new=function(c) local o=NEWI(c) table.insert(ALL,o) return o end
KEYS={} function KEY(k) local q=k.X..'|'..k.Z KEYS[q]=KEYS[q] or k return KEYS[q] end RCP=RaycastParams.new RaycastParams.new=function() local t=RCP() t.AddToFilter=function() end return t end
local function run()
'''
src=open('/home/claude/car-game/Assets/City/Map/Tools/BuildLakeForest.luau').read().replace('tiles[key]','tiles[KEY(key)]').replace('tall[V3(x / 256, 0, z / 256)]','tall[KEY(V3(x / 256, 0, z / 256))]')
post='''
end
print(run()) for k,n in NAMES do print(k,n) end print(PAINT.Salt,PAINT.Ground)
for _,o in ALL do local n=rawget(o,"Name") or o.Name if type(n)=="string" then CNT[n]=(CNT[n] or 0)+1 end end for k,n in CNT do if n>2 then print("part",k,n) end end
for _,o in ALL do if o.Name=="CirclePad" or o.Name=="LanternTop" then print(o.Name,o.CFrame.p.X,o.CFrame.p.Y,o.CFrame.p.Z) end end
print("rail left",RR.Size.Z,RR.CFrame.p.X,RR.CFrame.p.Z)
local c=0 for _,o in ALL do if (o.Name=="PostCap" or o.Name=="Chain" or o.Name=="Rope" or o.Name=="StoneEdge") and c<400 then c+=1 if c%60==1 then print(o.Name,o.CFrame.p.X,o.CFrame.p.Y,o.CFrame.p.Z,o.Size.Z) end end end
'''
open('/tmp/fm.luau','w').write(pre+mock+src+post)
