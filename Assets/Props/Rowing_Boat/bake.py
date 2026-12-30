# bakes the boat's picture: PBR colour, roughness, normal; weathering; ambient occlusion
import sys,bpy,numpy as np,os
from mathutils import Vector
P=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
N=512;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=64;S.render.bake.margin=10
imgs={k:bpy.data.images.new(k,N,N,float_buffer=True) for k in('col','rough','nor')}
for k in('rough','nor'): imgs[k].colorspace_settings.name='Non-Color'
imgs['col'].colorspace_settings.name='Non-Color'
m=bpy.data.materials.new('r');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();L=nt.links;n=lambda t,**k:(lambda x:([setattr(x,a,b) for a,b in k.items()],x)[1])(nt.nodes.new(t))
def val(s,i,v): s.inputs[i].default_value=v;return s
def mix(a,b,f,mode='MIX'):
    x=n('ShaderNodeMix',data_type='RGBA',blend_type=mode)
    for i,v in((0,f),(6,a),(7,b)):
        if hasattr(v,'is_output'): L.new(v,x.inputs[i])
        else: x.inputs[i].default_value=v if i==0 else (*v,1)
    return x.outputs[2]
def ramp(v,a,b): x=n('ShaderNodeMapRange');L.new(v,x.inputs[0]);x.inputs[1].default_value=a;x.inputs[2].default_value=b;return x.outputs[0]
def mul(a,b,op='MULTIPLY'):
    x=n('ShaderNodeMath',operation=op)
    for i,v in((0,a),(1,b)): L.new(v,x.inputs[i]) if hasattr(v,'is_output') else setattr(x.inputs[i],'default_value',v)
    return x.outputs[0]
tc=n('ShaderNodeTexCoord');geo=n('ShaderNodeNewGeometry');sep=n('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sep.inputs[0]);sn=n('ShaderNodeSeparateXYZ');L.new(geo.outputs['Normal'],sn.inputs[0])
def noise(sc,det=8,dist=0): x=n('ShaderNodeTexNoise');L.new(tc.outputs['Object'],x.inputs['Vector']);x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;x.inputs['Distortion'].default_value=dist;return x.outputs[0]
mp=n('ShaderNodeMapping');L.new(tc.outputs['Object'],mp.inputs[0]);mp.inputs['Scale'].default_value=(14,1.1,14)
gr=n('ShaderNodeTexNoise');L.new(mp.outputs[0],gr.inputs['Vector']);gr.inputs['Scale'].default_value=2.2;gr.inputs['Detail'].default_value=8;grain=gr.outputs[0]
ax=n('ShaderNodeMath',operation='ABSOLUTE');L.new(sep.outputs[0],ax.inputs[0]);around=mul(mul(ax.outputs[0],.9),sep.outputs[2],'ADD') # planks run along the boat
fr=mul(mul(around,7.5),1,'MODULO');seam=ramp(n2:=mul(fr,.5,'SUBTRACT'),.44,.5)
ao=n('ShaderNodeAmbientOcclusion',samples=32);ao.inputs['Distance'].default_value=.45;occ=ao.outputs['AO'];edge=ramp(geo.outputs['Pointiness'],.505,.58);hollow=ramp(geo.outputs['Pointiness'],.495,.43)
c=mix((.10,.050,.022),(.27,.155,.075),ramp(grain,.32,.68));c=mix(c,(.27,.24,.20),mul(ramp(noise(2.2),.45,.7),.6))                 # brown wood, greyed by sun and rain
c=mix(c,(.03,.016,.01),mul(seam,.8));c=mix(c,(.42,.33,.22),mul(edge,.55));c=mix(c,(.045,.035,.022),mul(hollow,.6))              # joints, rubbed rim, dirt
wob=mul(noise(5),.05);wet=ramp(mul(sep.outputs[2],wob,'SUBTRACT'),.17,.11);c=mix(c,(.035,.045,.022),mul(wet,.7));line=mul(ramp(mul(sep.outputs[2],wob,'SUBTRACT'),.15,.18),ramp(mul(sep.outputs[2],wob,'SUBTRACT'),.22,.19));c=mix(c,(.36,.35,.29),mul(line,.4)) # green wet bottom, dried line
c=mix(c,(0,0,0),mul(mul(1,occ,'SUBTRACT'),.75));gm=n('ShaderNodeGamma');L.new(c,gm.inputs[0]);gm.inputs[1].default_value=1/2.2
rg=mul(mul(.86,mul(wet,.35),'SUBTRACT'),mul(edge,.18),'SUBTRACT')
bp=n('ShaderNodeBump');bp.inputs['Distance'].default_value=.02;hh=mul(mul(grain,.35),mul(seam,.9),'SUBTRACT');L.new(hh,bp.inputs['Height']);bp.inputs['Strength'].default_value=.8
em=n('ShaderNodeEmission');bs=n('ShaderNodeBsdfPrincipled');L.new(bp.outputs[0],bs.inputs['Normal']);out=n('ShaderNodeOutputMaterial');ti=n('ShaderNodeTexImage');nt.nodes.active=ti
for v in(1,):
    with bpy.data.libraries.load(P+'Blender/Rowing_Boat.blend') as (a,b): b.objects=[o for o in a.objects if o=='Body' or o.startswith('Body')]
    o=[x for x in b.objects if x][0];S.collection.objects.link(o);o.data.materials.clear();o.data.materials.append(m);bpy.context.view_layer.objects.active=o;[x.select_set(x==o) for x in S.objects];[setattr(x,'hide_render',x!=o) for x in S.objects]
    for k,src in(('col',gm.outputs[0]),('rough',rg),('nor',None)):
        ti.image=imgs[k];nt.nodes.active=ti;ti.select=True;S.render.bake.use_clear=v==1
        if src is not None: L.new(src,em.inputs[0]);L.new(em.outputs[0],out.inputs[0]);bpy.ops.object.bake(type='EMIT')
        else: L.new(bs.outputs[0],out.inputs[0]);bpy.ops.object.bake(type='NORMAL')
import cv2
for k,f in(('col',''),('rough','_Rough'),('nor','_Normal')):
    a=np.zeros(N*N*4,np.float32);imgs[k].pixels.foreach_get(a);a=np.clip(a.reshape(N,N,4)[::-1,:,:3],0,1);a=(a*255+.5).astype(np.uint8);cv2.imwrite(P+'Textures/Rowing_Boat%s.png'%f,a[...,0] if k=='rough' else a[...,::-1])
