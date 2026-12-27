import sys,json;sys.path.insert(0,'/home/claude/mid')
from base import *
parts=sys.argv[1]
def lu(o):
    if isinstance(o,dict): return '{'+','.join(f'["{k}"]={lu(v)}' for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)): return '{'+','.join(map(lu,o))+'}'
    return json.dumps(o)
t=open('BuildMidtownDistrict.t.luau').read()
pre=t[:t.index('--!nocheck')];tail=t[t.index('\nend\nprint(run())'):]
g=pre.index('local G={');e=pre.index('V.Lerp=')
x0,z0,n,m=-2404,1116,275,515
RB=unary_union([l.buffer(r['width']/2) for r,l in rd if r['id']!='ginmon_ug' and l.intersects(box(-2404,1116,-1300,3180))])
from shapely.prepared import prep
pr=prep(RB)
grid=','.join(str(round(gy(min(x0+a*4,4700),z0+b*4),2)) for b in range(m) for a in range(n))
rg=','.join('1' if pr.contains(Point(x0+a*4,z0+b*4)) else '0' for b in range(m) for a in range(n))
pre=pre[:g]+f'''local LS=loadstring local GS=[[{grid}]] local RSs=[[{rg}]] local G,RO={{}},{{}} for q in GS:gmatch("[^,]+") do G[#G+1]=tonumber(q) end for q in RSs:gmatch("[^,]+") do RO[#RO+1]=q=="1" end
local function ix(x,z) local i=math.clamp(math.floor((x+2404)/4+.5),0,{n-1}) local j=math.clamp(math.floor((z-1116)/4+.5),0,{m-1}) return j*{n}+i+1 end local function gy(x,z) return G[ix(x,z)] end
'''+pre[e:]
d=pre.index('DATA=');q=pre.index('\n',d);pre=pre[:d]+'DATA='+lu(json.load(open(D+'nishi_ground.json')))+pre[q:]
i=pre.rindex('local function run()')
pre=pre[:i]+'''
CM.__add=function(a,b) return m(a.p+b,a.x,a.y,a.z) end CM.__sub=function(a,b) return m(a.p-b,a.x,a.y,a.z) end
do local oi=CM.__index CM.__index=function(s,k) if k=="Rotation" then return m(v(0,0,0),s.x,s.y,s.z) end return oi(s,k) end end
ROADI={Position=v(0,0,0),Parent={Name="x"},Name="Road",CanCollide=true,GetAttribute=function(_,k) return true end,GetFullName=function() return "road" end}
rawset(workspace,"Raycast",nil)
do local old=workspace workspace=setmetatable({Raycast=function(_,o,d,p) local y=gy(o.X,o.Z) if p.FilterType=="Include" then return {Position=v(o.X,y,o.Z),Instance=old,Normal=v(0,1,0)} end if RO[ix(o.X,o.Z)] then return {Position=v(o.X,y+.1,o.Z),Instance=ROADI,Normal=v(0,1,0)} end return nil end},{__index=old}) end
workspace.City=setmetatable({FindFirstChild=function() return nil end},{__index=function(_,k) return nil end})
Region3={new=function() return {ExpandToGrid=function(s) return s end} end} BrickColor={new=function() end}
Random={new=function(sd) math.randomseed(sd) return {NextNumber=function(_,a,b) a=a or 0 b=b or 1 return a+(b-a)*math.random() end,NextInteger=function(_,a,b) return math.random(a,b) end} end}
local ST=setmetatable({WaitForChild=function() return {FindFirstChild=function(_,k) return true end,WaitForChild=function() return {Value="x"} end} end,FindFirstChild=function(_,n) if n:find("Kit") then return kit end return nil end},{})
rawset(ST,"ch",{})
game.GetService=function(_,n) if n=="ServerStorage" then return ST end return {GetTagged=function() return {} end,AddTag=function() end,JSONDecode=function() return DATA end} end
local WC=Instance.new("Folder") WC.Name="City" workspace.City=WC CITY=WC
TTT=workspace.Terrain TTT.ReplaceMaterial=function() end TTT.SetMaterialColor=function() end TTT.FillBall=function(_,p,r) BALLS=BALLS or {} table.insert(BALLS,{p,r}) end
local function run()
'''
src=open('/home/claude/car-game/Assets/City/Map/Tools/BuildNishiGround.luau').read()
open('nishi.t.luau','w').write(pre+src+tail.replace('walk(city,"")','walk(CITY,"")'))
