# Corn for the farmland. Everything is made here: pictures (leaf atlas, stalk cards, a row, the field from above) and models in studs, exported in metres.
# Near: 8 stalks with real leaves on a cell of 5.4 x 5.4; Mid: the same as crossed cards; Far: a block of 43.2 with rows of cards and a canopy; Flat: 8 stalks on the ground.
import bpy,numpy as np,math,os,sys
from mathutils import Vector
from PIL import Image,ImageFilter
OUT='/home/claude/farm/corn/';os.makedirs(OUT,exist_ok=True);C=5.4;rng=np.random.default_rng(8)
def save(n,a): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(OUT+n)
def nz(h,w,sy,sx,seed):
    from scipy.ndimage import gaussian_filter
    n=gaussian_filter(np.random.default_rng(seed).normal(size=(h,w)),(sy,sx),mode='wrap');return n/n.std()
# ---- leaf atlas 1024: u 0-.25 green leaf, .25-.5 half dry leaf, .5-.62 stem, .62-.8 ear in its husk, .8-1 tassel. v 0 = base, 1 = tip
N=1024;v,u=np.mgrid[0:N,0:N]/N;v=1-v;rgb=np.zeros((N,N,3));al=np.zeros((N,N));hgt=np.full((N,N),.5);rough=np.full((N,N),.72)
def blade(u0,u1,c0,c1,tip,seed,dry):
    m=(u>=u0)&(u<u1);x=(u-u0)/(u1-u0)*2-1;wd=.9*np.clip(.5+v*1.5,0,1)**.8*np.clip(1-v,0,1)**.55*1.12;wd=np.minimum(wd,.93);wav=.035*nz(N,N,26,400,seed)[:, :1]
    e=abs(x)/np.maximum(wd*(1+wav),1e-3);a=(e<1)&m;k=np.clip(e,0,1)
    st=nz(N,N,120,1.3,seed+1)*.055+nz(N,N,60,5,seed+2)*.06;rib=np.exp(-(x/.07)**2)
    c=np.array(c0)*(1-v[...,None])+np.array(c1)*v[...,None];c=c*(1+st[...,None]);c=c*(1-.22*k[...,None]**3)+rib[...,None]*np.array((.17,.16,.07))
    br=np.clip((nz(N,N,38,16,seed+3)-(.95 if dry else 1.9)+1.5*np.clip(v-.62,0,1)*(2.2 if dry else 1)+1.1*(k>.9)),0,1)*.85
    c=c*(1-br[...,None])+np.array(tip)*(1+2*st[...,None])*br[...,None]
    rgb[a]=c[a];al[a]=1;hgt[a]=(.5+.35*rib+1.3*st-.15*k)[a];rough[a]=(.55+.25*br)[a]
    b=m&~a;rgb[b]=(np.array(c0)*.9+np.array(c1)*.1)
blade(0,.25,(.245,.275,.115),(.405,.415,.185),(.64,.53,.29),21,False);blade(.25,.5,(.355,.335,.155),(.585,.50,.27),(.70,.585,.345),31,True)
m=(u>=.5)&(u<.62);st=nz(N,N,90,1.2,41)*.06;nd=np.exp(-(((v*7)%1)/.05)**2)+np.exp(-((1-(v*7)%1)/.05)**2);c=(np.array((.36,.375,.15))*(1-v[...,None])+np.array((.50,.47,.215))*v[...,None])*(1+st[...,None])*(1-.16*nd[...,None]);rgb[m]=c[m];al[m]=1
m=(u>=.62)&(u<.8);x=(u-.62)/.18*2-1;e=abs(x)/np.clip(np.sin(np.clip(v*1.12+.07,0,1)*math.pi)**.6*.9,1e-3,1);a=m&(e<1)&(v<.93);c=(np.array((.45,.465,.19))*(1-v[...,None])+np.array((.68,.60,.34))*v[...,None])*(1+1.5*(nz(N,N,150,2.2,43)*.06)[...,None])*(1-.3*np.clip(e,0,1)[...,None]**2);rgb[m]=(.5,.48,.23);rgb[a]=c[a];al[a]=1
silk=a&(v>.80);rgb[silk]=rgb[silk]*.35+np.array((.42,.24,.12))*.65
im=Image.new('L',(205*4,N*4),0);from PIL import ImageDraw;dr=ImageDraw.Draw(im);r=np.random.default_rng(5)
def sp(x,y,a_,l,w):
    pts=[(x,y)]
    for i in range(14): a_+=(-1 if a_<math.pi/2 else 1)*.045*r.uniform(.2,1);x+=math.cos(a_)*l/14;y-=math.sin(a_)*l/14;pts.append((x,y))
    dr.line(pts,fill=255,width=w)
    for (x1,y1) in pts[2:]:
        for s in(-1,1): dr.ellipse([x1+s*7-8,y1-12,x1+s*7+8,y1+14],fill=255)
