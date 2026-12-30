# Koerper (MakeHuman/MPFB, CC0) + Skelett + Comic-Renderer (mehrere Durchgaenge, in numpy zusammengesetzt)
import bpy,bmesh,json,gzip,math,random,os,sys
import numpy as np
from mathutils import Vector as V,Matrix as M,Euler
D=os.path.dirname(os.path.abspath(__file__))+'/dl/anny/anny/data/mpfb2/';TG=D+'targets/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
def lade():
    vs=[];fs=[];g=None;gv={}
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':vs.append([float(x) for x in p[1:4]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            f=[int(x.split('/')[0])-1 for x in p[1:]];fs.append((g,f));gv.setdefault(g,set()).update(f)
    return np.array(vs),fs,gv
VS,FS,GV=lade();CO=np.zeros_like(VS)
def morph(name,k):
    with gzip.open(TG+name+'.target.gz','rt') as h:
        for l in h:
            if l[0]=='#' or not l.strip():continue
            p=l.split();VS[int(p[0])]+=k*np.array([float(x) for x in p[1:4]])
def fertig():
    CO[:]=np.stack([VS[:,0],-VS[:,2],VS[:,1]],1)*.1
    CO[:,2]-=CO[sorted(GV['body']),2].min()
def rig():
    R=json.load(open(D+'rigs/standard/rig.game_engine.json'));R=R.get('bones',R)
    W=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
    a=bpy.data.armatures.new('rig');o=bpy.data.objects.new('rig',a);col.objects.link(o);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
    def pos(h):
        if h.get('strategy')=='CUBE':return V(CO[sorted(GV[h['cube_name']])].mean(0))
        if h.get('strategy')=='VERTEX':return V(CO[h['vertex_index']])
        if h.get('strategy')=='MEAN':return V(CO[h['vertex_indices']].mean(0))
        raise Exception(h)
    for n,b in R.items():
        e=a.edit_bones.new(n);e.head=pos(b['head']);e.tail=pos(b['tail']);e.roll=b['roll']
    for n,b in R.items():
        if b['parent']:a.edit_bones[n].parent=a.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT');return o,W
def netz(name,faces,m,W=None,rigo=None,co=None):
    """Teilnetz aus Flaechen (Originalindizes); Gewichte und Ruhelage bleiben erhalten"""
    co=CO if co is None else co
    ix=sorted({i for f in faces for i in f});r={i:k for k,i in enumerate(ix)}
    me=bpy.data.meshes.new(name);me.from_pydata([co[i] for i in ix],[],[[r[i] for i in f] for f in faces])
    at=me.attributes.new('rest','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',CO[ix].astype('f').ravel())
    o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if rigo:
        for b,l in W.items():
            q=[(r[i],w) for i,w in l if i in r]
            if q:
                g=o.vertex_groups.new(name=b)
                for i,w in q:g.add([i],w,'REPLACE')
        q=o.modifiers.new('a','ARMATURE');q.object=rigo;q.use_deform_preserve_volume=True
    return o
# ---- Material: nur Farbe (Emission); Licht kommt aus eigenem Durchgang
def farbe(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');e.inputs[0].default_value=(*[srgb(x) for x in hx(c)],1);t.links.new(e.outputs[0],o.inputs[0]);return m
hx=lambda c:[int(c[i:i+2],16)/255 for i in(1,3,5)]
srgb=lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def _ov(kind):
    m=bpy.data.materials.new('ov'+kind);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial')
    if kind=='L':s=t.nodes.new('ShaderNodeBsdfDiffuse');s.inputs[0].default_value=(1,1,1,1)
    else:
        s=t.nodes.new('ShaderNodeEmission')
        if kind=='N':
            g=t.nodes.new('ShaderNodeNewGeometry');a=t.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=(.5,.5,.5);a.inputs[2].default_value=(.5,.5,.5);t.links.new(g.outputs['Normal'],a.inputs[0]);t.links.new(a.outputs[0],s.inputs[0])
        if kind=='I':
            g=t.nodes.new('ShaderNodeObjectInfo');c=t.nodes.new('ShaderNodeCameraData');k=t.nodes.new('ShaderNodeCombineColor');d=t.nodes.new('ShaderNodeMath');d.operation='DIVIDE';d.inputs[1].default_value=10
            sp=t.nodes.new('ShaderNodeSeparateColor');t.links.new(g.outputs['Color'],sp.inputs[0]);t.links.new(sp.outputs[0],k.inputs[0]);t.links.new(c.outputs['View Z Depth'],d.inputs[0]);t.links.new(d.outputs[0],k.inputs[1]);t.links.new(k.outputs[0],s.inputs[0])
    t.links.new(s.outputs[0],o.inputs[0]);return m
def sonne(n,d):
    l=bpy.data.lights.new(n,'SUN');l.energy=math.pi;l.angle=.01;o=bpy.data.objects.new(n,l);col.objects.link(o);o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler();return o
def kamera(loc,ziel,lens,shift=(0,0)):
    c=bpy.data.cameras.new('k');c.lens=lens;c.shift_x,c.shift_y=shift;o=bpy.data.objects.new('k',c);col.objects.link(o);o.location=loc;o.rotation_euler=(V(ziel)-V(loc)).to_track_quat('-Z','Y').to_euler();sc.camera=o;return o
def render(W,H,out,key,rim,hell=None,tmp='/tmp/claude-0/s/485437823616/scratchpad/d3/t'):
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.resolution_x,sc.render.resolution_y=W,H;sc.render.film_transparent=True;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0;sc.cycles.diffuse_bounces=0;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32'
    L={'k':sonne('k',key),'r':sonne('r',rim)};B={}
    for n,o in enumerate(q for q in bpy.data.objects if q.type=='MESH'):o.color=(o['oid'] if 'oid' in o else .05+.9*((n*.6180339)%1),0,0,1)
    ov={k:_ov(k) for k in 'LNI'}
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,1,1,1)
    for p,o,li,s in(('A',None,None,16),('K','L','k',16),('R','L','r',16),('O','L',None,24),('N','N',None,1),('M','N',None,8),('I','I',None,1)):
        bg.inputs[1].default_value=1 if p=='O' else 0;sc.cycles.use_denoising=p=='O'
        bpy.context.view_layer.material_override=ov[o] if o else None
        for k,l in L.items():l.hide_render=k!=li
        sc.cycles.samples=s;sc.cycles.pixel_filter_type='BLACKMAN_HARRIS' if s>1 else 'BOX';sc.cycles.filter_width=1.2 if s>1 else .01
        sc.render.filepath=f'{tmp}_{os.getpid()}_{p}.exr';bpy.ops.render.render(write_still=True)
        i=bpy.data.images.load(sc.render.filepath);i.colorspace_settings.name='Non-Color';a=np.empty(W*H*4,'f');i.pixels.foreach_get(a);B[p]=a.reshape(H,W,4)[::-1];os.remove(sc.render.filepath)
    return B
