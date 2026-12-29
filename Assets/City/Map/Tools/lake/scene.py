# The lake in Blender with the real models. python3 scene.py out.jpg camx,y,z tgtx,y,z lens [samples]   (studs, y up)
import sys,math,pickle,os,random
sys.path.insert(0,'/home/claude/kita');A_=sys.argv;out=os.path.abspath(A_[1]);cam=[float(v) for v in A_[2].split(',')];tgt=[float(v) for v in A_[3].split(',')];lens=float(A_[4]);SAMP=int(A_[5]) if len(A_)>5 else 48
import numpy as np,cv2
from kbase import gy as gy0,R,LineString,Point,unary_union,prep,D
import bpy;from mathutils import Vector,Matrix
from scipy.ndimage import gaussian_filter
F=pickle.load(open('lake.pkl','rb'));T=pickle.load(open('terrain.pkl','rb'));K=.28;WL=T['WL'];cx,cz=cam[0],cam[2]
def tin(A,x,z):
    u,v=(x-T['X0'])/4,(z-T['Z0'])/4;i,j=int(u),int(v)
    if not(0<=i<A.shape[1]-1 and 0<=j<A.shape[0]-1): return None
    a,b=u-i,v-j;return float((A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b)
def gy(x,z): q=tin(T['H'],x,z);return float(gy0(max(-4749,min(4740,x)),max(-4749,min(4740,z)))) if q is None else q
P=lambda x,y,z:Vector(((x-cx)*K,-(z-cz)*K,y*K)) # studs -> metres, Blender axes
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
def mat(n,col=None,rough=.9,attr=False,alpha=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough
    if col: b.inputs['Base Color'].default_value=(*col,1)
    if attr: a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='c';m.node_tree.links.new(a.outputs[0],b.inputs['Base Color'])
    return m
def obj(n,v,f,m,col=None,smooth=True):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(m)
    if col is not None: a=me.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(n,me);C.objects.link(o);return o
rs=np.random.RandomState(2)
def bump(m,scale,dist,detail=6): # noise displacement in the shading: grain of ground, small waves
    nt=m.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;b=nt.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=dist;c=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(c.outputs['Object'],n.inputs['Vector']);nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
# ground
sh=np.zeros((1400,1500),np.float32)
for t in F['T']: cv2.circle(sh,(int((t[0]+4600)/2),int((t[1]+3300)/2)),max(1,int(15*t[3]/2)),1,-1)
sh=cv2.GaussianBlur(sh,(0,0),4);noise=gaussian_filter(rs.randn(1400,1500),6);noise/=noise.std();n2=gaussian_filter(rs.randn(1400,1500),2);n2/=n2.std()
PP=unary_union([p.buffer(4.2) for p in F['paths']]);PPp=prep(PP.buffer(3));gm=mat('ground',attr=True);bump(gm,7,.05)
def grid(x0,x1,z0,z1,st,hole=None):
    xs=np.arange(x0,x1+1,st);zs=np.arange(z0,z1+1,st);v=[];col=[]
    for z in zs:
        for x in xs:
            y=gy(x,z);g=(abs(gy(x+3,z)-gy(x-3,z))+abs(gy(x,z+3)-gy(x,z-3)))/6;a,b=int((z+3300)/2),int((x+4600)/2);inn=0<=a<1400 and 0<=b<1500;n=noise[a,b] if inn else 0;m=n2[a,b] if inn else 0;q=sh[a,b] if inn else 0
            c=np.array((.075,.125,.028))*(1+.16*n+.12*m);c=c*(1-.45*min(1,q))+np.array((.55,.38,.42))*max(0,min(.3,q*.36+m*.12-.1));k=min(1,max(0,(g-.62)*3));c=c*(1-k)+np.array((.17,.155,.13))*(1+.2*m)*k
            w=tin(T['s'],x,z)
            if w is not None and w<8 and y<WL+3.5: k=min(1,(8-w)/7)*(.8 if g<.8 else .4);c=c*(1-k)+np.array((.21,.175,.115))*(1+.1*m)*k
            if st<8 and PPp.contains(Point(x,z)): d=PP.distance(Point(x,z));k=max(0,1-d/3);c=c*(1-k)+np.array((.34,.27,.18))*(1+.06*m)*k
            v.append(P(x,y+ (rs.randn()*.12 if st<8 else 0)- (hole and hole[0]<x<hole[1] and hole[2]<z<hole[3] and 3 or 0),z));col.append(np.clip(c,0,1))
    nx=len(xs);f=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(len(zs)-1) for i in range(nx-1)];obj('ground',v,f,gm,np.array(col))
q=700;b=(max(-4600,cx-q),min(-1700,cx+q),max(-3200,cz-q),min(-700,cz+q));b=tuple(4*round(v/4) for v in b);grid(*b,4);grid(-4740,1000,-4740,900,32,(b[0]+40,b[1]-40,b[2]+40,b[3]-40))
# water
wm=mat('water',(.012,.045,.05),.04);bump(wm,1.1,.012,3);wb=wm.node_tree.nodes['Principled BSDF'];wb.inputs['IOR'].default_value=1.33;wb.inputs['Alpha'].default_value=.86
xs=np.arange(-3560,-1820,40);zs=np.arange(-2960,-1600,40);v=[P(x,WL,z) for z in zs for x in xs];nx=len(xs)
f=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(len(zs)-1) for i in range(nx-1)];obj('water',v,f,wm)
wm2=mat('brook',(.03,.07,.07),.06);bump(wm2,3,.02)
for Pp,w,o in T['brooks']:
    L=LineString(Pp);n=max(2,int(L.length/5));v=[];hh=None
    for k in range(n+1):
        q_=L.interpolate(k/n,normalized=True);r_=L.interpolate(min(1,k/n+.02),normalized=True);s_=L.interpolate(max(0,k/n-.02),normalized=True);d=np.array([r_.x-s_.x,r_.y-s_.y]);d/=np.hypot(*d)+1e-9;h=max(gy(q_.x,q_.y)+1.1,WL);hh=h if hh is None else max(hh,h)
        for sg in(-1,1): v.append(P(q_.x-d[1]*sg*(w/2+.8),hh,q_.y+d[0]*sg*(w/2+.8)))
    obj('brook',v,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(n)],wm2)