sp(410,N*4,math.pi/2,N*3.7,20)
for i in range(11): sp(410,N*4*(.90-.032*i),math.pi/2+(1 if i%2 else -1)*r.uniform(.10,.34),N*r.uniform(1.7,2.5),22)
t=np.array(im.resize((205,N),Image.LANCZOS))/255;s=slice(819,1024);rgb[:,s]=np.array((.66,.545,.30))*(1+.14*nz(N,N,6,3,44)[:,s,None]);al[:,s]=t
A=np.dstack([np.clip(rgb,0,1),al]);save('Corn_Leaf.png',A)
gy_,gx_=np.gradient(hgt*5);n=np.dstack([-gx_,gy_,np.ones_like(hgt)]);n/=np.linalg.norm(n,axis=2,keepdims=True);save('Corn_Leaf_Normal.png',n*.5+.5);save('Corn_Leaf_Rough.png',rough)
# ---- one stalk: vertices, normals, uv, triangles
class Mesh:
    def __init__(s): s.v,s.n,s.t,s.f=[],[],[],[]
    def strip(s,L,R,nl,uv0,uv1,vs):
        b=len(s.v)
        for a,c,n,q in zip(L,R,nl,vs): s.v+=[a,c];s.n+=[n,n];s.t+=[(uv0,q),(uv1,q)]
        for i in range(len(L)-1): k=b+2*i;s.f+=[(k,k+1,k+3),(k,k+3,k+2)]
