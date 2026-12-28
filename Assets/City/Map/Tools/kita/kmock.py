# test bed for BuildKitaGround: real terrain heights as voxels, roads as a raster
import sys,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
def lu(o):
    if isinstance(o,dict): return '{'+','.join(f'["{k}"]={lu(v)}' for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)): return '{'+','.join(map(lu,o))+'}'
    return json.dumps(o)
t=open('nishi.t.luau').read();pre=t[:t.index('local LS=loadstring')];tail=t[t.index('\nend\nprint(run())'):]
src=open('/home/claude/car-game/Assets/City/Map/Tools/BuildKitaGround.luau').read()
x0,z0,n,m=-2160,-1080,305,285
from shapely.prepared import prep
pr=prep(EX.buffer(.5));grid=','.join(str(round(gy(x0+a*4+2,z0+b*4+2),2)) for b in range(m) for a in range(n));rg=''.join('1' if pr.contains(Point(x0+a*4+2,z0+b*4+2)) else '0' for b in range(m) for a in range(n))
mock=f'''local GS=[[{grid}]] local RS=[[{rg}]] local x0,z0,n,m={x0},{z0},{n},{m} local HT=[[{open(D+"kita_heights.txt").read()}]] DATA={lu(json.load(open(D+"kita_ground.json")))}
'''+r'''
local B=buffer.create(n*m*32*4) local G={} for q in GS:gmatch("[^,]+") do G[#G+1]=tonumber(q) end
for c=0,n*m-1 do for k=0,31 do buffer.writef32(B,(c*32+k)*4,math.clamp((G[c+1]+16-k*4)/4,0,1)) end end
local function ci(x,z) return math.clamp(math.floor((z-z0)/4),0,m-1)*n+math.clamp(math.floor((x-x0)/4),0,n-1) end
local function down(x,z,y,len) local c=ci(x,z) for k=math.min(31,math.floor((y+16)/4)),0,-1 do local o=buffer.readf32(B,(c*32+k)*4) if o>.02 then local top=k*4-16+o*4 if top<=y+4 then if top<y-len then return nil end return math.min(top,y) end end end end
local VM=getmetatable(v(0,0,0)) do local oi=VM.__index VM.__index=function(s,k) if k=="Lerp" then return function(a,b,t) return v(a.X+(b.X-a.X)*t,a.Y+(b.Y-a.Y)*t,a.Z+(b.Z-a.Z)*t) end end if type(oi)=="function" then return oi(s,k) end return oi[k] end end
CM.__add=function(a,b) return m_(a.p+b,a.x,a.y,a.z) end CM.__sub=function(a,b) return m_(a.p-b,a.x,a.y,a.z) end
do local oi=CM.__index CM.__index=function(s,k) if k=="X" or k=="Y" or k=="Z" then return s.p[k] end if k=="Rotation" then return m_(v(0,0,0),s.x,s.y,s.z) end return oi(s,k) end end
game.PlaceId=101347881120570
local TER={} local ROADI={Position=v(0,0,0),Parent={Name="x"},Name="Road",CanCollide=true,GetAttribute=function(_,k) return true end,GetFullName=function() return "road" end}
Vector3int16={new=function(a,b,c) return {a,b,c} end} Region3int16={new=function(a,b) return {a,b} end} Region3={new=function(a,b) return {a=a,b=b,ExpandToGrid=function(s) return s end} end}
function TER:CopyRegion() return Instance.new("Folder") end function TER:PasteRegion() end function TER:ReplaceMaterial() end
FILLS=0 VC={} Vector2={new=function(a,b) local k=a..'|'..b VC[k]=VC[k] or {X=a,Y=b,Z=b} return VC[k] end} Vector3.one=v(1,1,1) do local cn=CFrame.new CFrame.new=function(x,y,z) if type(x)=="table" then return cn(x.X,x.Y,x.Z) end return cn(x,y,z) end end BrickColor={new=function() end} Enum_Ball=1
function TER:FillBlock(cf,s,mat) FILLS+=1 local r=math.sqrt(s.X^2+s.Z^2)/2+4 for z=cf.p.Z-r,cf.p.Z+r,4 do for x=cf.p.X-r,cf.p.X+r,4 do local cx,cz=math.floor((x-x0)/4)*4+x0+2,math.floor((z-z0)/4)*4+z0+2 for k=0,31 do local d=v(cx,k*4-14,cz)-cf.p local a,b,c=d:Dot(cf.x),d:Dot(cf.y),d:Dot(cf.z) if math.abs(a)<s.X/2 and math.abs(c)<s.Z/2 and math.abs(b)<s.Y/2 then buffer.writef32(B,(ci(cx,cz)*32+k)*4,0) end end end end end
function TER:ReadVoxels(r) local M_,O={}, {} for ix=1,(r.b.X-r.a.X)/4 do M_[ix],O[ix]={},{} for iy=1,32 do M_[ix][iy],O[ix][iy]={},{} for iz=1,(r.b.Z-r.a.Z)/4 do local o=buffer.readf32(B,(ci(r.a.X+ix*4-2,r.a.Z+iz*4-2)*32+iy-1)*4) M_[ix][iy][iz],O[ix][iy][iz]=if o>0 then 1 else Enum.Material.Air,o end end end return M_,O end
function TER:WriteVoxels(r,_,M_,O) for ix,a in O do for iy,b in a do for iz,o in b do assert(o==o,"nan") buffer.writef32(B,(ci(r.a.X+ix*4-2,r.a.Z+iz*4-2)*32+iy-1)*4,o) end end end end
Enum={Material=setmetatable({},{__index=function(_,k) return k end}),RaycastFilterType={Include="Include",Exclude="Exclude"},PartType={Cylinder=1,Ball=2},NormalId={Bottom=1,Front=2},SurfaceType={Smooth=0}}
RaycastParams={new=function() return {} end} OverlapParams=RaycastParams
workspace=setmetatable({Terrain=TER,Raycast=function(_,o,d,p) local ter=p.FilterType=="Include" and p.FilterDescendantsInstances[1]==TER if ter then local y=down(o.X,o.Z,o.Y,-d.Y) return y and {Position=v(o.X,y,o.Z),Instance=TER,Normal=v(0,1,0)} end if p.FilterType=="Include" then return nil end
 if RS:byte(ci(o.X,o.Z)+1)==49 then local y=G[ci(o.X,o.Z)+1]+.5 if y<=o.Y and y>=o.Y+d.Y then return {Position=v(o.X,y,o.Z),Instance=ROADI,Normal=v(0,1,0)} end end return nil end,GetPartBoundsInBox=function() return {} end,FindFirstChild=function() return CITY end},{})
Random={new=function(sd) math.randomseed(sd) return {NextNumber=function(_,a,b) a=a or 0 b=b or 1 return a+(b-a)*math.random() end} end}
CITY=Instance.new("Folder") CITY.Name="City" rawset(workspace,"City",CITY) KM={}
local kit={FindFirstChild=function(_,nm) return {Clone=function() return {GetScale=function() return 1 end,ScaleTo=function() end,GetDescendants=function() return {} end,PivotTo=function(s,cf) table.insert(KM,{nm,cf}) end,ch={}} end} end}
local STO=setmetatable({WaitForChild=function() return {FindFirstChild=function() return true end,WaitForChild=function(_,q) return {Value=if q=="KitaHeights" then HT else "x"} end} end,FindFirstChild=function(_,q) if q:find("Kit") and not q:find("Kita_") then return kit end return nil end,MapV2Data={WaitForChild=function(_,q) return {Value=HT} end}},{}) rawset(STO,"ch",{})
game.GetService=function(_,q) if q=="ServerStorage" then return STO end return {GetTagged=function() return {} end,AddTag=function() end,JSONDecode=function() return DATA end} end
task={wait=function() end}
local function run()
'''
mock=mock.replace('m_(','mkcf(');pre=pre.replace('local function rot(c,a)','mkcf=m\nlocal function rot(c,a)',1)
post='''
end
print(run())
local function walk(i,path) for c in rawget(i,"ch") do if c.pr.Size then local f,s,c3=c.pr.CFrame,c.pr.Size,c.pr.Color print("P",path,c.Name,f.p.X,f.p.Y,f.p.Z,f.x.X,f.x.Y,f.x.Z,f.y.X,f.y.Y,f.y.Z,f.z.X,f.z.Y,f.z.Z,s.X,s.Y,s.Z,c3[1],c3[2],c3[3]) else walk(c,c.Name) end end end
walk(CITY,"") for _,k in KM do print("B",k[1],k[2].p.X,k[2].p.Y,k[2].p.Z,-k[2].z.X,-k[2].z.Z) end
print("FILLS",FILLS)
do local bad,thin=0,99 for _,t in (DATA0 or DATA).tunnel do for f=0,1,.25 do local x,y,z=t[1]+(t[4]-t[1])*f,t[3]+(t[6]-t[3])*f,t[2]+(t[5]-t[2])*f for d=-13.5,13.5,3 do for h=1,18 do local k=math.floor((y+h+16)/4) if buffer.readf32(B,(ci(x,z+d)*32+k)*4)*4+k*4-16>y+h then bad+=1 end end if t[7]==1 then thin=math.min(thin,down(x,z+d,110,200)-(y+22)) end end end end print("tunnel: earth inside",bad,"least earth above the roof",thin) end
for j=0,m-1 do local t={} for i=0,n-1 do t[#t+1]=string.format("%.2f",down(x0+i*4+2,z0+j*4+2,110,200) or -99) end print("G",table.concat(t,",")) end
'''