# roads: ribbons, stone edge, posts, chains, petals
rm=mat('road',(.50,.36,.23),.9);bump(rm,30,.004);om=mat('dark',(.05,.05,.055));em=mat('edge',(.36,.35,.33));bm=mat('post',(.012,.012,.014),.35);cm_=mat('chain',(.09,.09,.1),.4);pm=mat('petal',(.86,.62,.70))
ST=unary_union([l.buffer(w/2,cap_style=2) for l,w,i,m in F['rd'] if i in F['STREET'] or i=='lake_loop_br1'])
hts={r['id']:r for r in R};pet=[]
def ribbon(l,h,a,b,dy,m,st=8):
    n=max(2,int(l.length/st));v=[]
    for k in range(n+1):
        q_=l.interpolate(k/n,normalized=True);r_=l.interpolate(min(1,k/n+.5/n),normalized=True);s_=l.interpolate(max(0,k/n-.5/n),normalized=True);d=np.array([r_.x-s_.x,r_.y-s_.y]);d/=np.hypot(*d)
        for e in(a,b): v.append(P(q_.x-d[1]*e,h(k/n)+dy,q_.y+d[0]*e))
    return v,[(2*k,2*k+1,2*k+3,2*k+2) if a<b else (2*k,2*k+2,2*k+3,2*k+1) for k in range(n)]
posts=[];chain=[]
for l,w,i,m in F['rd']:
    if m=='tunnel': continue
    pts=np.array(hts[i]['points'],float);cum=np.r_[0,np.cumsum(np.hypot(np.diff(pts[:,0]),np.diff(pts[:,2])))];h=lambda t,c=cum,y=pts[:,1]:float(np.interp(t*c[-1],c,y))
    if l.distance(Point(cx,cz))>1500: continue
    s_=i in F['STREET'] or i=='lake_loop_br1';obj('road',*ribbon(l,h,-w/2,w/2,.35+(0 if s_ else -.05),rm if s_ else om),rm if s_ else om)
    if not s_: continue
    for sg in(-1,1):
        last=None;run=[]
        for t in np.arange(2,l.length,11.5):
            q_=l.interpolate(t);r_=l.interpolate(min(l.length,t+2));z_=l.interpolate(t-2);d=np.array([r_.x-z_.x,r_.y-z_.y]);d/=np.hypot(*d);x,z=q_.x-d[1]*sg*(w/2+1),q_.y+d[0]*sg*(w/2+1);y=h(t/l.length)+.35;car=F['CAR']
            if ST.buffer(-1.5).contains(Point(x,z)) or (abs(x-car[0])<car[2]/2+5 and abs(z-car[1])<50) or math.hypot(x-cx,z-cz)>650: last=None;continue
            posts.append((x,y,z));e=P(x,y+3,z)
            if last: chain.append((last,e));L_=(P(x,y,z),lp,d);dx=np.array([-d[1],d[0]]);v=[P(x+dx[0]*k,y+u,z+dx[1]*k) for k,u in((-1.5,-.3),(-1.5,.14),(1.5,.14),(1.5,-.3))]+[P(lx+dx[0]*k,ly+u,lz+dx[1]*k) for k,u in((-1.5,-.3),(-1.5,.14),(1.5,.14),(1.5,-.3))];obj('edge',v,[(0,1,5,4),(1,2,6,5),(2,3,7,6)],em,smooth=False)
            last=e;lp=P(x,y,z);lx,ly,lz=x,y,z
            if math.hypot(x-cx,z-cz)<420:
                for _ in range(26): u=abs(rs.randn())*7+1.6;a=rs.uniform(-6,6);pet.append((x+d[1]*sg*u+d[0]*a,y+.04,z-d[0]*sg*u+d[1]*a))
