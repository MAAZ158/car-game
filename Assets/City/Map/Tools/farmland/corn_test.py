import json
D='/home/claude/car-game/Assets/City/Map/Data/';T='/home/claude/car-game/Assets/City/Map/Tools/'
def q(s): return '[==['+s+']==]'
g=json.load(open(D+'farmland_1.json'));p=json.load(open(D+'farmland_2.json'))
def lu(o):
    if isinstance(o,dict): return '{'+','.join(f'["{k}"]={lu(v)}' for k,v in o.items())+'}'
    if isinstance(o,list): return '{'+','.join(map(lu,o))+'}'
    return json.dumps(o)
m=r'''
local Vm={} local function v(x,y,z) return setmetatable({X=x or 0,Y=y or 0,Z=z or 0},Vm) end
Vm.__index=function(a,k) if k=="Magnitude" then return math.sqrt(a.X^2+a.Y^2+a.Z^2) elseif k=="Unit" then local m=math.sqrt(a.X^2+a.Y^2+a.Z^2) return v(a.X/m,a.Y/m,a.Z/m) elseif k=="Cross" then return function(a,b) return v(a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X) end elseif k=="Dot" then return function(a,b) return a.X*b.X+a.Y*b.Y+a.Z*b.Z end end end
Vm.__add=function(a,b) return v(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end Vm.__sub=function(a,b) return v(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end Vm.__unm=function(a) return v(-a.X,-a.Y,-a.Z) end
Vm.__mul=function(a,b) if type(b)=="number" then return v(a.X*b,a.Y*b,a.Z*b) elseif type(a)=="number" then return v(b.X*a,b.Y*a,b.Z*a) end return v(a.X*b.X,a.Y*b.Y,a.Z*b.Z) end Vm.__div=function(a,b) return v(a.X/b,a.Y/b,a.Z/b) end
Vector3={new=v,yAxis=v(0,1,0)} Vector2={new=v}
local Cm={} local function c(p,x,y,z) return setmetatable({Position=p,x=x,y=y,z=z},Cm) end
local function tov(a,q) return a.x*q.X+a.y*q.Y+a.z*q.Z end
Cm.__index=function(a,k) if k=="LookVector" then return -a.z elseif k=="RightVector" then return a.x elseif k=="UpVector" then return a.y elseif k=="ToObjectSpace" then return function(a,b) local function i(q) return v(a.x:Dot(q),a.y:Dot(q),a.z:Dot(q)) end return c(i(b.Position-a.Position),i(b.x),i(b.y),i(b.z)) end end end
Cm.__mul=function(a,b) if getmetatable(b)==Vm then return a.Position+tov(a,b) end return c(a.Position+tov(a,b.Position),tov(a,b.x),tov(a,b.y),tov(a,b.z)) end
CFrame={new=function(x,y,z) if type(x)=="table" then return c(x,v(1,0,0),v(0,1,0),v(0,0,1)) end return c(v(x,y,z),v(1,0,0),v(0,1,0),v(0,0,1)) end}
CFrame.fromAxisAngle=function(k,a) local function r(q) return q*math.cos(a)+k:Cross(q)*math.sin(a)+k*(k:Dot(q)*(1-math.cos(a))) end return c(v(),r(v(1,0,0)),r(v(0,1,0)),r(v(0,0,1))) end
CFrame.Angles=function(x,y,z) return CFrame.fromAxisAngle(v(1,0,0),x)*CFrame.fromAxisAngle(v(0,1,0),y)*CFrame.fromAxisAngle(v(0,0,1),z) end
CFrame.fromMatrix=function(p,x,y) return c(p,x,y,x:Cross(y)) end
CFrame.lookAt=function(p,q) local z=(p-q).Unit local x=(v(0,1,0)):Cross(z).Unit return c(p,x,z:Cross(x),z) end
Color3={fromRGB=function() return {} end,new=function() return {} end} ColorSequence={new=function() return {} end} NumberSequence=ColorSequence NumberRange=ColorSequence NumberSequenceKeypoint=ColorSequence
Enum=setmetatable({},{__index=function(_,k) return setmetatable({},{__index=function(_,j) return j end}) end})
local function inst(cl) local o={ClassName=cl,kids={},at={}} local pr
o.SetAttribute=function(s,k,x) o.at[k]=x end o.GetAttribute=function(s,k) return o.at[k] end o.GetChildren=function() return o.kids end o.IsA=function(s,k) return cl==k end
o.WaitForChild=function(s,n) for _,k in o.kids do if k.Name==n then return k end end error("no "..n) end o.FindFirstChild=function(s,n) for _,k in o.kids do if k.Name==n then return k end end end
o.Emit=function(s,n) EMIT=(EMIT or 0)+n end
o.Clone=function() local q=inst(cl) q.Name=o.Name q.Size=o.Size q.CFrame=o.CFrame for k,x in o.at do q.at[k]=x end CLONES=(CLONES or 0)+1 return q end
return setmetatable({},{__index=function(_,k) if k=="Parent" then return pr end local r=o[k] if r==nil then for _,x in o.kids do if x.Name==k then return x end end end return r end,__newindex=function(s,k,x) if k=="Parent" then pr=x if x then table.insert(x.kids,s) end else o[k]=x end end}) end
Instance={new=inst}
local corn,data,RS=inst("Folder"),inst("Folder"),inst("RS") corn.Name="FarmCorn" data.Name="FarmData" corn.Parent=RS data.Parent=RS
for _,n in {"Corn_Near_V1","Corn_Near_V2","Corn_Near_V3","Corn_Mid_V1","Corn_Mid_V2","Corn_Far","Corn_Top","Corn_Flat_V1","Corn_Flat_V2"} do for k=1,3 do local p=inst("MeshPart") p.Name=n.."_"..k p.Size=v(9,9.4,9) p:SetAttribute("Center",v(0,4.7,0)) p.Parent=corn end end
for n,t in {Ground=1,Blocks=2} do local s=inst("StringValue") s.Name=n s.Value=t s.Parent=data end
workspace=inst("Workspace") workspace.CurrentCamera={CFrame=CFrame.new(-3900,60,300)} workspace.GlobalWind=v(6,0,3)
local MOVED=0 rawset=rawset
local wsb=workspace workspace=setmetatable({},{__index=function(_,k) if k=="BulkMoveTo" then return function(_,P,C) assert(#P==#C) MOVED+=#P for i,p in P do p.CFrame=C[i] end end end return wsb[k] end,__newindex=function(_,k,x) wsb[k]=x end})
CARS=inst("Folder") CARS.Name="Cars" CARS.Parent=wsb
script=inst("Script") script.AttributeChanged={Connect=function() end}
local beat local NOW=100
local o_clock=os.clock os={clock=function() return NOW end}
UserSettings=function() error("no") end
local DT={GROUND_,BLOCKS_}
game={GetService=function(_,n) if n=="ReplicatedStorage" then return RS elseif n=="RunService" then return {Heartbeat={Connect=function(_,f) beat=f end}} elseif n=="HttpService" then return {JSONDecode=function(_,x) return DT[x] end} end return {TouchEnabled=TOUCH_} end}
'''.replace('GROUND_',lu(g)).replace('BLOCKS_',lu(p))
t=r'''
local function count() local f={} local home=wsb:FindFirstChild("CornField") local all,out=0,0 for _,p in home.kids do if p.ClassName=="MeshPart" then all+=1 if p.CFrame.Position.Y<5000 then out+=1 local n=p.Name:match("Corn_%a+") f[n]=(f[n] or 0)+1 end end end local s="" for k,x in f do s=s..k.." "..x.." " end return s.."out "..out.." of "..all end
local function car(x,z,y) local m=inst("Model") m.Name="Car" local pv m.Move=function(cf) pv=cf end m.GetPivot=function() return pv end m.GetBoundingBox=function() return pv,v(7,4,16) end m.Parent=CARS return m end
local t0=o_clock() local worst=0
local function run(n,f) for i=1,n do NOW+=1/60 if f then f(i) end local a=o_clock() beat(1/60) worst=math.max(worst,o_clock()-a) end end
MOVED=0 run(200) print("settled:",count()) 
MOVED=0 run(60) print("moved per frame at rest",MOVED/60)
local groundY=function(x,z) return 55 end
-- one car drives 60 studs/s along x; its ground height from the plan
local H=DT[1] local CO={} for i=0,63 do CO[("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"):byte(i+1)]=i end
local function gr(x,z) local i,j=math.floor((x-H.x0)/H.step),math.floor((z-H.z0)/H.step) local r=H.rows[j+1] return H.low+.02*(CO[r:byte(2*i+1)]*64+CO[r:byte(2*i+2)]) end
local m=car() local X=-3950 m.Move(CFrame.lookAt(v(X,gr(X,300)+2.5,300),v(X+1,gr(X,300)+2.5,300)))
run(180,function() X+=1 m.Move(CFrame.lookAt(v(X,gr(X,300)+2.5,300),v(X+1,gr(X,300)+2.5,300))) end) print("after 3 s driving at 60:",count(),"emitted",EMIT)
run(100) print("car stands, 1.7 s later:",count())
m.Move(CFrame.lookAt(v(-3000,500,-3000),v(-3001,500,-3000))) run(150) print("car gone, 4.2 s after it stopped:",count()) run(260) print("8.5 s after:",count())
-- far car, 450 from the camera
local X2=-3500 run(120,function() X2+=2 m.Move(CFrame.lookAt(v(X2,gr(X2,300)+2.5,300),v(X2+1,gr(X2,300)+2.5,300))) end) print("car far away at 120:",count())
m.Move(CFrame.lookAt(v(-3000,500,-3000),v(-3001,500,-3000))) run(420) print("grown again:",count())
-- jump: 8 above the ground
run(30,function() X+=1 m.Move(CFrame.lookAt(v(X,gr(X,300)+10.5,300),v(X+1,gr(X,300)+10.5,300))) end) print("jumping:",count())
-- camera races over the fields at 200 studs/s
local cx=-3900 run(480,function() cx+=3.3 wsb.CurrentCamera={CFrame=CFrame.new(cx,50,320)} end) print("camera after 1,600 studs:",count())
run(200) print("rested:",count())
-- bases right? every standing near piece stands on the ground
wsb.CurrentCamera={CFrame=CFrame.new(9000,50,320)} run(5) print("left the farmland:",count()) wsb.CurrentCamera={CFrame=CFrame.new(-3000,50,800)} run(300) print("back:",count())
print("slowest frame (test machine, slow) ms",worst*1000,"total s",o_clock()-t0)
'''
import sys
touch=sys.argv[1]
open(f'/tmp/cf_{touch}.luau','w').write(m.replace('TOUCH_',touch)+open(T+'CornField.client.luau').read()+t)