src2=open('/home/claude/car-game/Assets/City/Map/Tools/BuildKita.luau').read().replace('m:FindFirstChild("Rooms")','nil').replace('(last[k].WorldPosition - tips[k].WorldPosition).Magnitude','60')
mid='''
end
print(run())
DATA0=DATA DATA='''+lu(json.load(open(D+"kita_buildings.json")))+'''
do -- parts of the ground step answer rays from now on
local C={} local function add(i) for c in rawget(i,"ch") do if c.pr.Size then local f,s=c.pr.CFrame,c.pr.Size local r=math.sqrt(s.X^2+s.Z^2+s.Y^2)/2 if c.pr.CanQuery~=false then for a=math.floor((f.p.X-r)/16),math.floor((f.p.X+r)/16) do for b=math.floor((f.p.Z-r)/16),math.floor((f.p.Z+r)/16) do local k=a*1000+b C[k]=C[k] or {} table.insert(C[k],c) end end end else add(c) end end end add(CITY)
local cyl=function(c) return c.pr.Shape~=nil end
local R0=getmetatable(workspace)
rawset(workspace,"Raycast",function(_,o,d,p) local best if p.FilterType=="Include" and p.FilterDescendantsInstances[1]==TER then local y=down(o.X,o.Z,o.Y,-d.Y) return y and {Position=v(o.X,y,o.Z),Instance=TER,Normal=v(0,1,0)} end
 for _,c in C[math.floor(o.X/16)*1000+math.floor(o.Z/16)] or {} do local f,s=c.pr.CFrame,c.pr.Size if f.y.Y>.7 then local t=f.p+f.y*(s.Y/2) local y=t.Y-((o.X-t.X)*f.y.X+(o.Z-t.Z)*f.y.Z)/f.y.Y local q=v(o.X,y,o.Z)-f.p if math.abs(q:Dot(f.x))<=s.X/2 and math.abs(q:Dot(f.z))<=s.Z/2 and y<=o.Y and y>=o.Y+d.Y and (not best or y>best.Position.Y) then best={Position=v(o.X,y,o.Z),Instance=c,Normal=f.y} end end end
 if p.FilterType~="Include" and RS:byte(ci(o.X,o.Z)+1)==49 then local y=G[ci(o.X,o.Z)+1]+.5 if y<=o.Y and y>=o.Y+d.Y and (not best or y>best.Position.Y) then best={Position=v(o.X,y,o.Z),Instance=ROADI,Normal=v(0,1,0)} end end return best end)
end
local function run2()
'''
post=post.replace('print(run())','print(run2())')
src3=open('/home/claude/car-game/Assets/City/Map/Tools/FinishKitaStreets.luau').read().replace('return Vector3.new(a, 0, b)','return Vector2.new(a, b)')
mid2='''
end
print(run2())
DATA='''+lu(json.load(open(D+"kita_streets.json")))+'''
local function run3()
'''
post=post.replace('print(run2())','print(run3())')
open('kita.t.luau','w').write(pre+mock+src+mid+"return 0"+mid2+src3+post)