for t in F['T']:
    d=math.hypot(t[0]-cx,t[1]-cz)
    if d<300 and t[2] not in(4,5):
        for _ in range(int(70*t[3])): a=rs.uniform(0,6.28);r_=18*t[3]*rs.uniform(0,1)**.6;x,z=t[0]+r_*math.cos(a),t[1]+r_*math.sin(a);w_=tin(T['s'],x,z);pet.append((x,(gy(x,z)+.15) if w_ is None or w_>0 else WL+.05,z))
v=[];f=[]
for x,y,z in pet:
    if ST.contains(Point(x,z)) and False: continue
    p=P(x,y,z);a=rs.uniform(0,6.28);r_=rs.uniform(.035,.06);k=len(v);v+=[p+Vector((r_*math.cos(a+u)*(1 if u%3.14<1 else .6),r_*math.sin(a+u)*(1 if u%3.14<1 else .6),.012*rs.rand())) for u in(0,1.57,3.14,4.71)];f.append((k,k+1,k+2,k+3))
if v: obj('petals',v,f,pm,smooth=False)
cy=bpy.data.meshes.new('p');import bmesh;q_=bmesh.new();bmesh.ops.create_cone(q_,cap_ends=True,segments=10,radius1=.12,radius2=.12,depth=1);bmesh.ops.translate(q_,vec=(0,0,.5),verts=q_.verts);bmesh.ops.create_uvsphere(q_,u_segments=10,v_segments=6,radius=.165,matrix=Matrix.Translation((0,0,1.06)));q_.to_mesh(cy);cy.materials.append(bm)
for x,y,z in posts: o=bpy.data.objects.new('post',cy);o.location=P(x,y,z);C.objects.link(o)
cu=bpy.data.curves.new('ch','CURVE');cu.dimensions='3D';cu.bevel_depth=.028;cu.materials.append(cm_)
for a,b_ in chain:
    sp=cu.splines.new('POLY');sp.points.add(6)
    for k in range(7): p=a.lerp(b_,k/6);sp.points[k].co=(p.x,p.y,p.z-.27*(1-(k/3-1)**2),1)
C.objects.link(bpy.data.objects.new('chains',cu))
# models
PR='/home/claude/propswt/Assets/Props/';lib={}
def take(key,file,scale=1):
    if file.endswith('.blend'):
        with bpy.data.libraries.load(file) as (a,b_): b_.objects=list(a.objects)
        os_=[o for o in b_.objects if o and o.type=='MESH']
    else:
        n=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=file);os_=[o for o in bpy.data.objects if o not in n and o.type=='MESH'];bpy.context.view_layer.update()
        for o in os_: o.data.transform(o.matrix_world);
        for o in list(bpy.data.objects):
            if o not in n: C.objects.unlink(o) if o.name in C.objects else None
    for o in os_:
        for m in o.data.materials:
            if m: m.use_backface_culling=False
    lib[key]=[o.data for o in os_]