def weich(x,n):
    for _ in range(2):
        for ax in(0,1):
            c=np.cumsum(np.pad(x,[(n+1,n) if a==ax else (0,0) for a in range(x.ndim)],mode='edge'),ax,dtype='f8');k=2*n+1
            x=((np.take(c,range(k,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-k),ax))/k).astype('f')
    return x
TU=(.36,.75)
def comic(B,papier=None,linie=2,schatten=(.40,.42,.66),rimc=(1,.05,.28),th=.18,rth=.45):
    ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
    a=B['A'][...,3:4];A=np.clip(B['A'][...,:3]/np.maximum(a,1e-4),0,1);K=B['K'][...,:1]/np.maximum(a,1e-4);R=B['R'][...,:1]/np.maximum(a,1e-4)
    k=ss(th-.02,th+.02,K);O=np.clip(B['O'][...,:1]/np.maximum(a,1e-4),0,1)
    weichlicht=.80+.20*ss(.1,.95,K);ao=.60+.40*ss(.15,.85,O);sch=np.array(schatten)
    c=A*(sch*(1-k)*(.86+.28*ss(.2,.9,O))+k*weichlicht);c=c*(ao+(1-ao)*np.array([.10,.10,.35]))
    c=c*(1+.12*ss(.80,.84,K)) ;r=ss(rth-.05,rth+.05,R)*(1-.75*k);c=c*(1-r)+(np.array(rimc)*.75+A*.25)*r
    c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
    # Linien
    N=B['N'][...,:3]*2-1;I=B['I'];m=I[...,3]>.5;e=np.zeros(m.shape,'f')
    for ax in(0,1):
        s=lambda x:np.roll(x,-1,ax)
        z,z2=I[...,1]*10,s(I[...,1])*10
        q=(np.abs(I[...,0]-s(I[...,0]))>1e-3)|(m!=s(m))|((np.abs(z-z2)>.03)&m&(I[...,0]<.97))|((N*s(N)).sum(-1)<.55)&m&s(m);e=np.maximum(e,q)
    # Tuschelinien in Falten: konkave Kruemmung im Bild
    Rk=np.array(sc.camera.matrix_world.to_3x3());Nm=(B['M'][...,:3]/np.maximum(B['M'][...,3:4],1e-4)*2-1)@Rk;gr=max(1,round(m.shape[0]/1000));Nm=weich(Nm,gr)
    div=(np.roll(Nm[...,0],-gr,1)-np.roll(Nm[...,0],gr,1))-(np.roll(Nm[...,1],-gr,0)-np.roll(Nm[...,1],gr,0));gl=np.ones(m.shape,bool)
    for dx in(-3*gr,3*gr):
        for ax in(0,1):gl&=np.abs(I[...,0]-np.roll(I[...,0],dx,ax))<1e-3
    tusche=ss(TU[0],TU[1],-div)*gl*m
    dn=weich(np.maximum(e,tusche>.5).astype('f'),5*gr);kl=ss(.035,.06,dn*gr);e=e*(kl>.3);tusche=tusche*kl
    for _ in range(linie-1):e=np.maximum.reduce([e,np.roll(e,1,0),np.roll(e,1,1)])
    e=(e+np.roll(e,1,0)+np.roll(e,-1,0)+np.roll(e,1,1)+np.roll(e,-1,1))/5*1.25;e=np.clip(np.maximum(e,tusche),0,1)[...,None]
    e[:3]=e[-3:]=0;e[:,:3]=e[:,-3:]=0
    al=np.maximum(a,e);c=c*(1-e)+np.array([.03,.03,.06])*e
    if papier is False:return np.concatenate([np.clip(c,0,1),al],2)
    if papier is None:papier=np.ones(3)*.985
    return np.clip(c*al+papier*(1-al),0,1)
def png(a,pfad):
    H,W,n_=a.shape;i=bpy.data.images.new('o',W,H,alpha=n_>3);i.colorspace_settings.name='Non-Color';q=np.ones((H,W,4),'f');q[...,:n_]=a[::-1];i.pixels.foreach_set(q.ravel());i.filepath_raw=pfad;i.file_format='PNG';i.save()
