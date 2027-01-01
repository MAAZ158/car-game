from farm import *
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True);S=1/.28;HZ=(.80,.55,.33)
def haze(m,far=900):
    nt=m.node_tree;o=nt.nodes['Material Output'];src=o.inputs[0].links[0].from_socket;c=nt.nodes.new('ShaderNodeCameraData');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*HZ,1);e.inputs[1].default_value=.95;f=nt.nodes.new('ShaderNodeMath');f.operation='DIVIDE';f.inputs[1].default_value=-far;nt.links.new(c.outputs['View Distance'],f.inputs[0]);x=nt.nodes.new('ShaderNodeMath');x.operation='EXPONENT';nt.links.new(f.outputs[0],x.inputs[0]);mx=nt.nodes.new('ShaderNodeMixShader');nt.links.new(x.outputs[0],mx.inputs[0]);nt.links.new(e.outputs[0],mx.inputs[1]);nt.links.new(src,mx.inputs[2])
    al=[n for n in nt.nodes if n.type=='MIX_SHADER' and n.inputs[1].links and n.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT']
    if al: mx.inputs[2].links[0].from_node;t=nt.nodes.new('ShaderNodeMixShader');nt.links.new(al[0].inputs[0].links[0].from_socket,t.inputs[0]);nt.links.new(al[0].inputs[1].links[0].from_socket,t.inputs[1]);nt.links.new(al[0].inputs[2].links[0].from_socket,mx.inputs[2]);nt.links.new(mx.outputs[0],t.inputs[2]);nt.links.new(t.outputs[0],o.inputs[0])
    else: nt.links.new(mx.outputs[0],o.inputs[0])
    return m
ML={k:haze(mat(k,v,k!='Top')) for k,v in dict(Corn='Corn_Leaf.png',Rows='Corn_Row.png',Top='Corn_Top.png',Card='Corn_Card.png').items()}
def tex(n): 
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(OUT2+n+'.png');nt.links.new(i.outputs[0],b.inputs[0]);b.inputs['Roughness'].default_value=.85;return haze(m)
def plain(n,c,e=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=.9
    if e: b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    return haze(m)
MT={n:tex(n) for n in('Farm_Wood','Farm_Paint','Farm_Red','Farm_Tin','Farm_Straw')};MT.update(Stone=plain('Stone',(.28,.25,.22)),Glass=plain('Glass',(.05,.06,.07)),Glow=plain('Glow',(1,.55,.2),1.6))
src={}
for n in('Corn_Near_V1','Corn_Near_V2','Corn_Near_V3','Corn_Mid_V1','Corn_Mid_V2','Corn_Far','Corn_Flat_V1','Corn_Flat_V2'):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=OUT+n+'.fbx');src[n]=[]
    for q in [q for q in bpy.data.objects if q not in b]: q.data.materials.clear();q.data.materials.append(ML['Card' if 'Mid' in n else q.name.split('.')[0]]);src[n].append((q.data,q.matrix_world.copy()));bpy.data.objects.remove(q)
for n,f in ALL.items():
    src[n]=[]
    for pn,m in f().items(): o=obj(m,pn,MT['_'.join(pn.split('_')[:2])]);src[n].append((o.data,Matrix()));bpy.data.objects.remove(o)
def putm(n,x,y,rot,s=1,z=0,h=1):
    for d,m in src[n]: o=bpy.data.objects.new('i',d);bpy.context.scene.collection.objects.link(o);o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((S*s,S*s,S*s*h,1))@m
hill=lambda x,y: 7*math.sin(x/170+1)*math.sin(y/210)+.012*max(0,y-120)*1.0+2.2*math.sin(x/61)*math.cos(y/73)
path=lambda x,y: abs(x-10-16*math.sin(y/62))<5.0 and y<205
house_=(-58,265);barn_=(66,330)
def yard(x,y): return ((x+10)/98)**2+((y-292)/64)**2<1
r=np.random.default_rng(1);cam=np.array((2,-26,hill(2,-26)+14.5))
for bx in range(-22,22):
    for by in range(-1,34):
        x0,y0=bx*8*C,by*8*C;mx_,my=x0+4*C,y0+4*C;c=np.hypot(mx_,my+26)
        if abs(mx_)>(my+26)*.95+70: continue
        if c<175 or any(yard(x0+a*8*C,y0+b*8*C) for a in(0,1) for b in(0,1)):
            for i in range(8):
                for j in range(8):
                    x,y=x0+(i+.5)*C,y0+(j+.5)*C;d=math.hypot(x,y+26)
                    if yard(x,y) or (y<-14 and abs(x)<14): continue
                    if path(x,y): putm('Corn_Flat_V%d'%r.integers(1,3),x,y,r.normal(0,.2)-.2*math.cos(y/62),1,hill(x,y));continue
                    putm(('Corn_Near_V%d'%r.integers(1,4)) if d<70 else 'Corn_Mid_V%d'%r.integers(1,3),x,y,math.pi*r.integers(2),1,hill(x,y),.92+.1*math.sin(x/37)*math.cos(y/29)+r.normal(0,.03))
        else: putm('Corn_Far',mx_,my,math.pi/2*r.integers(4),1,hill(mx_,my)-.3)
putm('Farm_House',*house_,math.radians(14),1,hill(*house_));putm('Farm_Barn',*barn_,math.radians(-22),1,hill(*barn_));putm('Farm_WindPump',6,318,.5,1.1,hill(6,318));putm('Farm_Silo',112,352,0,1.1,hill(112,352));putm('Farm_Silo',138,362,.5,1,hill(138,362));putm('Farm_WindPump',-250,620,.2,1.1,hill(-250,620))
n=160;M=Mesh();g=plain('g',(.16,.11,.065))
xs=np.linspace(-1700,1700,n);ys=np.linspace(-120,2600,n);M.v=[np.array((x,y,hill(x,y)-.05)) for y in ys for x in xs];M.n=[np.array((0,0,1.))]*len(M.v);M.t=[(0,0)]*len(M.v);M.f=[(j*n+i,j*n+i+1,(j+1)*n+i+1) for j in range(n-1) for i in range(n-1)]+[(j*n+i,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)];obj(M,'g',g,1)
# sky: warm at the horizon, dull blue grey above, broad clouds
w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];tc=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sx.inputs[0]);cr=nt.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.0;e[0].color=(*HZ,1);e[1].position=.55;e[1].color=(.20,.25,.31,1);k=e.new(.16);k.color=(.62,.47,.34,1);nt.links.new(sx.outputs[2],cr.inputs[0])
mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,1.6,7);nt.links.new(tc.outputs['Generated'],mp.inputs[0]);no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.1;no.inputs['Detail'].default_value=9;nt.links.new(mp.outputs[0],no.inputs[0]);c2=nt.nodes.new('ShaderNodeValToRGB');c2.color_ramp.elements[0].position=.48;c2.color_ramp.elements[1].position=.72;nt.links.new(no.outputs[0],c2.inputs[0]);mi=nt.nodes.new('ShaderNodeMix');mi.data_type='RGBA';nt.links.new(c2.outputs[0],mi.inputs[0]);nt.links.new(cr.outputs[0],mi.inputs[6]);mi.inputs[7].default_value=(.93,.72,.50,1);nt.links.new(mi.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=1.0
sun(10,-118,6.5,(1,.66,.36),.01)
render('/tmp/hero.png',tuple(cam),(4,150,hill(4,150)+15),1440,720,None,27,False,56,.15)
