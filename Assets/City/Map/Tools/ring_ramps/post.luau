end
print(run())
local function walk(i,path) for c in rawget(i,"ch") do if c.pr.Size then local f,s,c3=c.pr.CFrame,c.pr.Size,c.pr.Color print("P",path,c.Name,f.p.X,f.p.Y,f.p.Z,f.x.X,f.x.Y,f.x.Z,f.y.X,f.y.Y,f.y.Z,f.z.X,f.z.Y,f.z.Z,s.X,s.Y,s.Z,c3[1],c3[2],c3[3]) else walk(c,c.Name) end end end
walk(XW,"")
