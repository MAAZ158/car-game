import sys,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
def lu(o):
    if isinstance(o,dict): return '{'+','.join(f'["{k}"]={lu(v)}' for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)): return '{'+','.join(map(lu,o))+'}'
    return json.dumps(o)
t=open('/home/claude/rb/t/nishi.t.luau').read();pre=t[:t.index('local LS=loadstring')].replace('local function rot(c,a)','mkcf=m\nlocal function rot(c,a)',1)
g=','.join(str(round(gy(min(-200+a*8,4740),min(3960+b*8,4740)),2)) for b in range(100) for a in range(622))
mock=f'local GS=[[{g}]] local DATA={lu(json.load(open(D+"hanamori_forest.json")))}\n'+r'''
local G={} for q in GS:gmatch("[^,]+") do G[#G+1]=tonumber(q) end
local function hh(x,z) return G[math.clamp(math.floor((z-3960)/8+.5),0,99)*622+math.clamp(math.floor((x+200)/8+.5),0,621)+1] end
CM.__add=function(a,b) return mkcf(a.p+b,a.x,a.y,a.z) end
CFrame.fromAxisAngle=function(k,a) local function r(q) return q*math.cos(a)+k:Cross(q)*math.sin(a)+k*(k:Dot(q)*(1-math.cos(a))) end return mkcf(v(0,0,0),r(v(1,0,0)),r(v(0,1,0)),r(v(0,0,1))) end
local mat=setmetatable({},{__index=function(_,k) return k end}) Enum={Material=mat,RaycastFilterType={Include=1,Exclude=2},NormalId={Bottom=1}}
local cells,VC={},{} local V0=Vector3.new
RAW=0 local real=v VK={} Vector3={new=function(a,b,c) return real(a,b,c) end}
local TER={SetMaterialColor=function() end,CopyRegion=function() RAW+=1 return Instance.new("Folder") end}
function TER:ReadVoxels(r) local A,O={}, {} for x=1,64 do A[x],O[x]={},{} for y=1,16 do A[x][y],O[x][y]={},{} for z=1,64 do local h=hh(r.a.X+x*4-2,r.a.Z+z*4-2) local o=math.clamp((h+16-(y-1)*4)/4,0,1) A[x][y][z],O[x][y][z]=if o>0 then "LeafyGrass" else "Air",o end end end return A,O end
PAINT={} function TER:WriteVoxels(r,_,A,O) for x=1,64 do for y=1,16 do for z=1,64 do local q=A[x][y][z] if q=="Salt" or q=="Ground" then PAINT[q]=(PAINT[q] or 0)+1 end end end end end
Region3={new=function(a,b) return {a=a,b=b} end} Region3int16={new=function() return {} end} Vector3int16=Region3int16 Vector2={new=function() return {} end}
RaycastParams={new=function() return {} end} OverlapParams=RaycastParams NumberRange=Vector2 NumberSequence=Vector2 ColorSequence=Vector2
workspace={Terrain=TER,City=Instance.new("Folder"),Raycast=function(_,o) local y=hh(o.X,o.Z) return {Position=real(o.X,y,o.Z),Normal=real(0,1,0),Material="LeafyGrass"} end,GetPartBoundsInBox=function() return {} end}
game.PlaceId=101347881120570 NAMES={} LEANS={}
local function tree(n) return {GetScale=function() return 1 end,Clone=function() NAMES[n]=(NAMES[n] or 0)+1 return {ScaleTo=function() end,GetChildren=function() return {} end,PivotTo=function(_,cf) table.insert(LEANS,cf) end} end} end
local kit={FindFirstChild=function(_,n) return tree(n) end,GetAttribute=function() return "rbxassetid://1" end}
local STO={FindFirstChild=function(_,n) if n=="ForestKit" then return kit end end,WaitForChild=function(s) return s end,Value="x"}
game.GetService=function(_,q) if q=="ServerStorage" then return STO end return {JSONDecode=function() return DATA end,AddTag=function() end} end task={wait=function() end}
Random={new=function(sd) math.randomseed(sd) return {NextNumber=function(_,a,b) a=a or 0 b=b or 1 return a+(b-a)*math.random() end} end}
local function run()
'''
src=open('/home/claude/car-game/Assets/City/Map/Tools/BuildForest.luau').read().replace('local paint = {}','local paint = setmetatable({},{__newindex=function(t,k,x) local s=k.X.."|"..k.Z VK[s]=VK[s] or k rawset(t,VK[s],x) end})').replace('	tiles[t] = tiles[t] or {}','	local s=t.X.."/"..t.Z VK[s]=VK[s] or t t=VK[s] tiles[t] = tiles[t] or {}')
post='''
end
print(run()) for k,n in NAMES do print(k,n) end print(PAINT.Salt,PAINT.Ground)
local worst,ok=0,0 for i,cf in LEANS do local t=DATA.trees[i] local a=math.rad(t[7]) local d=cf.y.X*math.cos(a)+cf.y.Z*math.sin(a) if t[6]>2 then worst+=1 if math.abs(d-math.sin(math.rad(t[6])))<.01 then ok+=1 end end end print("leans the right way",ok,"of",worst)
'''
open('/tmp/fm.luau','w').write(pre+mock+src+post)
