# Die Auktion: python film.py SHOT W H SAMPLES OUT t1,t2,... | START:END:STEP(in Bildern)
import bpy,bmesh,math,random,sys,time,os
from mathutils import Vector as V,Euler
SH,W,H,S,OUT,FR=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
random.seed(4);pi=math.pi;sin,cos,exp=math.sin,math.cos,math.exp
BAR=1.498;FPS=24
SHOT={'s1':(0,2),'s2':(2,5),'s3':(5,7),'s4':(7,9),'s5':(9,11),'s6':(11,13.5),'s7':(13.5,15),'s8':(15,18)}
T0,T1=[x*BAR for x in SHOT[SH]]
cl=lambda x,a=0,b=1:min(b,max(a,x))
def sm(a,b,x):x=cl((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
mix=lambda a,b,k:a+(b-a)*k
mv=lambda a,b,k:V(a).lerp(V(b),k)
def herz(t,per=2*BAR/4*1.0):  # Doppelschlag 0..1
    p=(t%per)/per;return exp(-((p-.10)/.055)**2)+.55*exp(-((p-.32)/.07)**2)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;col=sc.collection
def P(a):return a.node_tree.nodes['Principled BSDF']
def mat(n,c,r=.5,m=0,em=0,ec=None,**k):
    a=bpy.data.materials.new(n);a.use_nodes=True;b=P(a)
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    b.inputs['Emission Color'].default_value=(*(ec or c),1);b.inputs['Emission Strength'].default_value=em
    for q,v in k.items():b.inputs[q.replace('_',' ')].default_value=v
    return a
def bump(a,scale,st,dist=.02,stretch=(1,1,1),colvar=0):
    nt=a.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5
    c=nt.nodes.new('ShaderNodeTexCoord');m=nt.nodes.new('ShaderNodeMapping');m.inputs['Scale'].default_value=stretch;nt.links.new(c.outputs['Object'],m.inputs[0]);nt.links.new(m.outputs[0],n.inputs['Vector'])
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=dist;nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],P(a).inputs['Normal'])
    if colvar:
        x=nt.nodes.new('ShaderNodeValToRGB');bc=P(a).inputs['Base Color'].default_value[:3];x.color_ramp.elements[0].position=.3;x.color_ramp.elements[1].position=.7
        x.color_ramp.elements[0].color=(*[q*(1-colvar) for q in bc],1);x.color_ramp.elements[1].color=(*[q*(1+colvar) for q in bc],1);nt.links.new(n.outputs[0],x.inputs[0]);nt.links.new(x.outputs[0],P(a).inputs['Base Color'])
    return a
VEL=mat('samt',(.26,.005,.010),.8,Sheen_Weight=.7,Sheen_Roughness=.35);P(VEL).inputs['Sheen Tint'].default_value=(1,.12,.1,1)
DARK=mat('anzug',(.010,.008,.010),.55,Sheen_Weight=.3);HEAD=mat('kopf',(.030,.022,.022),.32)
SHIRT=mat('hemd',(.45,.40,.38),.7);WOOD=bump(mat('holz',(.050,.016,.009),.28),3,.25,.01,(12,1,12),.5)
STEEL=bump(mat('stahl',(.55,.52,.50),.26,1),9,.12,.01);BRASS=bump(mat('messing',(.75,.38,.13),.25,1),7,.1,.01)
BLACK=mat('schwarz',(.006,.004,.004),.32,.4);PAD=mat('schild',(.55,.025,.02),.4);SKIN=mat('handschuh',(.5,.42,.38),.6)
SPLIT=mat('splitter',(1,.93,.9),.0,0,.012,Transmission_Weight=.97,IOR=1.32,Coat_Weight=.5,Coat_Roughness=.02)
GLASS=mat('glas',(1,1,1),.01,Transmission_Weight=1,IOR=1.12)
CARD=bump(mat('pappe',(.30,.16,.075),.85),14,.35,.01,(1,1,6),.25);PAPER=mat('papier',(.62,.52,.40),.9)
GLUT=mat('glut',(1,.05,.01),.5,0,5)
FLESH=bump(mat('fleisch',(.20,.010,.010),.33,0,0,(1,.06,.015),Subsurface_Weight=.10,Subsurface_Scale=.03,Coat_Weight=.7,Coat_Roughness=.12),5,.7,.05,(1,1,.45),.65)
VEIN=mat('ader',(.045,.006,.022),.3,Coat_Weight=.5);ARTERY=mat('arterie',(.42,.05,.03),.3,Coat_Weight=.5)
def obj(n,me,m,loc=(0,0,0),smooth=True,parent=None):
    o=bpy.data.objects.new(n,me);col.objects.link(o);o.location=loc;o.parent=parent
    if m and not me.materials:me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def empty(loc=(0,0,0),parent=None):
    o=bpy.data.objects.new('e',None);col.objects.link(o);o.location=loc;o.parent=parent;return o
def grid(f,nu,nv):
    vs=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];w=nu+1
    me=bpy.data.meshes.new('g');me.from_pydata(vs,[],[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(nv) for i in range(nu)]);return me
def lathe(p,n=64):
    return grid(lambda u,v:(lambda q:(q[0]*cos(u*2*pi),q[0]*sin(u*2*pi),q[1]))(p[int(round(v*(len(p)-1)))]),n,len(p)-1)
def box(s,loc,m,bev=.02,parent=None,rot=(0,0,0)):
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);me=bpy.data.meshes.new('b')
    for v in b.verts:v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    b.to_mesh(me);o=obj('box',me,m,loc,False,parent);o.rotation_euler=rot
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    return o
def tube(pts,r,m,parent=None,rad=None):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=5;c.use_fill_caps=True;s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for i,(p,a) in enumerate(zip(s.bezier_points,pts)):
        p.co=a;p.handle_left_type=p.handle_right_type='AUTO'
        if rad:p.radius=rad[i]
    c.materials.append(m);o=bpy.data.objects.new('t',c);col.objects.link(o);o.parent=parent;return o
def torus(R,r,loc,m,parent=None,rot=(0,0,0)):
    me=grid(lambda u,v:((R+r*cos(v*2*pi))*cos(u*2*pi),(R+r*cos(v*2*pi))*sin(u*2*pi),r*sin(v*2*pi)),96,14);o=obj('ring',me,m,loc,True,parent);o.rotation_euler=rot;return o
