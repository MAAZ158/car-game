local V={} V.__index=function(s,k) if k=="Magnitude" then return math.sqrt(s.X^2+s.Y^2+s.Z^2) elseif k=="Unit" then return s/s.Magnitude end return V[k] end
local function v(x,y,z) return setmetatable({X=x,Y=y,Z=z,isv=true},V) end
V.__add=function(a,b) return v(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end V.__sub=function(a,b) return v(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
V.__mul=function(a,b) if type(b)=="number" then return v(a.X*b,a.Y*b,a.Z*b) end if type(a)=="number" then return b*a end return v(a.X*b.X,a.Y*b.Y,a.Z*b.Z) end
V.__div=function(a,b) return v(a.X/b,a.Y/b,a.Z/b) end V.__unm=function(a) return a*-1 end
V.Dot=function(a,b) return a.X*b.X+a.Y*b.Y+a.Z*b.Z end V.Cross=function(a,b) return v(a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X) end
Vector3={new=v,yAxis=v(0,1,0)}
local CM={} CM.__index=function(s,k) if k=="Position" then return s.p elseif k=="RightVector" then return s.x elseif k=="UpVector" then return s.y elseif k=="LookVector" then return -s.z end end
local function m(p,x,y,z) return setmetatable({p=p,x=x,y=y,z=z},CM) end
local function rot(c,a) return c.x*a.X+c.y*a.Y+c.z*a.Z end
CM.__mul=function(a,b) if b.isv then return a.p+rot(a,b) end return m(a.p+rot(a,b.p),rot(a,b.x),rot(a,b.y),rot(a,b.z)) end
CFrame={new=function(x,y,z) if type(x)=="table" then x,y,z=x.X,x.Y,x.Z end return m(v(x,y,z),v(1,0,0),v(0,1,0),v(0,0,1)) end,
lookAt=function(a,b) local z=(a-b).Unit local x=Vector3.yAxis:Cross(z).Unit return m(a,x,z:Cross(x),z) end,
fromMatrix=function(p,x,y,z) return m(p,x,y,z) end,
Angles=function(a,b,c) local X=m(v(0,0,0),v(1,0,0),v(0,math.cos(a),math.sin(a)),v(0,-math.sin(a),math.cos(a))) local Y=m(v(0,0,0),v(math.cos(b),0,-math.sin(b)),v(0,1,0),v(math.sin(b),0,math.cos(b))) local Z=m(v(0,0,0),v(math.cos(c),math.sin(c),0),v(-math.sin(c),math.cos(c),0),v(0,0,1)) return X*Y*Z end}
Color3={fromRGB=function(r,g,b) return {r,g,b} end}
local any any=setmetatable({},{__index=function(_,k) return setmetatable({n=k},{__index=function(_,q) return q end}) end}) Enum=any
PhysicalProperties={new=function() return 1 end} RaycastParams={new=function() return {} end} OverlapParams=RaycastParams
OUT={}
local I={} I.__index=I
function I:GetChildren() local r={} for c in self.ch do table.insert(r,c) end return r end
function I:FindFirstChild(n) for c in self.ch do if c.Name==n then return c end end end
function I:Destroy() self.Parent=nil end function I:SetAttribute() end function I:GetFullName() return self.Name end
function I:Clone() local n=Instance.new("Part") for k,x in rawget(self,"pr") do if k~="Parent" then n[k]=x end end return n end
Instance={new=function(c) return setmetatable({pr={},ch={}},{__index=function(s,k) if I[k] then return I[k] end if k=="Position" then return s.pr.CFrame.p end local q=rawget(s,"pr")[k] if q~=nil then return q end if type(k)=="string" then return I.FindFirstChild(s,k) end end,
__newindex=function(s,k,x) if k=="Parent" then if s.pr.Parent then rawget(s.pr.Parent,"ch")[s]=nil end if x then rawget(x,"ch")[s]=true end end s.pr[k]=x end}) end}
local function mk(n,p) local i=Instance.new("Folder") i.Name=n i.Parent=p return i end
workspace=mk("workspace") STORE=mk("store") local city=mk("City",workspace) XW=mk("Expressway",city) RING=mk("ScrambleRing",XW) mk("Terrain",workspace)
rawset(workspace,"Raycast",function(_,o) return {Position=v(o.X,15.6,o.Z),Instance=workspace} end) rawset(workspace,"GetPartBoundsInBox",function() return {} end)
game={PlaceId=101347881120570,GetService=function(_,n) if n=="ServerStorage" then return STORE end return {GetTagged=function() return {} end,AddTag=function() end} end}
-- ring edge as BuildScrambleRing makes it
for k=0,35 do local a=k*math.pi/18 local function fr(r,y) local o=v(math.cos(a),0,math.sin(a)) return m(v(1979.2+o.X*r,y,1108.3+o.Z*r),o,v(0,1,0),o:Cross(v(0,1,0))) end
 local len=2*239*math.tan(math.pi/36)
 local function P(n,s,cf) local p=Instance.new("Part") p.Name=n p.Size=s p.CFrame=cf p.Color={200,200,200} p.Parent=RING end
 for j=0,3 do local pc=(len+.3)/4 local t=-(len+.3)/2+(j+.5)*pc P("RailGlass",v(1,8,pc),fr(238.4,81.5)*CFrame.new(0,0,t)) P("RailKerb",v(2,2.5,pc),fr(238,76.25)*CFrame.new(0,0,t)) end
 for j=0,2 do P("CrashWall",v(6,104,len/3+1),fr(242,123)*CFrame.new(0,0,-len/2+(j+.5)*len/3)) end end
local function run()