def stalk(M,x,y,r,h,lay=None,leaves=9,seg=4,az0=0.):
    up=np.array((0,0,1.));lean=np.array((r.normal(0,.035),r.normal(0,.035),0));az=az0+r.normal(0,.5);F=Mesh()
    P=lambda q:np.array((0,0,0))+(up+lean*q)*h*.87*q
    for k in range(3):
        a=k*2.094+az;b=a+2.094;w=.13
        o=lambda a,q:P(q)+np.array((math.cos(a),math.sin(a),0))*w*(1-.55*q);n=np.array((math.cos(a+1.05),math.sin(a+1.05),.25))
        F.strip([o(a,0),o(a,1)],[o(b,0),o(b,1)],[n,n],.505+.035*k,.54+.035*k,[0,1])
    for i in range(leaves):
        q=.09+.83*(i+r.uniform(.1,.7))/leaves;a=az+(math.pi if i%2 else 0)+r.normal(0,.42);d=np.array((math.cos(a),math.sin(a),0));sd=np.array((-d[1],d[0],0));mid=math.sin(math.pi*min(1,.18+q*.85))
        L=h*(.20+.27*mid)*r.uniform(.85,1.15);W=.66*(.6+.5*mid);el=r.uniform(.85,1.15)*(.75+.45*q);p=P(q);dry=q<.33 or r.random()<.16;tw=r.normal(0,.25);l,rr,nn,vv=[],[],[],[]
        for j in range(seg+1):
            t=j/seg;e=el-(el+.95*r.uniform(.7,1.2))*t**1.25
            if j: p=p+(d*math.cos(e0)+up*math.sin(e0))*L/seg
            e0=e;ww=W*(1 if j<seg else .25)/2;s2=sd*math.cos(tw*t)+up*math.sin(tw*t);l.append(p-s2*ww);rr.append(p+s2*ww)
            m=-d*math.sin(e)+up*math.cos(e);m=m*np.sign(m[2] or 1)*.55+up*.6+d*.25;nn.append(m/np.linalg.norm(m));vv.append(.02+.96*t)
        F.strip(l,rr,nn,(.25 if dry else 0)+.005,(.5 if dry else .25)-.005,vv)
    top=P(1)
    for k in range(2):
        a=az+k*1.57+.4;d=np.array((math.cos(a),math.sin(a),0))*.40;F.strip([top-d-up*.15,top-d+up*h*.145],[top+d-up*.15,top+d+up*h*.145],[up*.7+d*.5]*2,.805,.995,[.01,.99])
    for k in range(1 if r.random()<.75 else 2):
        q=.43+.1*k;a=az+k*math.pi+.9;d=np.array((math.cos(a),math.sin(a),0));sd=np.array((-d[1],d[0],0));ax=(d*.42+up*.9);p=P(q)+d*.1
        for s_ in(sd,np.cross(ax,sd)): F.strip([p-s_*.24,p-s_*.24+ax*1.35],[p+s_*.24,p+s_*.24+ax*1.35],[d*.8+up*.4]*2,.625,.795,[.02,.95])
    V=np.array(F.v);NN=np.array(F.n)
    if lay is not None:                                                # pressed flat: fallen over towards +Y, leaves squashed
        ang=math.radians(r.uniform(80,86));ca,sa=math.cos(ang),math.sin(ang);z=V[:,2].copy();V=np.c_[V[:,0]*1.15,V[:,1]*.35+z*sa*.72,np.clip(z*ca*.35+abs(V[:,1])*.10+.06+r.uniform(0,.22),.05,1)];NN=np.tile(up,(len(V),1));g=r.normal(0,.28);V=np.c_[V[:,0]*math.cos(g)-V[:,1]*math.sin(g),V[:,0]*math.sin(g)+V[:,1]*math.cos(g),V[:,2]]
    b=len(M.v);M.v+=list(V+np.array((x,y,0)));M.n+=list(NN);M.t+=F.t;M.f+=[tuple(i+b for i in f) for f in F.f]
def obj(M,name,mat,scale=.28):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p*scale) for p in M.v],[],M.f);ul=me.uv_layers.new(name='UVMap')
    for l in me.loops: ul.data[l.index].uv=M.t[l.vertex_index]
    for p in me.polygons: p.use_smooth=True
    me.normals_split_custom_set_from_vertices([tuple(Vector(n).normalized()) for n in M.n]);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(mat);return o
def mat(name,pic,alpha=True):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(OUT+pic);nt.links.new(i.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7
    if alpha: nt.links.new(i.outputs[1],b.inputs['Alpha'])
    b.inputs['Specular IOR Level'].default_value=.25
    if 'Transmission Weight' in b.inputs and alpha:                    # light shines through the leaves
        t=nt.nodes.new('ShaderNodeBsdfTranslucent');nt.links.new(i.outputs[0],t.inputs[0]);mx=nt.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.38;tr=nt.nodes.new('ShaderNodeBsdfTransparent');m2=nt.nodes.new('ShaderNodeMixShader');nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(t.outputs[0],mx.inputs[2]);nt.links.new(i.outputs[1],m2.inputs[0]);nt.links.new(tr.outputs[0],m2.inputs[1]);nt.links.new(mx.outputs[0],m2.inputs[2]);nt.links.new(m2.outputs[0],nt.nodes['Material Output'].inputs[0]);b.inputs['Alpha'].default_value=1;[nt.links.remove(l) for l in list(b.inputs['Alpha'].links)]
    return m
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
H0=8.3
def spots(seed,jit=.22): # 2 rows, 4 stalks each, in a cell around 0
    r=np.random.default_rng(seed);return [((a-.5)*C/2+r.normal(0,jit*.6),(b-1.5)*C/4+r.normal(0,jit),H0*r.uniform(.86,1.1)) for a in range(2) for b in range(4)],r
def tile(seed,lay=None,**k):
    M=Mesh();S,r=spots(seed)
    for x,y,h in S: stalk(M,x,y,r,h,lay,**k)
    return M
def sun(e,az,s,c=(1,.9,.75),ang=.02):
    l=bpy.data.lights.new('s','SUN');l.energy=s;l.color=c;l.angle=ang;o=bpy.data.objects.new('s',l);bpy.context.scene.collection.objects.link(o);o.rotation_euler=(math.pi/2-math.radians(e),0,math.radians(az))
def world(c,s):
    w=bpy.context.scene.world or bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*c,1);w.node_tree.nodes['Background'].inputs[1].default_value=s