def ico(r,m,n=3):
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=n,radius=r);me=bpy.data.meshes.new('k');b.to_mesh(me);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));return me
def light(t,loc,to,e,c,**k):
    l=bpy.data.lights.new('l',t);l.energy=e;l.color=c;[setattr(l,a,v) for a,v in k.items()];o=bpy.data.objects.new('l',l);col.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def kegel(top,bot,r0,r1,c=(1,.62,.42)):   # Lichtkegel ohne Volumen-Rendering
    top,bot=V(top),V(bot);L=(top-bot).length
    m=bpy.data.materials.new('kegel');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;K=nt.links.new
    o=N('ShaderNodeOutputMaterial');ad=N('ShaderNodeAddShader');tr=N('ShaderNodeBsdfTransparent');em=N('ShaderNodeEmission');em.inputs[0].default_value=(*c,1)
    g=N('ShaderNodeNewGeometry');dt=N('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';K(g.outputs['Normal'],dt.inputs[0]);K(g.outputs['Incoming'],dt.inputs[1])
    ab=N('ShaderNodeMath');ab.operation='ABSOLUTE';K(dt.outputs['Value'],ab.inputs[0]);pw=N('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.4;K(ab.outputs[0],pw.inputs[0])
    tc=N('ShaderNodeTexCoord');sx=N('ShaderNodeSeparateXYZ');K(tc.outputs['Object'],sx.inputs[0]);mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=L;mr.inputs[3].default_value=.12;mr.inputs[4].default_value=1;K(sx.outputs[2],mr.inputs[0])
    m1=N('ShaderNodeMath');m1.operation='MULTIPLY';K(pw.outputs[0],m1.inputs[0]);K(mr.outputs[0],m1.inputs[1])
    nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.9;mp=N('ShaderNodeMapping');K(tc.outputs['Object'],mp.inputs[0]);K(mp.outputs[0],nz.inputs['Vector']);m3=N('ShaderNodeMath');m3.operation='MULTIPLY';K(m1.outputs[0],m3.inputs[0]);K(nz.outputs[0],m3.inputs[1])
    m2=N('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=.2;K(m3.outputs[0],m2.inputs[0])
    if SH in('s5','s8'):      # nur die vordere Kegelhaelfte leuchtet, sonst schneidet die hintere durch den Sockel
        inv=N('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;K(g.outputs['Backfacing'],inv.inputs[1]);dp=N('ShaderNodeMath');dp.operation='MULTIPLY';dp.inputs[1].default_value=2;K(inv.outputs[0],dp.inputs[0])
        vo=N('ShaderNodeMath');vo.operation='MULTIPLY';K(m2.outputs[0],vo.inputs[0]);K(dp.outputs[0],vo.inputs[1]);K(vo.outputs[0],em.inputs[1])
    else:K(m2.outputs[0],em.inputs[1])
    K(tr.outputs[0],ad.inputs[0]);K(em.outputs[0],ad.inputs[1]);K(ad.outputs[0],o.inputs[0])
    me=grid(lambda u,v:(mix(r1,r0,v)*cos(u*2*pi),mix(r1,r0,v)*sin(u*2*pi),v*L),64,1);x=obj('kegel',me,m,bot);x.rotation_euler=(top-bot).to_track_quat('Z','Y').to_euler()
    for a in('visible_diffuse','visible_glossy','visible_transmission','visible_shadow','visible_volume_scatter'):setattr(x,a,False)
    x['k']=1;return x,m2.inputs[1],mp.inputs['Location']
STAUB=[]
def staub(n,c,r,m=None,s=.006):
    k=ico(1,m or mat('staub',(1,.45,.28),.5,0,.9),1);rr=random.Random(9)
    for i in range(n):
        o=obj('s',k,None,(0,0,0));q=s*rr.uniform(.25,.75);o.scale=(q,)*3;o.visible_shadow=False
        STAUB.append((o,V(c)+V([rr.uniform(-1,1)*z for z in r]),[rr.uniform(0,6) for _ in range(3)],rr.uniform(.04,.12)))
def staub_an(t):
    for o,p,f,a in STAUB:o.location=p+V((a*2*sin(t*.5+f[0]),a*2*sin(t*.4+f[1]),a*2*sin(t*.35+f[2])-.05*t))
# --- Maschinenherz
def hp(u,v,k=1):
    t=u*2*pi;f=.10+v*(pi-.2);x=16*sin(t)**3/17;z=(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/17
    r=sin(f)**.75;return V((x*r*k,-cos(f)*.58*k,(z*r+.12*(1-r))*k))
def gear(R,n,loc,m,parent,d=.06,rot=0,sp=True):
    b=bmesh.new();a0=[b.verts.new(((R if i%4 in(1,2) else R*.82)*cos((i+.5)/(n*4)*2*pi),0,(R if i%4 in(1,2) else R*.82)*sin((i+.5)/(n*4)*2*pi))) for i in range(n*4)]
    ii=[b.verts.new((R*.6*cos((i+.5)/(n*4)*2*pi),0,R*.6*sin((i+.5)/(n*4)*2*pi))) for i in range(n*4)]
    F=[b.faces.new((a0[i],a0[(i+1)%(n*4)],ii[(i+1)%(n*4)],ii[i])) for i in range(n*4)]
    x=bmesh.ops.extrude_face_region(b,geom=F);[setattr(v,'co',v.co+V((0,-d,0))) for v in x['geom'] if isinstance(v,bmesh.types.BMVert)]
    bmesh.ops.recalc_face_normals(b,faces=b.faces);me=bpy.data.meshes.new('z');b.to_mesh(me);o=obj('rad',me,m,loc,False,parent);q=o.modifiers.new('b','BEVEL');q.width=R*.02;q.segments=2
    for i in range(5):
        a=i/5*2*pi;s=box((R*.62,d*.6,R*.09),(cos(a)*R*.33,-d/2,sin(a)*R*.33),m,R*.015,o,(0,-a,0))
    h=obj('nabe',lathe([(0,-d*.9),(R*.16,-d*.9),(R*.19,-d*.7),(R*.19,d*.7),(0,d*.7)],40),BRASS if m is STEEL else STEEL,(0,-d/2,0),True,o);h.rotation_euler=(pi/2,0,0);return o
def maschinenherz(loc,sc_=.76,rotz=.42):
    E=empty(loc);E.rotation_euler=(0,.06,rotz);E.scale=(sc_,)*3;NU,NV=22,9
    b=bmesh.new();b.from_mesh(grid(lambda u,v:hp(u,v),NU,NV));bmesh.ops.remove_doubles(b,verts=b.verts,dist=.001);bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=99);bmesh.ops.recalc_face_normals(b,faces=b.faces)
    r=bmesh.ops.inset_individual(b,faces=[f for f in b.faces if len(f.verts)==4],thickness=.02,depth=0);rim=set(r['faces']);rr=random.Random(2)
    for f in [f for f in b.faces if len(f.verts)==4 and f not in rim]:
        n=f.normal.copy()*(.035+rr.random()*.018)
        for v in bmesh.ops.extrude_discrete_faces(b,faces=[f])['faces'][0].verts:v.co+=n
    me=bpy.data.meshes.new('p');b.to_mesh(me);h=obj('platten',me,STEEL,smooth=False,parent=E);q=h.modifiers.new('b','BEVEL');q.width=.009;q.segments=2
    obj('kern',grid(lambda u,v:hp(u,v,.985),90,40),GLUT,parent=E)
    niet=ico(.021,BRASS,2)
    for j in range(1,NV):
        for i in range(NU):obj('n',niet,None,hp(i/NU,j/NV,1.045),False,E)
    for pts,r in(([(-.35,-.02,.62),(-.38,0,1.0),(-.12,0,1.22),(.18,.05,1.02),(.2,.05,.7)],.095),([(.45,0,.62),(.52,0,.95),(.8,.02,1.02)],.075),([(-.6,0,.5),(-.82,0,.8),(-.95,0,.78)],.06)):tube(pts,r,BRASS,E)
    for x,y,z,R in((-.95,0,.78,.07),(.8,.02,1.02,.085)):torus(R,.018,(x,y,z),STEEL,E,(0,pi/2,0))
    G=[gear(.27,12,(-.12,-.63,.1),BRASS,E),gear(.17,8,(.275,-.62,-.03),STEEL,E),gear(.13,6,(.10,-.63,.43),BRASS,E)]
    return E,G
def raeder(G,t,sp=.6):
    for g,k,o in zip(G,(1,-1.5,-2),(0,.2,.1)):g.rotation_euler=(0,t*sp*k+o,0)
# --- echtes Herz
def echtherz(loc,s=.3,parent=None):
    E=empty(loc,parent);E.scale=(s,)*3;b=bmesh.new()
    def el(c,r,ry=0):
        m=bmesh.ops.create_icosphere(b,subdivisions=4,radius=1);e=Euler((0,ry,0))
        for v in m['verts']:q=V((v.co.x*r[0],v.co.y*r[1],v.co.z*r[2]));q.rotate(e);v.co=q+V(c)
    el((.08,0,-.1),(.62,.52,.78),-.42);el((-.22,-.1,.1),(.5,.46,.62),-.25);el((.30,.02,-.48),(.34,.33,.42),-.45);el((-.42,.05,.55),(.32,.32,.28));el((.34,.08,.50),(.33,.30,.25))
    def rohr(p,r):
        n=40
        for i in range(n+1):
            u=i/n*(len(p)-1);k=min(int(u),len(p)-2);f=u-k;g=lambda j:V(p[max(0,min(len(p)-1,j))]);a,c0,d,e=g(k-1),g(k),g(k+1),g(k+2)
            c=.5*((2*c0)+(-a+d)*f+(2*a-5*c0+4*d-e)*f*f+(-a+3*c0-3*d+e)*f**3);m=bmesh.ops.create_icosphere(b,subdivisions=2,radius=r)
            for v in m['verts']:v.co+=c
    rohr([(-.05,0,.5),(-.12,0,.95),(.12,.02,1.2),(.42,.08,1.08),(.5,.12,.75)],.165);rohr([(.12,-.2,.45),(.16,-.18,.8),(-.12,-.02,1.0)],.13);rohr([(-.5,.05,.5),(-.52,.05,1.08)],.115)
    for x,z in((.0,1.2),(.2,1.22)):rohr([(x,.02,z-.05),(x+.03,.02,z+.26)],.06)
    me=bpy.data.meshes.new('h');b.to_mesh(me);o=obj('fleisch',me,FLESH,parent=E);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.028;q=o.modifiers.new('s','SMOOTH');q.factor=.5;q.iterations=5
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);mm=bpy.data.meshes.new_from_object(ev);o.modifiers.clear();o.data=mm;mm.polygons.foreach_set('use_smooth',[True]*len(mm.polygons));mm.materials.clear();mm.materials.append(FLESH)
    rr=random.Random(5)
    def ader(a,az,l,r,m,d=0):
        pts=[];z=a
        for i in range(7):
            f=i/6;zz=z-l*f;an=az+.35*sin(f*5+az*3)+f*.25;dr=V((cos(an),sin(an),0));org=V((.22*f*(1 if z>0 else 1),0,zz));ok,h,n,_=mm_ob.ray_cast(org+dr*2,-dr)
            if ok:pts.append(h+n*r*.35)
        if len(pts)>2:
            tube(pts,r,m,E,[1-.75*i/(len(pts)-1) for i in range(len(pts))])
            if d<2:
                k=len(pts)//2;f=k/6;ader(z-l*f,az+.35*sin(f*5+az*3)+f*.25+rr.choice((-.35,.4)),l*.55,r*.6,m,d+1)
    for c0,q in(((.03,.02,1.42),.058),((.23,.02,1.44),.058),((-.52,.05,1.17),.105)):torus(q*.8,q*.34,c0,FLESH,E);obj('loch',lathe([(0,0),(q*.8,0)],24),BLACK,V(c0)+V((0,0,.004)),True,E)
    mm_ob=o;bpy.context.view_layer.update()
    for i in range(11):ader(rr.uniform(.35,.75),i/11*2*pi+rr.uniform(-.2,.2),rr.uniform(.8,1.3),rr.uniform(.024,.042),ARTERY if i%2 else VEIN)
    return E
def schlag(E,t,s,amp=1,per=1.498):
    h=herz(t,per)*amp;E.scale=(s*(1+.07*h),s*(1+.07*h),s*(1-.035*h+.02*h));return h
def karton(loc,s=1,rotz=.0):
    B=empty(loc);B.scale=(s,)*3;B.rotation_euler=(0,0,rotz);w,d,h,t=1.05,.86,.40,.022
    box((w,d,t),(0,0,t/2),CARD,.004,B)
    for y in(-d/2,d/2):box((w,t,h),(0,y,h/2),CARD,.004,B)
    for x in(-w/2,w/2):box((t,d,h),(x,0,h/2),CARD,.004,B)
    for y,a in((-d/2,2.25),(d/2,-2.0)):
        e=empty((0,y,h),B);e.rotation_euler=(a if y>0 else a,0,0);e.rotation_euler=((-1 if y<0 else 1)*-0.0,0,0);f=box((w*.99,.36,t*.8),(0,(.17 if y>0 else -.17),0),CARD,.004,e);e.rotation_euler=((-.75 if y>0 else .75)*1.0,0,0)
    for x,a in((-w/2,-1),(w/2,1)):
        e=empty((x,0,h),B);box((.36,d*.98,t*.8),(a*.17,0,0),CARD,.004,e);e.rotation_euler=(0,a*.62,0)
    rr=random.Random(3)   # zerknuelltes Papier
    for i in range(16):
        p=(rr.uniform(-.4,.4),rr.uniform(-.3,.3),.08+rr.uniform(0,.1));m=ico(.13,PAPER,2);[setattr(v,'co',v.co*rr.uniform(.6,1.25)) for v in m.vertices];o=obj('pap',m,None,p,False,B);m.polygons.foreach_set('use_smooth',[False]*len(m.polygons))
    box((.17,.004,.1),(.26,-d/2-.02,.22),PAPER,.002,B,(0,.18,0));tube([(.2,-d/2-.012,.27),(.17,-d/2-.02,.33),(.12,-d/2,.40)],.004,DARK,B)
    return B
# --- Saal
def buehne(seiten=True):
    for i in range(34):box((16/34-.012,6,.1),(-8+16/34*(i+.5),6,.95),WOOD,.006)
    box((16,5.9,.9),(0,6,.45),WOOD,.01);box((16.2,.12,.12),(0,2.98,.99),BRASS);box((60,60,.1),(0,-10,-.05),WOOD)
    fold=lambda x:.26*sin(x*4.6+.5*sin(x*.9))+.10*sin(x*10.3+1)+.06*sin(x*2.1)
    obj('vorhang',grid(lambda u,v:((u-.5)*20,8+fold((u-.5)*20)*(1-.25*v),1+v*9),700,20),VEL)
    if seiten:
        for s in(-1,1):
            g=lambda v:exp(-((v-.30)/.15)**2)
            obj('seite',grid(lambda u,v,s=s:(s*(3.5+1.3*g(v)+u*(4.6-2.6*g(v))),4.3+.2*sin(u*50)*(1-.5*g(v)),1+v*9),420,90),VEL);torus(1.02,.05,(s*5.75,4.3,3.7),BRASS,None,(.0,.15*s,0)).scale=(1,.3,1)
        def sw(u,v):k=(u*4)%1;q=sin(k*pi)**.8;return((u-.5)*17,3.7+.22*sin(v*24)*sin(k*pi),7.6-1.3*q*v-v*.4)
        obj('schal',grid(sw,400,60),VEL)
def podest():
    obj('podest',lathe([(0,0),(.95,0),(.95,.1),(.8,.16),(.62,.28),(.56,.5),(.56,1.05),(.64,1.2),(.86,1.3),(.9,1.36),(.9,1.44),(0,1.44)],96),BLACK,(0,5,1))
    for z,r in((1.12,.95),(2.36,.9),(1.34,.6),(2.16,.63)):torus(r,.022,(0,5,z),BRASS)
KUP=[(.8,0)]+[(.8,1.05*i/10) for i in range(1,11)]+[(.8*cos(a*pi/2/24),1.05+.8*sin(a*pi/2/24)) for a in range(1,25)]
def glocke():
    g=obj('glas',lathe(KUP,96),GLASS,(0,5,2.45));q=g.modifiers.new('s','SOLIDIFY');q.thickness=.018;g.visible_shadow=False;obj('knauf',ico(.07,BRASS),None,(0,5,4.36));return g
def scherben():
    g=lathe(KUP,72);cs=[];rr=random.Random(8)
    for i in range(80):
        a=rr.uniform(0,2*pi);k=rr.choice(KUP);z=rr.uniform(0,1.85);r=.8 if z<1.05 else math.sqrt(max(0,.64-(z-1.05)**2));cs.append(V((r*cos(a),r*sin(a),z)))
    b0=bmesh.new();b0.from_mesh(g);bmesh.ops.remove_doubles(b0,verts=b0.verts,dist=.0001);R=[]
    for i,ci in enumerate(cs):      # glatte Bruchkanten: Kuppel an den Mittelebenen zu den Nachbarn schneiden
        x=b0.copy()
        for cj in sorted((q for q in cs if q is not ci),key=lambda q:(q-ci).length):
            if not x.verts:break
            if (cj-ci).length/2>max((v.co-ci).length for v in x.verts):break
            bmesh.ops.bisect_plane(x,geom=x.verts[:]+x.edges[:]+x.faces[:],dist=1e-5,plane_co=(ci+cj)/2,plane_no=cj-ci,clear_outer=True)
        if not x.faces:continue
        c=sum((v.co for v in x.verts),V())/len(x.verts);bmesh.ops.translate(x,verts=x.verts,vec=-c)
        me=bpy.data.meshes.new('s');x.to_mesh(me);x.free();o=obj('scherbe',me,SPLIT,c+V((0,5,2.45)),True);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.022;q=o.modifiers.new('e','EDGE_SPLIT');q.split_angle=.6;o.visible_shadow=False
        d=(c-V((0,0,.95))).normalized();R.append((o,c+V((0,5,2.45)),d*rr.uniform(1.1,2.8)+V((rr.uniform(-.3,.3),-rr.uniform(.2,1.4),rr.uniform(.1,1.1))),[rr.uniform(-4,4) for _ in range(3)]))
    return R
LEUTE=[];MENSCH=[]
def publikum(front=False,rows=7,gap=.62,p=.68,frei=1.35):
    sm_=ico(1,HEAD,4);body=lathe([(.30,-.6),(.31,-.2),(.33,.1),(.325,.24),(.27,.34),(.16,.40),(.085,.45),(.075,.56),(0,.57)],36);body.materials.append(DARK)
    disc=lathe([(0,-.018),(.225,-.018),(.235,0),(.225,.018),(0,.018)],48);disc.materials.append(PAD);ring=lathe([(.17,-.024),(.19,-.024),(.19,.024),(.17,.024),(.17,-.024)],48);ring.materials.append(BRASS);glove=ico(1,SKIN,2)
    st=grid(lambda u,v:((u-.5)*.16*(1-v*.9),-.0,.38-.38*v),2,8);st.materials.append(SHIRT);rr=random.Random(12)
    for row in range(rows):
        y=1.3-row*1.35
        for k in range(-7,8):
            x=k*.92+(row%2)*.4+rr.uniform(-.06,.06);z=1.05+rr.uniform(-.05,.05);rz=rr.uniform(-.2,.2);h=rr.random();pick=rr.random();s=rr.choice((-1,1));tl=rr.uniform(-.2,.2);ln=rr.uniform(.8,1.08)
            box((.62,.1,1.0),(x,y-.34,.72),VEL,.05);torus(.02,.02,(x,y-.34,1.24),BRASS)
            if abs(x)<gap:continue
            E=empty((x,y,z));E.rotation_euler=(0,0,rz);MENSCH.append(E)
            o=obj('k',body,None,(0,0,0),True,E);o.scale=(1.08,.7,1);o=obj('k',sm_,None,(0,0,.7),True,E);o.scale=(.125,.148,.175)
            for q in(-1,1):tube([(q*.3,0,.2),(q*.36,.08,-.12),(q*.2,.34,-.3)],.075,DARK,E) if not(q==s and pick<p) else None
            if front:
                for q in(-1,1):
                    if q==s and pick<p:continue
                    g=obj('hand',glove,None,(q*.155,.40,-.335),True,E);g.scale=(.062,.085,.055);g.rotation_euler=(-.55,0,q*.45)
                f=obj('hemd',st,None,(0,.232,.02),False,E);f.rotation_euler=(-.05,0,0);box((.035,.01,.26),(0,.245,.2),PAD,.006,E)
            if pick<p and (abs(x)>frei or row==0 and front):
                A=empty((s*.3,0,.2),E);hd=V((s*.07,.14,ln));tube([(0,0,0),hd*.5+V((s*.06,-.02,-.02)),hd],.066,DARK,A,[1.15,1,.8]);g=obj('hand',glove,None,hd,True,A);g.scale=(.055,.05,.065)
                C=empty(hd,A);C.rotation_euler=(0,tl,0);tube([(0,0,-.05),(0,0,.32)],.013,WOOD,C);d=obj('d',disc,None,(0,0,.5),True,C);d.rotation_euler=(pi/2,0,0);d=obj('d',ring,None,(0,0,.5),True,C);d.rotation_euler=(pi/2,0,0)
                LEUTE.append((A,rr.random(),row,x))
def schild(A,k):  # 0 unten, 1 oben
    A.rotation_euler=(-2.35*(1-k),0,0);A.scale=(1,)*3
def saallicht(k=1):
    L=[light('AREA',(0,6.6,7.4),(0,-3,1.2),620*k,(1,.055,.035),size=5)]        # rote Kante auf das Publikum
    for x in(-6.4,-3.4,3.4,6.4):L.append(light('SPOT',(x,6.7,1.12),(x*.98,8,6),(150 if abs(x)>4 else 80)*k,(1,.045,.03),spot_size=1.2,spot_blend=1,shadow_soft_size=.2))
    L.append(light('AREA',(-7,1,6),(0,5,3),90*k,(1,.07,.05),size=4));L.append(light('AREA',(7,1,6),(0,5,3),90*k,(1,.07,.05),size=4))
    return [(l,l.data.energy) for l in L]
# Hochformat: je Szene Brennweiten-Faktor, Verschiebung rechts/oben
HOCH={'s1':(1,.085,0),'s2':(1.18,0,0),'s5':(1.04,0,0),'s6':(1,.05,0),'s7':(.88,.045,0),'s8':(1.12,0,.015)}.get(SH,(1,0,0)) if H>W else (1,0,0)
def cam(loc,to,lens=47,fs=1.2,foc=None,roll=0):
    lens*=HOCH[0];C.data.shift_x,C.data.shift_y=HOCH[1:]
    C.location=loc;q=(V(to)-V(loc)).to_track_quat('-Z','Y');C.rotation_euler=q.to_euler();C.rotation_euler.rotate_axis('Z',roll);C.data.lens=lens;C.data.dof.use_dof=True;C.data.dof.aperture_fstop=fs;C.data.dof.focus_distance=foc if isinstance(foc,(int,float)) else (V(foc or to)-V(loc)).length
C=bpy.data.objects.new('c',bpy.data.cameras.new('c'));col.objects.link(C);sc.camera=C;C.data.clip_start=.01
handheld=lambda t:V((.012*sin(t*.9)+.006*sin(t*2.1),0,.010*sin(t*1.1+1)))
WORT=[.5,.85,1.21,1.6,2.0,2.4,2.72]
# ================= Szenen (x = Sekunden seit Szenenbeginn, t = Filmzeit)
if SH in('s1','s2','s7'):
    buehne(SH!='s1');podest();E,G=maschinenherz((0,5,3.42));LL=saallicht(.35 if SH=='s1' else 1)
    key=light('SPOT',(.5,4.75,12.2),(0,5,3),11000,(1,.80,.62),spot_size=.25,spot_blend=.3,shadow_soft_size=.12);f1=light('AREA',(-4.2,2.6,4.6),(0,5,3.4),190,(1,.5,.36),size=1.6);f2=light('AREA',(3.6,6.6,4.8),(0,5,3.4),130,(1,.10,.06),size=1.2)
    ko,ke,kn=kegel((.35,4.8,10.5),(0,5,1.02),.35,1.35);staub(160,(0,4.6,4),(1.6,1.6,2.6))
if SH=='s1':
    f1.location=(-1.6,2.6,5.0);f1.rotation_euler=(V((0,5,3.4))-f1.location).to_track_quat('-Z','Y').to_euler();f1.data.size=.5
    def fr(x,t):
        D=T1-T0;on=sm(.55,2.2,x);fl=1-.5*exp(-((x-1.02)/.05)**2);k=x/D
        key.data.energy=11000*on*fl;f1.data.energy=170*on*fl;f2.data.energy=16+150*sm(0,1.8,x);ke.default_value=.05*on;P(GLUT).inputs['Emission Strength'].default_value=.5+5.5*on*(.8+.4*herz(t));raeder(G,t,.45);staub_an(t)
        cam(mv((-1.10,3.10,3.18),(-.25,2.72,3.62),sm(-.6,1.5,k)),mv((-.28,4.6,3.30),(.02,4.6,3.50),k),60,1.6,(-.05,4.45,3.5))
if SH=='s2':
    glocke();publikum(p=.85,frei=1.15);
    def fr(x,t):
        k=sm(-.35,1.25,x/(T1-T0));kick=0
        for A,r,row,px in LEUTE:
            w=WORT[int(r*6.99)]-.066+(r*37%1)*.16;y=x-w;a=0 if y<-.12 else 1-exp(-(y+.12)*5.2)*cos((y+.12)*6.5)*1.0
            schild(A,a);A.rotation_euler.rotate_axis('Y',.03*sin(t*1.3+r*40)*cl(a))
        P(GLUT).inputs['Emission Strength'].default_value=5+3*herz(t);raeder(G,t,.6);kn.default_value=(0,t*.12,t*.2);ke.default_value=.11;staub_an(t)
        E.rotation_euler=(0,.06,.42-.10*x);cam(mv((-.9,-7.9,2.15),(.12,-6.2,2.35),k)+handheld(t),mv((0,5,3.10),(0,5,2.95),k),mix(38,50,k),1.3,(0,4.6,3.4))
if SH=='s3':
    IN=bump(mat('innen',(.20,.16,.15),.38,1),5,.3,.02,colvar=.3)
    b=bmesh.new();b.from_mesh(grid(lambda u,v:hp(u,v,6),30,12));bmesh.ops.remove_doubles(b,verts=b.verts,dist=.01)
    b2=[f for f in b.faces if f.calc_center_median().y<-2.6];bmesh.ops.delete(b,geom=b2,context='FACES');bmesh.ops.inset_individual(b,faces=list(b.faces),thickness=.10,depth=-.14)
    me=bpy.data.meshes.new('h');b.to_mesh(me);o=obj('huelle',me,IN,smooth=False);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.12;q=o.modifiers.new('b','BEVEL');q.width=.02
    niet=ico(.07,BRASS,2);[obj('n',niet,None,hp(i/30,j/12,5.93),False) for j in range(3,12) for i in range(30)]
    GG=[]
    for R,n,l,m in((1.7,20,(-1.9,2.1,1.1),BRASS),(1.05,12,(1.15,2.6,2.35),STEEL),(1.35,16,(2.35,2.3,.05),BRASS),(1.0,12,(-1.35,2.3,-1.5),BRASS),(.62,8,(-3.3,1.9,2.8),STEEL),(.7,9,(.55,1.9,-2.5),BRASS)):GG.append((gear(R,n,l,m,None,.22),R))
    for x,z in((-1.9,1.1),(1.15,2.35),(2.35,.05),(-1.35,-1.5)):tube([(x,1.4,z),(x,4,z)],.12,STEEL)
    # leere Halterung in der Mitte: hier fehlt etwas
    H0=empty((0,0,.1));torus(.62,.045,(0,0,-.55),BRASS,H0);[tube([(.62*cos(a),.62*sin(a),-.55),(.86*cos(a),.86*sin(a),-.05),(.66*cos(a),.66*sin(a),.5),(.5*cos(a),.5*sin(a),.62)],.035,BRASS,H0,[1.3,1,.8,.3]) for a in [i/6*2*pi for i in range(6)]]
    tube([(0,0,-.55),(0,0,-3.6)],.09,STEEL);[tube([(.62*cos(a),.62*sin(a),-.55),(0,0,-.8)],.03,BRASS,H0) for a in [i/3*2*pi for i in range(3)]]
    for x,z,tx in((-1.0,4.6,.0),(1.6,4.4,.1)):light('SPOT',(x,1.0,z),(tx,0,-.5),900,(1,.66,.45),spot_size=.35,spot_blend=.5,shadow_soft_size=.08)
    ko,ke,kn=kegel((-1.0,1.0,4.5),(.1,-.1,-2.2),.12,.95);ke.default_value=.10;light('AREA',(-4,-2.5,-1),(0,2,0),260,(1,.07,.04),size=2);light('AREA',(4,-1,2.4),(0,2,0),150,(1,.10,.06),size=1.5);light('POINT',(0,3.0,0),(0,0,0),110,(1,.10,.04),shadow_soft_size=.5);staub(170,(0,-1,.4),(2.4,2.2,2.2),s=.010)
    def fr(x,t):
        k=x/(T1-T0)
        for i,(g,R) in enumerate(GG):g.rotation_euler=(0,(-1)**i*t*.55/R+i*.13,0)
        H0.rotation_euler=(0,0,t*.18);kn.default_value=(0,t*.1,t*.15);staub_an(t);cam(mv((1.25,-6.3,-.75),(-.15,-3.7,.25),sm(-.45,1.3,k)),(0,0,mix(.35,.12,k)),34,1.4,(0,-.3,.1),mix(.05,-.02,k))
if SH=='s4':
    for i in range(26):box((.44,14,.1),(-5.6+i*.45,3,-.05),WOOD,.008)
    obj('rueck',grid(lambda u,v:((u-.5)*13+(.12 if u>.56 else -.12),5.2+.24*sin(u*62)+.08*sin(u*140),v*8),600,8),VEL)
    KI=bump(mat('kiste',(.075,.036,.018),.7),4,.4,.01,(1,1,10),.4)
    for l,s,r in(((-2.3,3.6,.6),(1.3,1.1,1.2),.2),((-2.5,3.7,1.6),(.9,.9,.8),-.3),((2.5,3.9,.75),(1.4,1.0,1.5),-.15),((3.4,2.8,.4),(.9,.8,.8),.4)):
        e=empty(l);e.rotation_euler=(0,0,r);box(s,(0,0,0),KI,.02,e)
        for z in(-.42,0,.42):box((s[0]*1.02,s[1]*1.02,.1),(0,0,z*s[2]),WOOD,.01,e)
    for i,x in enumerate((-3.3,-3.05,3.0)):tube([(x,4.6,8),(x+.05,4.5,3),(x,4.4,.4)],.03,PAPER)
    B=karton((0,1.6,0),1.25,.28);E=echtherz((0,-.02,.44),.30,B);E.rotation_euler=(.12,.15,-.2)
    gl=light('POINT',(-.42,1.15,.95),(0,0,0),20,(1,.30,.10),shadow_soft_size=.12);gi=light('POINT',(.30,1.72,.34),(0,0,0),6,(1,.22,.07),shadow_soft_size=.08)
    light('SPOT',(1.7,6.6,5.6),(.0,1.5,0),700,(1,.10,.05),spot_size=.7,spot_blend=.8);light('AREA',(-3.4,-1.2,3.4),(0,1.6,.4),34,(1,.42,.28),size=1.6);light('AREA',(.8,5.0,2.2),(.2,1,.2),90,(1,.06,.035),size=1.2)
    slit=box((.10,.02,7),(.30,5.62,3.5),mat('spalt',(1,.45,.25),.5,0,16),0);staub(120,(0,1.2,1.3),(1.8,1.4,1.0),s=.0045)
    def fr(x,t):
        k=x/(T1-T0);h=schlag(E,t,.30);gl.data.energy=6+13*h;gi.data.energy=5+15*h;P(FLESH).inputs['Emission Strength'].default_value=.02+.13*h;staub_an(t)
        cam(mv((-1.05,-2.3,1.95),(-.34,-.62,1.78),sm(-.35,1.3,k))+handheld(t)*.6,mv((0,1.6,.62),(0,1.6,.66),k),50,1.6,(0,1.45,.62))
if SH in('s5','s6','s8'):
    buehne();podest();ME,G=maschinenherz((0,5,3.42));glocke();B=karton((0,3.75,1.0),.80,.22);E=echtherz((0,-.02,.46),.33,B);E.rotation_euler=(.12,.15,-.2);LL=saallicht(1)
    gl=light('POINT',(-.5,3.05,1.75),(0,0,0),30,(1,.28,.09),shadow_soft_size=.15);gi=light('POINT',(.2,3.85,1.2),(0,0,0),5,(1,.22,.07),shadow_soft_size=.06)
    key=light('SPOT',(.3,3.2,11.5),(0,3.75,1.2),3400,(1,.74,.54),spot_size=.17,spot_blend=.45,shadow_soft_size=.12);ko,ke,kn=kegel((.2,3.4,10.2),(0,3.75,1.02),.2,.86);staub(140,(0,3.3,2.6),(1.4,1.2,1.7),s=.005)
    def puls(t,x,amp=1,per=BAR,g=1):
        h=schlag(E,t,.33,amp,per);gl.data.energy=g*(13+50*h);gi.data.energy=g*(4+14*h);P(FLESH).inputs['Emission Strength'].default_value=g*(.02+.15*h);staub_an(t);raeder(G,t,.25);kn.default_value=(0,t*.12,t*.2);return h
if SH=='s5':
    publikum(p=.6)
    def fr(x,t):
        k=x/(T1-T0)
        for A,r,row,px in LEUTE:schild(A,mix(.88,.35,sm(.1,2.6,x)) if r<.4 else 1-sm(-.3,.6,x+r-.9))
        h=puls(t,x);[setattr(l.data,'energy',e*(.62+.55*h)) for l,e in LL];key.data.energy=3400*sm(-.3,.8,x);ke.default_value=.13*sm(-.3,.8,x);P(GLUT).inputs['Emission Strength'].default_value=.6
        cam(mv((.75,-4.6,1.95),(.1,-1.3,2.0),sm(-.35,1.3,k))+handheld(t),mv((0,4,2.25),(0,3.8,1.85),k),mix(46,52,k),1.3,(0,3.7,1.5))
if SH=='s6':
    publikum(True,7,.0,.85,0)
    rim=light('AREA',(0,-11,6.5),(0,0,1),420,(1,.05,.03),size=8);fl=light('AREA',(0,3.2,5.2),(0,-2,1.2),260,(1,.34,.2),size=2.5);[setattr(l,'hide_render',True) for l,e in LL[:1]]
    reihe=[light('AREA',(0,1.9-r*1.35,3.7),(0,1.3-r*1.35,1.2),95,(1,.13,.07),shape='RECTANGLE',size=11,size_y=.35) for r in range(7)]
    def fr(x,t):
        k=x/(T1-T0);h=puls(t,x,g=.55);P(GLUT).inputs['Emission Strength'].default_value=.4;w=(7.30,7.66,8.03,8.42)
        # je Wort sinkt ein Teil der Schilder; danach erlischt Reihe fuer Reihe das Licht (Filmzeit: P4 + 6.5 Takte)
        for A,r,row,px in LEUTE:
            q=x-(w[int(r*3.99)]-.066+6.5*BAR-T0)-(r*29%1)*.18;schild(A,1-sm(-.1,.75,q))
        for r,l in enumerate(reihe):l.data.energy=95*(1-.985*sm(0,.4,x-(1.5+(6-r)*.165)))+42*sm(2.98,3.6,x)
        d=1-sm(1.5,2.85,x);rim.data.energy=3+417*d;fl.data.energy=2+258*d+16*sm(2.98,3.6,x);key.data.energy=1700;ke.default_value=.05
        cam(mv((.75,6.05,2.02),(.25,5.75,2.12),sm(-.3,1.3,k))+V((0,0,0)),mv((-.05,0,1.42),(0,0,1.45),k),29,2.4,mix(5.2,3.4,sm(1.4,2.6,x)))
        ME.hide_render=True
    MA=[c for e in MENSCH for c in e.children_recursive]
    fr0=fr
    def fr(x,t):
        fr0(x,t);[setattr(o,'hide_render',x>2.95) for o in MA]
    for o in list(bpy.data.objects):
        if o.name.startswith(('podest','glas','knauf','ring')) and abs(o.location.y-5)<.01:o.hide_render=True
    for o in [ME]+list(ME.children_recursive):o.hide_render=True
if SH=='s7':
    R=scherben();GL=glocke();kn_=bpy.data.objects['knauf'];publikum(p=0)
    TI=box((2.6,1.0,.12),(0,1.25,2.32),WOOD,.03);obj('block',lathe([(0,0),(.36,0),(.38,.03),(.38,.09),(.33,.13),(0,.13)],64),WOOD,(.62,1.25,2.38));torus(.383,.012,(.62,1.25,2.44),BRASS)
    HA=empty((1.75,1.25,2.66));tube([(0,0,0),(-1.05,0,0)],.034,WOOD,HA,[1.5,.9]);ko_=obj('kopf',lathe([(0,-.30),(.15,-.30),(.17,-.27),(.17,-.17),(.135,-.13),(.135,.13),(.17,.17),(.17,.27),(.15,.30),(0,.30)],64),WOOD,(-1.13,0,0),True,HA)
    for z in(-.15,.15):torus(.15,.014,(-1.13,0,z),BRASS,HA)
    for l,e in LL[:1]:l.data.energy=e*.5
    hf=light('AREA',(-1.6,-.6,4.2),(.6,1.25,2.6),46,(1,.5,.32),size=.8);hr=light('AREA',(2.2,3.0,3.6),(.7,1.25,2.6),60,(1,.12,.06),size=.7);sp=[]
    sk=ico(1,mat('funke',(1,.75,.5),.5,0,14),1);rr=random.Random(6)
    for i in range(46):o=obj('f',sk,None,(0,0,-9));o.visible_shadow=False;a=rr.uniform(0,2*pi);v=rr.uniform(.5,2.2);sp.append((o,V((cos(a)*v,sin(a)*v,rr.uniform(.3,1.8))),rr.uniform(.003,.008)))
    TH=9.36-.066+8*BAR-T0
    def fr(x,t):
        q=x-TH;up=sm(0,TH-.24,x);dn=cl((q+.2)/.2)**2.2;a=.10+.95*up;a=a*(1-dn) if q<0 else .07*exp(-q*5)*abs(sin(q*14));HA.rotation_euler=(0,a,0)
        z=0 if q<0 else (q*.62+.38*(1-exp(-q*9))/9*3)      # Zeitlupe nach dem Aufprall
        for o,p,v,w in R:o.location=p+v*z*.85+V((0,0,-1.25*z*z));o.rotation_euler=[c*z for c in w]
        GL.hide_render=q>=0
        for o,_,_,_ in R:o.hide_render=q<0
        kn_.location=(0,5-.5*z,4.36+.4*z-1.4*z*z)
        for o,v,r in sp:
            f=cl(1-z/.75) if q>=0 else 0;o.scale=(r*f+1e-5,)*3;o.location=V((.62,1.25,2.56))+v*z*.8+V((0,0,-1.6*z*z))
        b=exp(-q*5) if q>=0 else 0;key.data.energy=11000*(1+.6*b)*(1 if q<0 else mix(1,.35,sm(.35,1.1,q)));P(GLUT).inputs['Emission Strength'].default_value=6 if q<0 else 6*exp(-q*2.6)+7*b;ke.default_value=.10
        raeder(G,min(x,TH)+(1-exp(-max(0,q)*3))/3,.6);staub_an(t);s=.03*b
        cam(mv((-.55,-2.75,2.98),(-.25,-2.35,2.92),sm(-.3,1.3,x/(T1-T0)))+V((s*sin(q*60),0,s*cos(q*53))),(.16,3,2.98),40,2.0,mix(4.1,7.2,sm(.02,.42,q)))
if SH=='s8':
    publikum(p=0,gap=99)
    for o in [ME]+list(ME.children_recursive):o.hide_render=True
    rr=random.Random(4)
    for i in range(70):
        me=bpy.data.meshes.new('sp');r=rr.uniform(.03,.11);me.from_pydata([(r*cos(a)*rr.uniform(.5,1),r*sin(a)*rr.uniform(.5,1),0) for a in(0,2.1,4.2)],[],[(0,1,2)]);a=rr.uniform(0,2*pi);d=rr.uniform(.75,2.6);x,y=d*cos(a),4.6+d*sin(a)*.7
        if y<3.1 or abs(x)<.62 and abs(y-3.75)<.6:continue
        o=obj('sp',me,SPLIT,(x,y,1.03),False);o.modifiers.new('s','SOLIDIFY').thickness=.015;o.rotation_euler=(rr.uniform(-.12,.12),rr.uniform(-.12,.12),0)
    for o in list(bpy.data.objects):
        if o.name.startswith(('glas','knauf')):o.hide_render=True
    BT=[.15,1.45,3.0]
    def fr(x,t):
        k=x/(T1-T0);h=0;b=[(0.12,1),(1.40,.9),(2.95,.6)]
        for a,m in b:q=x-a;h+=m*(exp(-((q-.09)/.075)**2)+.55*exp(-((q-.36)/.10)**2))
        off=1-sm(3.15,3.75,x);E.scale=(.33*(1+.07*h),.31*(1+.07*h),.31*(1-.02*h));g=mix(1,.5,sm(0,3,x))*(1-sm(3.3,4.15,x));gl.data.energy=g*(12+48*h);gi.data.energy=g*(4+9*h);P(FLESH).inputs['Emission Strength'].default_value=g*(.03+.17*h)
        for l,e in LL:l.data.energy=e*mix(.30,.07,sm(0,2.6,x))*off
        key.data.energy=4600*off;ke.default_value=.12*off;kn.default_value=(0,t*.12,t*.2);staub_an(t)
        cam(mv((.05,-1.2,2.15),(.0,-4.6,2.35),sm(-.25,1.25,k))+handheld(t)*.7,mv((0,3.9,1.75),(0,4,2.25),sm(-.25,1.25,k)),44,1.5,(0,3.7,1.4))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=S;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=6;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transmission_bounces=6;cy.transparent_max_bounces=12;cy.sample_clamp_indirect=3;cy.sample_clamp_direct=12;cy.caustics_reflective=cy.caustics_refractive=False;cy.use_light_tree=True
r=sc.render;r.use_persistent_data=True;r.resolution_x,r.resolution_y=W,H;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35;r.image_settings.file_format='PNG'
if len(sys.argv)>7:r.threads_mode='FIXED';r.threads=int(sys.argv[7])
os.makedirs(OUT,exist_ok=True)
A,Z=round(T0*FPS),round(T1*FPS)
if ':' in FR:a,b,s=map(int,FR.split(':'));fs=range(A+a,min(Z,A+b) if b else Z,s)
else:fs=[A+int(float(q)*FPS) for q in FR.split(',')]
for f in fs:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p):continue
    t0=time.time();t=f/FPS;cy.seed=f;fr(t-T0,t);r.filepath=p[:-4]+'_.png';bpy.ops.render.render(write_still=True);os.replace(p[:-4]+'_.png',p);print(SH,f,round(time.time()-t0,1),'s',flush=True)