def tinted(key,new,col,img=None): # own copy with another tint of the blossoms
    r_=[]
    for me in lib[key]:
        m=me.materials[0]
        if m and ('lossom' in me.name or 'blossom' in m.name.lower() or 'eaves' in me.name):
            me=me.copy();m=m.copy();me.materials[0]=m;nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');im=next((l.from_node for l in nt.links if l.to_socket==b.inputs['Base Color']),None)
            if im and im.type=='TEX_IMAGE' and img: im.image=bpy.data.images.load(img,check_existing=True)
            if im: x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*col,1);nt.links.new(im.outputs[0],x.inputs[6]);nt.links.new(x.outputs[2],b.inputs['Base Color']);nt.links.new(x.outputs[2],b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value=.24;b.inputs['Subsurface Weight'].default_value=0
        r_.append(me)
    lib[new]=r_
B=PR+'Sakura_Fractal/Blender/Sakura_Fractal_V%d%s.blend'
for v_ in(1,2,3):
    take('F%d'%v_,B%(v_,''));take('F%dL'%v_,B%(v_,'_LOD'));take('B%d'%v_,PR+'Sakura_Tree_B/Export/Sakura_Tree_B_V%d.fbx'%v_);take('B%dL'%v_,PR+'Sakura_Tree_B/Export/Sakura_Tree_B_V%d_LOD.fbx'%v_)
take('cedar',PR+'Cedar_Tree/Export/Cedar_Tree_V2_LOD.fbx');take('zel',PR+'Zelkova_Tree/Export/Zelkova_Tree_V1_LOD.fbx')
IM=PR+'Sakura_Tree_B/Export/Sakura_B_Leaves_%s.png';TN={1:((.96,.90,.91),'Pale'),2:((.98,.88,.91),'Soft'),3:((.98,.78,.84),'Soft')}
for k in list(lib):
    if k[0] in 'FB':
        for n,(c,i_) in TN.items(): tinted(k,k+'t%d'%n,c,IM%i_)
def put(key,x,y,z,yaw=0,sc=1,lean=0,ld=0,wide=1):
    M=Matrix.Translation(P(x,y,z))@Matrix.Rotation(lean,4,Vector((math.sin(ld),math.cos(ld),0)))@Matrix.Rotation(yaw,4,'Z')@Matrix.Diagonal((sc*wide,sc*wide,sc,1))
    for me in lib[key]: o=bpy.data.objects.new(key,me);o.matrix_world=M;C.objects.link(o)
f_=Vector((tgt[0]-cam[0],tgt[2]-cam[2])).normalized();n_=0
for t,tn in zip(F['T'],F['tint']):
    x,z,sp,s,yaw,le,ld,kd=t;d=math.hypot(x-cx,z-cz);fw=(x-cx)*f_.x+(z-cz)*f_.y
    if fw<-90 or d>2100: continue
    y=gy(x,z)-.5*s-2*math.sin(math.radians(le))*s;near=d<330
    if sp==4: put('cedar',x,y,z,math.radians(yaw),s)
    elif sp==5: put('zel',x,y,z,math.radians(yaw),s,wide=1.15)
    else:
        key={1:'B1',2:'B2',3:'B3',6:'F1',7:'F2',8:'F3'}[sp]+('' if near or sp==8 else 'L')+'t%d'%tn;put(key,x,y,z,math.radians(yaw if sp!=7 else -math.degrees(ld)),s,math.radians(le) if sp!=7 else 0,ld,1.28 if sp<4 else 1.08 if sp==6 else 1)
    n_+=1
for v_ in(1,2,3): take('rock%d'%v_,PR+'Shore_Rocks/Blender/Shore_Rocks_V%d.blend'%v_)
for v_ in(1,2): take('reed%d'%v_,PR+'Shore_Reeds/Blender/Shore_Reeds_V%d.blend'%v_)
take('lily1',PR+'Water_Lilies/Blender/Water_Lilies.blend')
for kd,v_,x,z,s in F['SH']:
    y={'rock':min(gy(x,z),WL+2)-.9*s,'reed':max(gy(x,z)-.2,WL-2.6),'lily':WL+.06}[kd];put('%s%d'%(kd,v_),x,y,z,rs.uniform(0,6.28),s)
E=PR+'%s/Export/%s.fbx'
for k,n in(('tea','Kita_TeaHouse'),('bridge','Kita_RedBridge'),('lamp','Kita_LanternPost'),('bench','Street_Bench_Wood'),('pagoda','Kiri_Pagoda'),('c1','Cart_Sweets'),('c2','Cart_Oden'),('c3','Cart_Sushi')):
    p_=E%(n,n)
    if os.path.exists(p_): take(k,p_)
    else: print('no',p_)
put('tea',-2866,WL+3.6,-2046,math.radians(172));b0,b1=F['bridge'];put('bridge',-2858,WL+1,(b0+b1)/2);put('pagoda',F['PG'][0],gy(*F['PG']),F['PG'][1])
for n,(x,z) in enumerate(F['stalls']): put('c%d'%(n%3+1),x,gy(x,z),z,math.pi)
for p in F['paths']:
    for n,t in enumerate(np.arange(14,p.length-4,62)):
        q_=p.interpolate(t);r_=p.interpolate(t+2);d=np.array([r_.x-q_.x,r_.y-q_.y]);d/=np.hypot(*d);x,z=q_.x-d[1]*7,q_.y+d[0]*7;put('lamp',x,gy(x,z),z,math.atan2(d[0],d[1]))
        if n%3==1: x,z=q_.x-d[1]*8+d[0]*9,q_.y+d[0]*8+d[1]*9;put('bench',x,gy(x,z),z,-math.atan2(d[1],d[0])+math.pi)
MC=[mat('m%d'%k,c) for k,c in enumerate(((.05,.13,.38),(.5,.05,.05),(.6,.4,.08)))]
def bx(x,y,z,sx,sy,sz,yaw,m): c_,s_=math.cos(yaw),math.sin(yaw);v=[P(x+a*sx*c_-b_*sz*s_,y+u*sy,z+a*sx*s_+b_*sz*c_) for u in(0,1) for a,b_ in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))];return obj('box',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m,smooth=False)
for n,(x,z,a) in enumerate(F['mats']): bx(x,gy(x,z)+.15,z,9,.18,7,math.radians(a),MC[n%3])
wd=mat('wood',(.16,.085,.04));wd2=mat('wood2',(.30,.2,.11));red=mat('red',(.5,.035,.02),.5)
for i in range(5):
    x0,z0=-2700+i*14,-1936+i
    v=[];nn=9
    for k in range(nn): t=k/(nn-1)*2-1;w_=2.3*(1-abs(t)**2.6)+.12;h_=1.9+.9*t*t;v+=[P(x0-w_,WL+h_,z0+t*8),P(x0-w_*.7,WL-.4,z0+t*7),P(x0+w_*.7,WL-.4,z0+t*7),P(x0+w_,WL+h_,z0+t*8)]
    fc=[(4*k+j,4*k+j+1,4*k+j+5,4*k+j+4) for k in range(nn-1) for j in range(3)];o=obj('boat',v,fc,wd);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.05
    bx(x0,WL+1.2,z0,3.9,.25,1.2,0,wd2);bx(x0,WL+1.2,z0+4,3,.25,1.1,0,wd2)