def render(path,loc,look,w,h,ortho=None,lens=35,film=True,samples=48,exposure=0):
    sc=bpy.context.scene;cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);co.location=loc;co.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cd.clip_end=5000
    if ortho: cd.type='ORTHO';cd.ortho_scale=ortho
    else: cd.lens=lens
    sc.camera=co;sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=600;sc.render.resolution_x,sc.render.resolution_y=w,h;sc.render.film_transparent=film;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=exposure;sc.render.filepath=path;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);L=mat('Corn_Leaf','Corn_Leaf.png')
    near=[tile(s) for s in(101,102,103)];flat=[tile(s,1) for s in(201,202)]
    print('near',[len(m.f) for m in near],'flat',[len(m.f) for m in flat])
    # pictures for the cards: evenly lit, as Roblox lights them again
    def even(): world((1,1,1),1.)
    nt=L.node_tree;im=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0];em=nt.nodes.new('ShaderNodeEmission');gm=nt.nodes.new('ShaderNodeNewGeometry');sx=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(gm.outputs['Position'],sx.inputs[0]);mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=8.5;mr.inputs[3].default_value=.62;mr.inputs[4].default_value=1.08;nt.links.new(sx.outputs[2],mr.inputs[0]);ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs[1].default_value=1.6;mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';ap=nt.nodes.new('ShaderNodeMapRange');ap.inputs[3].default_value=.5;ap.inputs[4].default_value=1.15;nt.links.new(ao.outputs[1],ap.inputs[0]);nt.links.new(ap.outputs[0],mu.inputs[0]);nt.links.new(mr.outputs[0],mu.inputs[1]);nt.links.new(im.outputs[0],em.inputs[0]);nt.links.new(mu.outputs[0],em.inputs[1]);ms=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');nt.links.new(im.outputs[1],ms.inputs[0]);nt.links.new(tr.outputs[0],ms.inputs[1]);nt.links.new(em.outputs[0],ms.inputs[2]);nt.links.new(ms.outputs[0],nt.nodes['Material Output'].inputs[0])
    def strong(a): # fill the colour outwards under the clear parts, harder edge
        from scipy.ndimage import distance_transform_edt
        al=a[...,3]/255.;i=distance_transform_edt(al<.6,return_distances=False,return_indices=True);o=a.copy();o[...,:3]=a[...,:3][i[0],i[1]];o[...,3]=np.clip((al-.25)*2.2,0,1)*255;return o
    even();r=np.random.default_rng(77);M=Mesh()
    for i in range(4): stalk(M,i*4.6,0,r,H0*.97,seg=5,leaves=11,az0=0)
    obj(M,'cards',L,1);render(OUT+'_c.png',(6.9,-60,4.6),(6.9,0,4.6),1024,512,18.4);a=np.array(Image.open(OUT+'_c.png').convert('RGBA'));save('Corn_Card.png',strong(a)/255.)
    clear();even();M=Mesh();P=21.6;r=np.random.default_rng(78)
    for row in range(3):
        for i in range(16):
            x,h=(i+.5)*P/16+r.normal(0,.15),H0*r.uniform(.86,1.1);s=int(r.integers(1e9))
            for q in(-P,0,P): stalk(M,x+q,row*2.7,np.random.default_rng(s),h,seg=4)
    obj(M,'row',L,1);render(OUT+'_r.png',(P/2,-60,4.6),(P/2,2.7,4.6),1024,436,P);a=Image.open(OUT+'_r.png').convert('RGBA').resize((1024,512),Image.LANCZOS);a=strong(np.array(a))/255.;g=np.linspace(0,1,512)[:,None,None];a[...,:3]*=1-.45*np.clip((g-.35)/.65,0,1)**1.1;save('Corn_Row.png',a)
    clear();even();M=Mesh();P=10.8;r=np.random.default_rng(79)
    for a_ in range(4):
        for b in range(8):
            x,y,h=(a_+.5)*2.7+r.normal(0,.13),(b+.5)*1.35+r.normal(0,.2),H0*r.uniform(.86,1.1);s=int(r.integers(1e9))
            for p in(-P,0,P):
                for q in(-P,0,P): stalk(M,x+p,y+q,np.random.default_rng(s),h,seg=3)
    obj(M,'top',L,1);g=bpy.data.materials.new('g');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.05,.038,.022,1);bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(g)
    render(OUT+'_t.png',(P/2,P/2,60),(P/2,P/2+1e-4,0),512,512,P,film=False);a=np.array(Image.open(OUT+'_t.png').convert('RGB'))/255.;save('Corn_Top.png',a)
    clear()
    # models
    K=mat('Corn_Card','Corn_Card.png');RW=mat('Corn_Row','Corn_Row.png');TP=mat('Corn_Top','Corn_Top.png',False);mods={}
    for i,m in enumerate(near): mods['Corn_Near_V%d'%(i+1)]=[('Corn',m,L)]
    for i,m in enumerate(flat): mods['Corn_Flat_V%d'%(i+1)]=[('Corn',m,L)]
    for i,sd in enumerate((101,102)):
        M=Mesh();S,r=spots(sd)
        for k,(x,y,h) in enumerate(S):
            a=r.uniform(0,3.14);c=int(r.integers(4));s=h/(H0*.97)
            for q in(0,1.57):
                d=np.array((math.cos(a+q),math.sin(a+q),0))*2.3*s;o=np.array((x,y,0.));n=np.array((-d[1],d[0],0))/2.3*.45+np.array((0,0,.9));M.strip([o-d,o-d+np.array((0,0,9.2*s))],[o+d,o+d+np.array((0,0,9.2*s))],[n,n],(c+.01)/4,(c+.99)/4,[.002,.998])
        mods['Corn_Mid_V%d'%(i+1)]=[('Corn',M,K)]
    B=8*C;M=Mesh()
    for k in range(12):
        lg=k<8;o=(-B/2+C*(k+.5)) if lg else (-B/2+2*C*(k-8+.5));f=.37*k;h=1+.06*math.sin(k*2.3)
        for side in(0,1):
            a,b=(-B/2,0) if side==0 else (0,B/2);p=(lambda q,z:np.array((o,q,z))) if lg else (lambda q,z:np.array((q,o,z)));n=np.array((.3,0,.95)) if lg else np.array((0,.3,.95))
            M.strip([p(a,-1.5),p(a,9.2*h)],[p(b,-1.5),p(b,9.2*h)],[n,n],f+a/21.6,f+b/21.6,[.01,.995])
    T=Mesh();n=np.array((0,0,1.));T.strip([np.array((-B/2,-B/2,6.9)),np.array((-B/2,B/2,6.9))],[np.array((B/2,-B/2,6.9)),np.array((B/2,B/2,6.9))],[n,n],0,4,[0,4]);mods['Corn_Far']=[('Rows',M,RW),('Top',T,TP)]
    for name,ps in mods.items():
        clear();os_=[]
        for pn,m,mt in ps: os_.append(obj(m,pn,mt))
        for o in os_: o.select_set(True)
        v=np.array([p for _,m,_ in ps for p in m.v]);print(name,sum(len(m.f) for _,m,_ in ps),'tris',(v.max(0)-v.min(0)).round(2),'low',v[:,2].min().round(2),'centre',((v.max(0)+v.min(0))/2).round(2))
        bpy.ops.export_scene.fbx(filepath=OUT+name+'.fbx',use_selection=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF',path_mode='STRIP',add_leaf_bones=False,bake_anim=False)
