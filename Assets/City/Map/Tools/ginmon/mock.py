import json,subprocess;from base import *
x0,z0,n,m=-1560,990,330,460
grid=[round(gy(x0+i*4,z0+j*4),2) for j in range(m) for i in range(n)]
data=open(D+'ginmon.json').read();src=open('/home/claude/car-game/Assets/City/Map/Tools/BuildGinmon.luau').read().replace('--!nocheck','').replace('local RADIUS = math.huge','local RADIUS = RR')
pre='''
local G={'''+','.join(map(str,grid))+'''}
local function gy(x,z) local i=math.clamp(math.floor((x-(%d))/4),0,%d) local j=math.clamp(math.floor((z-(%d))/4),0,%d) return G[j*%d+i+1] end
'''%(x0,n-1,z0,m-1,n)+r'''
Vector3int16={new=function() end} local V={} local function v(x,y,z) return setmetatable({X=x,Y=y,Z=z},V) end
V.__add=function(a,b) return v(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end V.__sub=function(a,b) return v(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end V.__unm=function(a) return v(-a.X,-a.Y,-a.Z) end
V.__mul=function(a,b) if type(a)=="number" then a,b=b,a end if type(b)=="number" then return v(a.X*b,a.Y*b,a.Z*b) end return v(a.X*b.X,a.Y*b.Y,a.Z*b.Z) end V.__div=function(a,b) return a*(1/b) end
V.__index=function(a,k) if k=="Magnitude" then return math.sqrt(a.X^2+a.Y^2+a.Z^2) elseif k=="Unit" then return a/a.Magnitude end end
Vector3={new=v,one=v(1,1,1),zAxis=v(0,0,1),xAxis=v(1,0,0)}
local C={} local function c(p,x,y,z) return setmetatable({p=p,x=x,y=y,z=z},C) end
local function cr(a,b) return v(a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X) end
local function rot(s,q) return s.x*q.X+s.y*q.Y+s.z*q.Z end
C.__index=function(s,k) if k=="X" or k=="Y" or k=="Z" then return s.p[k] elseif k=="Position" then return s.p end end
C.__mul=function(a,b) if getmetatable(b)==V then return a.p+rot(a,b) end return c(a.p+rot(a,b.p),rot(a,b.x),rot(a,b.y),rot(a,b.z)) end
C.__add=function(a,b) return c(a.p+b,a.x,a.y,a.z) end
CFrame={new=function(x,y,z) if type(x)=="table" then return c(x,v(1,0,0),v(0,1,0),v(0,0,1)) end return c(v(x,y,z),v(1,0,0),v(0,1,0),v(0,0,1)) end,
lookAt=function(a,b) local z=(a-b).Unit local x=cr(v(0,1,0),z).Unit return c(a,x,cr(z,x),z) end,
Angles=function(a,b,g) local function R(ax,t) local s,o=math.sin(t),math.cos(t) if ax==1 then return c(v(0,0,0),v(1,0,0),v(0,o,s),v(0,-s,o)) elseif ax==2 then return c(v(0,0,0),v(o,0,-s),v(0,1,0),v(s,0,o)) else return c(v(0,0,0),v(o,s,0),v(-s,o,0),v(0,0,1)) end end return R(1,a)*R(2,b)*R(3,g) end}
Color3={fromRGB=function(...) return {...} end,new=function(...) return {...} end}
Enum=setmetatable({},{__index=function(_,k) return setmetatable({},{__index=function(_,j) return k.."."..j end}) end})
OUT={} BLD={}
Instance={new=function(k) local o={ClassName=k} o.SetAttribute=function() end if k=="Part" then OUT[#OUT+1]=o end return o end}
RaycastParams={new=function() return {} end} OverlapParams=RaycastParams
local kitm={FindFirstChild=function(_,n) return {Clone=function() local m={Name=n} m.PivotTo=function(_,cf) BLD[#BLD+1]={n,cf} end m.GetDescendants=function() return {} end m.FindFirstChild=function() return {} end return m end,FindFirstChild=function(_,q) return {Size=Vector3.new(27,70,0.5),CFrame={},Clone=function() return {} end} end,GetPivot=function() return {ToObjectSpace=function() return {Rotation=CFrame.new(0,0,0)} end} end} end}
CUTS={} local T={FillBlock=function(_,cf,sz) CUTS[#CUTS+1]=sz.Y end,SetMaterialColor=function() end,ReplaceMaterial=function() end} Region3={new=function(a,b) return {ExpandToGrid=function(self) return self end} end} workspace={Terrain=T,City={GetDescendants=function() return {} end},Raycast=function(_,o,d,p) if p.IgnoreWater then return {Position=v(o.X,gy(o.X,o.Z),o.Z)} end end,GetPartBoundsInBox=function() return {} end}
task={wait=function() end}
local J=(function() local s=DATA local i=1
 local function ws() i=s:find("%S",i) or i end local val
 function val() ws() local ch=s:sub(i,i) if ch=="{" then local t={} i+=1 ws() if s:sub(i,i)=="}" then i+=1 return t end while true do ws() local k=val() ws() i+=1 t[k]=val() ws() local e=s:sub(i,i) i+=1 if e=="}" then return t end end
 elseif ch=="[" then local t={} i+=1 ws() if s:sub(i,i)=="]" then i+=1 return t end while true do t[#t+1]=val() ws() local e=s:sub(i,i) i+=1 if e=="]" then return t end end
 elseif ch=='"' then local e=s:find('"',i+1,true) local r=s:sub(i+1,e-1) i=e+1 return r else local a,b=s:find("^[%-%d%.eE%+]+",i) local r=tonumber(s:sub(a,b)) i=b+1 return r end end return val() end)()
local sv={CollectionService={GetTagged=function() return {} end,AddTag=function() end},HttpService={JSONDecode=function() return J end}}
local w={} w.WaitForChild=function() return w end w.Value=1 w.FindFirstChild=function(_,n) if n:find('Terrain') then return nil end return kitm end sv.ServerStorage=w
game={PlaceId=101347881120570,GetService=function(_,k) return sv[k] end}
'''
tail='''
local c={} for _,o in OUT do c[o.Name]=(c[o.Name] or 0)+1 end local s="" for k,v in c do s..=k.."="..v.." " end print(s) local q={} for _,b in BLD do q[b[1]]=(q[b[1]] or 0)+1 if b[1]:find("Arcade") or b[1]:find("Cafe") or b[1]:find("Fountain") then print(b[1],b[2].X,b[2].Y,b[2].Z) end end for k,v in q do print(k,v) end
local f=0 for _,o in OUT do if o.Name=="Foundation" then  f=math.max(f,o.Size.Y) end end print("tallest foundation",f,"cuts",#CUTS,"thickest",#CUTS>0 and math.max(unpack(CUTS)))
for _,o in OUT do if o.Name=="Forecourt" or o.Name=="Lawn" or o.Name=="ArcadeRidge" or o.Name=="ForecourtDrive" or o.Name=="ParkingDrive" then print(o.Name,o.CFrame.X,o.CFrame.Y+o.Size.Y/2,o.CFrame.Z,"slope",o.CFrame.y.Y) end end'''
for R in('430','math.huge'):
    open('s.luau','w').write('DATA=[==['+data+']==]\nRR='+R+'\n'+pre+'\nlocal function run()\n'+src+'\nend\nprint(run())\n'+tail)
    q=subprocess.run(['/tmp/luau/luau','s.luau'],capture_output=True,text=True);print(q.stdout[:2600],q.stderr[:700])