bx(-2668,WL+1.8,-1921,86,.6,6,0,wd2)
for i in range(6):
    x,z=-2322+i*4,-2694+i*16;y=gy(x,z)
    for s_ in(-5,5): bx(x+s_,y-1,z,1.2,13.5,1.2,.24,red)
    bx(x,y+12.5,z,15.5,1.2,1.7,.24,red);bx(x,y+9.6,z,11.5,.9,.9,.24,red)
# light, sky, camera
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];gr=nt.nodes.new('ShaderNodeValToRGB');tc=nt.nodes.new('ShaderNodeTexCoord');sx_=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sx_.inputs[0]);nt.links.new(sx_.outputs[2],gr.inputs[0]);nt.links.new(gr.outputs[0],bg.inputs[0])
e=gr.color_ramp.elements;e[0].color=(.72,.82,.93,1);e[0].position=0;e[1].color=(.10,.27,.62,1);e[1].position=.75;m_=e.new(.18);m_.color=(.36,.58,.88,1);bg.inputs[1].default_value=1.7
l=bpy.data.lights.new('s','SUN');l.energy=4.6;l.angle=.02;l.color=(1,.94,.84);o=bpy.data.objects.new('s',l);sd=Vector((.5,.62,-.72)).normalized();o.rotation_euler=sd.to_track_quat('-Z','Y').to_euler();C.objects.link(o)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;co.location=P(*cam);co.rotation_euler=(P(*tgt)-P(*cam)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=5000;c.clip_start=.05
S.render.engine='CYCLES';cy_=S.cycles;cy_.samples=SAMP;cy_.use_adaptive_sampling=True;cy_.adaptive_threshold=.04;cy_.use_denoising=True;cy_.max_bounces=5;cy_.diffuse_bounces=3;cy_.glossy_bounces=2;cy_.transparent_max_bounces=20
S.view_layers[0].use_pass_mist=True;w.mist_settings.start=130;w.mist_settings.depth=1100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.12
S.render.resolution_x,S.render.resolution_y=1600,900;S.render.resolution_percentage=int(os.environ.get('PCT','100'));S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92;S.render.filepath=out;print('trees',n_,'objects',len(C.objects),flush=True);bpy.ops.render.render(write_still=True)
