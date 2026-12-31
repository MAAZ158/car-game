# Forest_Far: the trees as they are drawn beyond about 240 studs. One picture with eight trees (rendered from the real models in even light) and per tree a star of three
# upright cards, 6 triangles, normals up and outwards so that it is lit like a crown. Run: python3 make.py
import bpy,os,math,numpy as np,cv2
from mathutils import Vector
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';O=P+'Forest_Far/Export/'
L=[('Cedar_Tree',1,0),('Cedar_Tree',2,0),('Mountain_Pine',1,0),('Mountain_Pine',2,0),('Zelkova_Tree',1,0),('Maple_Tree',1,0),('Cedar_Tree',1,1.3),('Mountain_Pine',1,1.4)]
N=['Cedar_V1','Cedar_V2','Pine_V1','Pine_V2','Zelkova_V1','Maple_V1'];CW,CH=256,512;AT=np.zeros((1024,1024,4),np.float32);size=[]
for k,(n,v,yaw) in enumerate(L):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;bpy.ops.import_scene.fbx(filepath=f'{P}{n}/Export/{n}_V{v}.fbx');b='Pine' if 'Pine' in n else n.split('_')[0];vs=[]
    for o in list(bpy.data.objects):
        if o.type!='MESH': continue
        q='Needles' if 'Needles' in o.name else 'Leaves' if 'Leaves' in o.name else 'Bark';m=bpy.data.materials.new(q);m.use_nodes=True;t=m.node_tree;x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(f'{P}{n}/Export/{b}_{q}.png' if os.path.exists(f'{P}{n}/Export/{b}_{q}.png') else f'{P}Pine_Tree/Export/{b}_{q}.png')
        s=t.nodes['Principled BSDF'];t.links.new(x.outputs[0],s.inputs['Base Color']);s.inputs['Roughness'].default_value=1;s.inputs['Specular IOR Level'].default_value=0
        if q!='Bark': t.links.new(x.outputs[1],s.inputs['Alpha'])
        o.data.materials.clear();o.data.materials.append(m);o.rotation_euler[2]+=0;W=o.matrix_world;vs+=[W@Vector(p.co) for p in list(o.data.vertices)[::3]]
    c,s_=math.cos(yaw),math.sin(yaw);A=np.array([[p.x*c+p.y*s_,p.z] for p in vs]);w=2*np.abs(A[:,0]).max()+.1;h=A[:,1].max()+.05;size.append((w,h))
    wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);wd.node_tree.nodes['Background'].inputs[1].default_value=1.25
    l=bpy.data.lights.new('s','SUN');l.energy=1.1;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.35,0,yaw);S.collection.objects.link(lo)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=max(w,h);co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;co.location=(math.sin(yaw)*40,-math.cos(yaw)*40,h/2);co.rotation_euler=(math.pi/2,0,yaw)
    S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True;S.cycles.transparent_max_bounces=40;S.render.film_transparent=True;S.view_settings.view_transform='Standard';px=1400;S.render.resolution_x=int(px*w/max(w,h));S.render.resolution_y=int(px*h/max(w,h));S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='/tmp/ff.png';bpy.ops.render.render(write_still=True)
    a=cv2.imread('/tmp/ff.png',-1).astype(np.float32)/255;al=a[...,3:];q=cv2.resize(np.dstack([a[...,:3]*al,al]),(CW-12,CH-12),interpolation=cv2.INTER_AREA);r,cc=k//4,k%4;AT[r*CH+6:r*CH+CH-6,cc*CW+6:cc*CW+CW-6]=q
al=AT[...,3:];col=np.where(al>.02,AT[...,:3]/np.maximum(al,.02),0);bl=cv2.GaussianBlur(AT[...,:3],(0,0),9)/np.maximum(cv2.GaussianBlur(AT[...,3],(0,0),9),1e-3)[...,None];col=np.where(al>.05,col,bl);a2=np.clip((al-.18)/.5,0,1)
cv2.imwrite(O+'Forest_Far.png',(np.dstack([col,a2]).clip(0,1)*255).astype(np.uint8));print('SIZE',[(round(a,2),round(b,2)) for a,b in size])
for k,n in enumerate(N):
    bpy.ops.wm.read_factory_settings(use_empty=True);w,h=size[k];v,f,uv,nr=[],[],[],[]
    for j in range(3):
        a=j*math.pi/3;d=Vector((math.cos(a),math.sin(a),0));cell=k
        if j==1 and k in(0,2): cell={0:6,2:7}[k]                                             # another side of the same tree
        r,cc=cell//4,cell%4;u0,u1=(cc*CW+6)/1024,(cc*CW+CW-6)/1024;t1,t0=1-(r*CH+6)/1024,1-(r*CH+CH-6)/1024
        if j==2: u0,u1=u1,u0
        i=len(v);v+=[-d*w/2,d*w/2,d*w/2+Vector((0,0,h)),-d*w/2+Vector((0,0,h))];f.append((i,i+1,i+2,i+3));uv+=[(u0,t0),(u1,t0),(u1,t1),(u0,t1)];nr+=[(-d*.55+Vector((0,0,.5))).normalized(),(d*.55+Vector((0,0,.5))).normalized(),(d*.3+Vector((0,0,1))).normalized(),(-d*.3+Vector((0,0,1))).normalized()]
    me=bpy.data.meshes.new('Card');me.from_pydata([tuple(p) for p in v],[],f);me.uv_layers.new(name='UVMap');[setattr(me.uv_layers[0].data[i],'uv',uv[me.loops[i].vertex_index]) for i in range(len(me.loops))];me.normals_split_custom_set_from_vertices([tuple(q) for q in nr]);me.materials.append(bpy.data.materials.new('Card'));o=bpy.data.objects.new('Card',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    o.modifiers.new('tri','TRIANGULATE');bpy.ops.export_scene.fbx(filepath=f'{O}Far_{n}.fbx',use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,use_mesh_modifiers=True,mesh_smooth_type='OFF',add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=False,use_tspace=True)
