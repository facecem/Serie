from basis import *
from mathutils.bvhtree import BVHTree
from mathutils import noise
random.seed(7);pi=math.pi
KOPF=tuple(float(x) for x in os.environ.get('KOPF','-2,4,0').split(','))
for n,k in(('macrodetails/asian-male-young',.45),('macrodetails/caucasian-male-young',.55),('macrodetails/universal-male-young-averagemuscle-minweight',.55),('macrodetails/universal-male-young-averagemuscle-averageweight',.45),
 ('macrodetails/height/male-young-averagemuscle-minweight-maxheight',.35),('macrodetails/proportions/male-young-averagemuscle-minweight-idealproportions',.8),
 ('head/head-invertedtriangular',.6),('chin/chin-triangle',.9),('chin/chin-width-decr',.6),('nose/nose-scale-horiz-decr',.6),('nose/nose-point-width-decr',.5),
 ('eyes/l-eye-scale-incr',.9),('eyes/r-eye-scale-incr',.9),('eyes/l-eye-height2-incr',.5),('eyes/r-eye-height2-incr',.5),('eyes/l-eye-corner2-up',.6),('eyes/r-eye-corner2-up',.6),
 ('expression/units/caucasian/eyebrows-left-down',.8),('expression/units/caucasian/eyebrows-right-down',.8),('expression/units/caucasian/mouth-depression',.35),('expression/units/caucasian/eye-left-opened-up',.55),('expression/units/caucasian/eye-right-opened-up',.55)):morph(n,k)
fertig();R,W=rig()
HAUT,NARBE,NAVY,NAVY2,ROT,BLAU,BLAU2,WEISS,GRAU,HAAR,HAAR2,SCHW,PINK=[farbe(n,c) for n,c in(('haut','#f8e3d3'),('narbe','#e23a4c'),('navy','#25335c'),('navy2','#1a2446'),('rot','#ee463c'),('blau','#3c82f2'),('blau2','#2a5fc8'),('weiss','#f5f5fb'),('grau','#a7a4b2'),('haar','#12384c'),('haar2','#1d5064'),('schw','#0d0f1a'),('pink','#ff3fae'))]
def knoten(m):return m.node_tree,m.node_tree.nodes['Emission'] if 'Emission' in m.node_tree.nodes else m.node_tree.nodes[0]
lin=lambda c:(*[srgb(x) for x in hx(c)],1)
def rest(t):
    a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='rest';return a.outputs['Vector']
def mathe(t,op,a,b=0,c=None):
    n=t.nodes.new('ShaderNodeMath');n.operation=op
    for i,x in enumerate((a,b,c)):
        if x is None:continue
        if isinstance(x,(int,float)):n.inputs[i].default_value=x
        else:t.links.new(x,n.inputs[i])
    return n.outputs[0]
def misch(t,f,a,b):
    n=t.nodes.new('ShaderNodeMix');n.data_type='RGBA'
    t.links.new(f,n.inputs[0])
    for i,x in((6,a),(7,b)):
        if isinstance(x,str):n.inputs[i].default_value=lin(x)
        else:t.links.new(x,n.inputs[i])
    return n.outputs[2]
def hautmat():
    t,e=knoten(HAUT);r=rest(t);s=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(r,s.inputs[0]);x,y,z=s.outputs
    n=t.nodes.new('ShaderNodeTexVoronoi');n.inputs['Scale'].default_value=38;t.links.new(r,n.inputs['Vector']);k=n.outputs['Color'];sk=t.nodes.new('ShaderNodeSeparateColor');t.links.new(k,sk.inputs[0]);v=mathe(t,'MULTIPLY',mathe(t,'SUBTRACT',sk.outputs[0],.5),.022)
    # rechte Gesichtshaelfte, von der Stirn schraeg zum Kinn, plus rechte Hand
    grenze=mathe(t,'ADD',mathe(t,'MULTIPLY',mathe(t,'SUBTRACT',z,1.80),.13),v)
    f=mathe(t,'LESS_THAN',mathe(t,'SUBTRACT',x,grenze),.002)
    loch=mathe(t,'MULTIPLY',mathe(t,'LESS_THAN',mathe(t,'ABSOLUTE',mathe(t,'ADD',mathe(t,'SUBTRACT',z,1.765),v)),.012),mathe(t,'LESS_THAN',mathe(t,'ABSOLUTE',mathe(t,'ADD',mathe(t,'ADD',x,.042),v)),.010))
    f=mathe(t,'MULTIPLY',f,mathe(t,'SUBTRACT',1,loch));t.links.new(misch(t,f,'#f8e3d3','#e23a4c'),e.inputs[0])
hautmat()
def anzugmat(m,c,sc_,w=.010):
    t,e=knoten(m);r=rest(t);n=t.nodes.new('ShaderNodeTexVoronoi');n.feature='DISTANCE_TO_EDGE';n.inputs['Scale'].default_value=sc_;n.inputs['Randomness'].default_value=.75
    mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.3,1,.62);t.links.new(r,mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs['Vector'])
    f=mathe(t,'LESS_THAN',n.outputs['Distance'],w);t.links.new(misch(t,f,c,'#0c1228'),e.inputs[0])
anzugmat(NAVY,'#25335c',9);anzugmat(NAVY2,'#1a2446',11)
BF=[f for g,f in FS if g=='body'];GW={}
for b,l in W.items():
    for i,w in l:
        if w>GW.get(i,(0,0))[0]:GW[i]=(w,b)
dom=lambda f:max(((GW.get(i,(0,'Root'))) for i in f))[1]
mitte=lambda f:CO[f].mean(0)
body=netz('body',BF,HAUT,W,R)
for m in(NAVY,NAVY2):body.data.materials.append(m)
for p,f in zip(body.data.polygons,BF):
    b=dom(f);z=mitte(f)[2]
    if b=='head' or (b=='neck_01' and z>1.69):p.material_index=0
    elif b.startswith(('hand','index','ring','pinky','thumb')):p.material_index=0
    elif b.startswith('calf') and z<.44 or b.startswith(('foot','ball')):p.material_index=2
    else:p.material_index=1
# ---- Pose
def dreh(bone,ax,ay,az):
    bpy.context.view_layer.update();p=R.pose.bones[bone];q=p.matrix.copy();h=q.to_translation()
    p.matrix=M.Translation(h)@Euler([math.radians(a) for a in(ax,ay,az)]).to_matrix().to_4x4()@M.Translation(-h)@q;bpy.context.view_layer.update()
for a in [('pelvis',0,0,0),('spine_01',5,0,0),('spine_02',5,0,0),('spine_03',6,2,0),('neck_01',6,0,0),('head',*KOPF),
  ('clavicle_l',0,3,0),('clavicle_r',0,-3,0),('upperarm_l',0,27,0),('upperarm_r',0,-27,0),('lowerarm_l',30,14,0),('lowerarm_r',24,-14,0),
  ('hand_l',12,6,-20),('hand_r',10,-6,20),('thigh_l',-3,1,8),('thigh_r',2,-1,-8),('calf_l',4,0,0)]+[(f'{f}_0{i}_{s}',(8 if i<3 else 4),(1 if s=='l' else -1)*g,0) for s in 'lr' for f,g in(('index',10),('middle',14),('ring',18),('pinky',20)) for i in(1,2,3)]:dreh(*a)
DG=bpy.context.evaluated_depsgraph_get()
def posiert(o):
    e=o.evaluated_get(DG);me=e.to_mesh();v=[q.co.copy() for q in me.vertices];e.to_mesh_clear();return v
class Haft:
    """Punkt der Ruhelage auf die posierte Oberflaeche uebertragen"""
    def __init__(s,o):
        s.v=[q.co.copy() for q in o.data.vertices];s.f=[list(p.vertices) for p in o.data.polygons];s.t=[(f[0],f[i],f[i+1]) for f in s.f for i in range(1,len(f)-1)]
        s.b=BVHTree.FromPolygons(s.v,s.t);s.p=posiert(o)
    def __call__(s,p,off=.003,ray=None):
        if ray:h=s.b.ray_cast(V(p),V(ray));
        if not ray or h[0] is None:h=s.b.find_nearest(V(p))
        a,b,c=s.t[h[2]]
        from mathutils.geometry import barycentric_transform as bt
        q=bt(h[0],s.v[a],s.v[b],s.v[c],s.p[a],s.p[b],s.p[c]);n=(s.p[b]-s.p[a]).cross(s.p[c]-s.p[a]).normalized();return q+n*off,n
def roh(n,vs,fs,m,smooth=False):
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.materials.append(m);o=bpy.data.objects.new(n,me);col.objects.link(o)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def band(h,pts,w,m,off=.003,ray=None,spitz=False,n=8):
    P=[V(p) for p in pts];q=[]
    for a,b in zip(P,P[1:]):q+=[a.lerp(b,i/n) for i in range(n)]
    q.append(P[-1]);r=[h(p,off,ray) for p in q];vs=[]
    for i,(p,nn) in enumerate(r):
        d=(r[min(i+1,len(r)-1)][0]-r[max(i-1,0)][0]).normalized();s=d.cross(nn).normalized();t=i/(len(r)-1);k=w/2*((1-t)**.8 if spitz else 1);vs+=[p+s*k,p-s*k]
    return roh('band',vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(r)-1)],m)
def feld(h,ecken,m,off=.005,ray=(0,1,0),n=8):
    a,b,c,d=[V(e) for e in ecken];vs=[h((a.lerp(b,i/n)).lerp(d.lerp(c,i/n),j/n),off,ray)[0] for j in range(n+1) for i in range(n+1)]
    return roh('feld',vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],m,True)
def starr(o,bone):
    b=R.pose.bones[bone];o.data.transform(b.matrix@b.bone.matrix_local.inverted());return o
HB=Haft(body)
# ---- Augen
def augmat(c):
    m=farbe('auge','#ffffff');t,e=knoten(m);d=t.nodes.new('ShaderNodeVectorMath');d.operation='DISTANCE';t.links.new(rest(t),d.inputs[0]);d.inputs[1].default_value=c;k=d.outputs['Value']
    f=misch(t,mathe(t,'LESS_THAN',k,.0098),'#f4f4f4','#16351a');f=misch(t,mathe(t,'LESS_THAN',k,.0086),f,'#7fe23a');f=misch(t,mathe(t,'LESS_THAN',k,.0036),f,'#0a0f0a')
    t.links.new(f,e.inputs[0]);return m
BLICK=(0,-1,float(os.environ.get('BLICK','.28')))
for s in 'lr':
    ix=sorted(GV[f'helper-{s}-eye']);c=CO[ix].mean(0);r=(CO[ix].max(0)-CO[ix].min(0)).max()/2;p=V(c)+V(BLICK).normalized()*r
    netz('auge'+s,[f for g,f in FS if g==f'helper-{s}-eye'],augmat(p),W,R)
    F=[f for g,f in FS if g.startswith(f'helper-{s}-eyelashes') and mitte(f)[2]>c[2]+.002]
    if F:netz('wimper',F,SCHW,W,R)
for s in(1,-1):
    band(HB,[(s*.060,-.13,1.849),(s*.040,-.15,1.852),(s*.014,-.16,1.836)],.0075,SCHW,.003,(0,1,0) if False else None)
# ---- Schuhe, Schienbeinschuetzer
for s in 'lr':
    ix=[i for i in GV['body'] if GW.get(i,(0,''))[1] in('foot_'+s,'ball_'+s) or (GW.get(i,(0,''))[1]=='calf_'+s and CO[i,2]<.13)]
    b=bmesh.new();c=CO[ix].mean(0)
    for i in ix:
        p=(CO[i]-c)*np.array([1.22,1.14,1.2])+c;p[2]=max(p[2],-.012);b.verts.new(p)
    h=bmesh.ops.convex_hull(b,input=b.verts);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');bmesh.ops.dissolve_limit(b,angle_limit=.16,verts=b.verts,edges=b.edges)
    me=bpy.data.meshes.new('schuh');b.to_mesh(me);me.materials.append(NAVY2);NAVY2_=farbe('schuh','#161f3d');me.materials[0]=NAVY2_;o=bpy.data.objects.new('schuh',me);col.objects.link(o);starr(o,'foot_'+s)
    k=1 if s=='l' else -1;B=R.data.bones['calf_'+s];xx=lambda z:B.head_local.x+(B.tail_local.x-B.head_local.x)*(B.head_local.z-z)/(B.head_local.z-B.tail_local.z)
    for z in(.345,.305,):band(HB,[(xx(z)-.045,-.2,z+.022),(xx(z),-.2,z-.008),(xx(z)+.045,-.2,z+.022)],.013,ROT,.004,(0,1,0))
    z=.44;x=xx(z);band(HB,[(x+.09*math.sin(a/12*2*pi),-.02-.09*math.cos(a/12*2*pi),z) for a in range(13)],.012,SCHW,.004,None,False,3)
    band(HB,[(k*.10,-.3,.95),(k*.115,-.3,.90)],.010,ROT,.004,(0,1,0))
for p in(((.035,1.40),(.05,1.37)),((-.045,1.24),(-.02,1.24)),((-.02,1.12),(.02,1.12)),((.03,1.30),(.04,1.27))):band(HB,[(p[0][0],-.4,p[0][1]),(p[1][0],-.4,p[1][1])],.009,ROT,.004,(0,1,0))
band(HB,[(0,-.4,1.60),(.004,-.4,1.3),(0,-.4,1.06)],.004,SCHW,.003,(0,1,0))
nk=[(.07*math.sin(a/16*2*pi),-.03-.075*math.cos(a/16*2*pi),1.685-.012*math.cos(a/16*2*pi)) for a in range(17)];band(HB,nk,.007,ROT,.004,None,False,3)
# ---- Jacke
def jacke():
    ok=lambda f:(dom(f).startswith(('spine','clavicle','upperarm','lowerarm','pelvis','thigh')) or (dom(f)=='neck_01' and mitte(f)[2]<1.62)) and mitte(f)[2]>.99
    F=[f for f in BF if ok(f)];o=netz('jacke',F,BLAU,W,R);me=o.data;me.materials.append(WEISS);me.materials.append(BLAU2)
    b=bmesh.new();b.from_mesh(me);dl=b.verts.layers.deform.active;rl=b.verts.layers.float_vector['rest']
    b.normal_update();nn={v:v.normal.copy() for v in b.verts}
    arm=lambda v:abs(v.co.x)>.235 or (abs(v.co.x)>.21 and v.co.z<1.5)
    AN={v:arm(v) for v in b.verts}
    for v in b.verts:v.co+=nn[v]*(.015 if not AN[v] else .013)
    for _ in range(5):bmesh.ops.smooth_vert(b,verts=[v for v in b.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    for v in b.verts:
        v.co+=v.normal*(.009 if not AN[v] else .006);x,y,z=v.co
        if not AN[v]:
            k=min(1,max(0,(1.36-z)/.2));a=max(abs(x)/.215,abs(y+.0)/.165,1e-3);   # unten kastig
            v.co.x=x*(1+.10*k);v.co.y=y*(1+.10*k)
        if abs(x)>.13 and z>1.50:
            q=min(1,(abs(x)-.13)/.09);v.co.z+=.026*q*(1 if z>1.54 else .3);v.co.x+=math.copysign(.002*q,x)
    # vorne aufschneiden, Saum begradigen
    g=lambda:list(b.verts)+list(b.edges)+list(b.faces)
    vorn=lambda:[f for f in b.faces if f.calc_center_median().y<-.02 and abs(f.calc_center_median().x)<.2]
    for x0,kip in((.075,.10),(.102,.10)):
        for s in(1,-1):
            fs=vorn();ge=list({v for f in fs for v in f.verts})+list({e for f in fs for e in f.edges})+fs;bmesh.ops.bisect_plane(b,geom=ge,plane_co=(s*x0,0,1.3),plane_no=V((s,0,kip)).normalized())
    bmesh.ops.bisect_plane(b,geom=g(),plane_co=(0,0,1.025),plane_no=(0,0,-1),clear_outer=True)
    fr=lambda c,x0:abs(c.x)+.10*(c.z-1.3)<x0 and c.y<-.02
    bmesh.ops.delete(b,geom=[f for f in b.faces if fr(f.calc_center_median(),.075)],context='FACES')
    # Saum nach unten ziehen
    def saum(dz,k,mi):
        ed=[e for e in b.edges if e.is_boundary and all(v.co.z<zu+.002 for v in e.verts)];r=bmesh.ops.extrude_edge_only(b,edges=ed)
        for v in r['geom']:
            if isinstance(v,bmesh.types.BMVert):v.co=V((v.co.x*k,v.co.y*k,zu-dz))
        for f in r['geom']:
            if isinstance(f,bmesh.types.BMFace):f.material_index=mi;f.smooth=True
    zu=1.025
    for dz,k,mi in((.045,1.02,0),(.045,1.02,0),(.022,1.01,1)):saum(dz,k,mi);zu-=dz
    for f in b.faces:
        c=f.calc_center_median()
        if fr(c,.102):f.material_index=1
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
    # Falten
    b.normal_update()
    for v in b.verts:
        c=v.co;a=AN.get(v,abs(c.x)>.25)
        if a:
            q=noise.noise(V((c.x*7,c.y*7,c.z*24+c.x*9)));q2=noise.noise(V((c.x*5+7,c.y*9,c.z*13)));d=(.5-abs(q))*.034+(.4-abs(q2))*.018-.012;p_=min(1,max(0,(1.30-c.z)/.12));d+=.007*p_
        else:
            q=noise.noise(V((c.x*8+3,c.y*8,c.z*9+abs(c.x)*10)));d=(.45-abs(q))*.026-.006
            if c.y<-.02 and abs(c.x)<.12:d*=.3
        v.co+=v.normal*d
    b.to_mesh(me);b.free();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    bpy.context.view_layer.update();return o
JA=jacke();DG=bpy.context.evaluated_depsgraph_get();HJ=Haft(JA)
q=JA.modifiers.new('s','SUBSURF');q.render_levels=1;q=JA.modifiers.new('d','SOLIDIFY');q.thickness=.007;q.offset=-1
feld(HJ,[(.100,-.5,1.50),(.178,-.5,1.51),(.170,-.5,1.375),(.098,-.5,1.365)],GRAU)
for z in(1.47,1.435,1.40):band(HJ,[(.102,-.5,z),(.168,-.5,z+.018)],.0035,SCHW,.009,(0,1,0))
band(HJ,[(.100,-.5,1.345),(.158,-.5,1.35)],.008,PINK,.007,(0,1,0))
def tasche(s,x0,x1,z0,z1):
    e=[(s*x0,-.5,z1),(s*x1,-.5,z1),(s*x1,-.5,z0),(s*x0,-.5,z0)];feld(HJ,e,BLAU2,.007)
    band(HJ,e+[e[0]],.0035,SCHW,.010,(0,1,0));z=z1-(z1-z0)*.28;band(HJ,[(s*x0,-.5,z),(s*x1,-.5,z)],.0035,SCHW,.010,(0,1,0))
    m=(x0+x1)/2;feld(HJ,[(s*(m-.002),-.5,z1),(s*x1*.995,-.5,z1),(s*x1*.99,-.5,z-.012),(s*(m+.004),-.5,z-.012)],WEISS,.012)
tasche(1,.112,.166,1.12,1.25);tasche(-1,.112,.166,1.12,1.25);tasche(-1,.106,.168,1.385,1.49)
FALT=farbe('falt','#2456b4')
for s_ in(1,-1):
    A0,A1,A2=[V(R.data.bones[n+('_l' if s_>0 else '_r')].head_local) for n in('upperarm','lowerarm','hand')]
    for t0,dt,w in((.35,.16,.016),(.62,.12,.02),(.80,-.14,.022),(.95,.10,.02),(1.08,-.12,.018),(1.25,.14,.018),(1.5,.12,.016),(1.72,-.1,.016)):
        g=lambda t:A0.lerp(A1,t) if t<1 else A1.lerp(A2,t-1)
        for seite in(0,1):
            p=g(t0+seite*.09);q=g(t0+seite*.09+dt);a=V((s_*(.07 if seite else -.05),-.09,.05 if seite else -.03));band(HJ,[p+a,p.lerp(q,.5)+V((0,-.10,0)),q+V((s_*(-.03 if seite else .05),-.09,0))],w,FALT,.006,None,True,5)
    for a,b,w in(((.18,1.36),(.115,1.33),.014),((.175,1.31),(.12,1.30),.012),((.165,1.085),(.115,1.06),.014),((.20,1.53),(.13,1.55),.014)):band(HJ,[(s_*a[0],-.4,a[1]),(s_*b[0],-.4,b[1])],w,FALT,.006,(0,1,0),True,6)
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('jacke') or o.data.materials[0]==FALT):o['oid']=.013
# Kragen
def kragen():
    n=36;vs=[];fs=[]
    for i in range(n+1):
        a=math.radians(28+304*i/n);f=math.cos(a);sp=max(0,(f-.35)/.53)**1.3
        for r,z,dy in((.074,1.615-.03*sp,0),(.082,1.690-.028*sp,0),(.088,1.692-.028*sp,0),(.128+.035*sp,1.618-.060*sp,-.012*sp)):vs.append((r*math.sin(a),-.018-r*math.cos(a)*1.02+dy,z))
    for i in range(n):
        for j in range(3):fs.append((i*4+j,i*4+j+1,i*4+j+5,i*4+j+4))
    o=roh('kragen',vs,fs,WEISS,True);q=o.modifiers.new('d','SOLIDIFY');q.thickness=.006;return starr(o,'spine_03')
kragen()
# ---- Haare
cap=[f for f in BF if dom(f)=='head' and (lambda c:c[2]>1.915 or (c[1]>-.055 and c[2]>1.845) or (c[1]>-.005 and c[2]>1.775))(mitte(f)) and not any(i in GV.get('x',()) for i in f)]
hc=netz('kappe',cap,HAAR,W,R);hc.data.transform(M.Translation((0,-.045,1.84))@M.Scale(1.07,4)@M.Translation((0,.045,-1.84)))
Hc=V((0,-.040,1.845));HR=V((.080,.102,.104))
def zacke(pts,w,d=.4,m=None,n=9):
    P=[V(p) for p in pts];
    def bez(t):
        q=P
        while len(q)>1:q=[a.lerp(b,t) for a,b in zip(q,q[1:])]
        return q[0]
    vs=[];c=[bez(i/n) for i in range(n+1)]
    for i,p in enumerate(c[:-1]):
        t=i/n;tg=(c[min(i+1,n)]-c[max(i-1,0)]).normalized();aus=(p-Hc);aus-=tg*aus.dot(tg);aus.normalize();s=tg.cross(aus);k=w*(.55+1.1*t if t<.4 else (1-t)/.6*.99+.0);k=max(k,.0004)
        vs+=[p+s*k,p+aus*k*d,p-s*k,p-aus*k*d*.6]
    vs.append(c[-1]);e=len(vs)-1;fs=[]
    for i in range(n-1):
        for j in range(4):fs.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
    for j in range(4):fs.append(((n-1)*4+j,(n-1)*4+(j+1)%4,e))
    return starr(roh('zacke',vs,fs,m or random.choice((HAAR,HAAR,HAAR,HAAR2))),'head')
def pk(az,el,k=1.0):  # az 0 = vorn, 90 = links(+x)
    a,e=math.radians(az),math.radians(el);return Hc+V((HR.x*math.sin(a)*math.cos(e),-HR.y*math.cos(a)*math.cos(e),HR.z*math.sin(e)))*k
SCH=V((.004,-.105,1.952))
# Pony vom Scheitel, beide Seiten
for s in(1,-1):
    for (mx,my,mz),(ex,ey,ez),w in(((.030,-.180,1.945),(.020,-.180,1.838),.017),((.045,-.178,1.950),(.047,-.182,1.812),.019),((.066,-.160,1.950),(.070,-.165,1.775),.020),((.086,-.130,1.945),(.086,-.140,1.735),.021),((.098,-.090,1.935),(.092,-.105,1.715),.022)):
        e=V((s*ex+random.uniform(-.004,.004),ey,ez+random.uniform(-.012,.012)*1));zacke([SCH+V((s*.004,random.uniform(-.005,.03),0)),(s*mx,my,mz+.03),(s*(mx+.010),my-.004,(mz+ez)/2+.02),e],w)
# Oberkopf: Straehnen fliessen vom Wirbel nach unten und stehen erst am Ende ab
def el_(el,k):return el
for ring,(el0,el1,L_,n,w,auf) in enumerate(((78,30,.050,11,.026,.15),(60,8,.055,15,.027,-.15),(40,-14,.055,16,.026,-.45),(18,-34,.050,15,.024,-.9))):
    for i in range(n):
        az=360*i/n+random.uniform(-7,7)+ring*12;v=((az+180)%360)-180
        if abs(v)<(52 if ring<2 else 78):continue
        ra=math.radians(az+random.uniform(-14,14));r=V((math.sin(ra),-math.cos(ra),0));l=L_*random.uniform(.6,1.7)
        e=pk(az,el1,1.12);zacke([pk(az,el0,.97),pk(az,(el0*2+el1)/3,1.20),pk(az,(el0+2*el1)/3,1.26),e+r*l*.25,e+r*l+V((0,0,l*(auf+random.uniform(-.35,.45))))],w*random.uniform(.85,1.2),.5)
for az,e0,l in((-60,58,.06),(-35,66,.05),(48,60,.065),(85,58,.06),(-95,56,.07),(130,60,.06),(-140,62,.06),(175,60,.06),(20,70,.045)):
    ra=math.radians(az);d=V((math.sin(ra),-math.cos(ra),0));zacke([pk(az,e0+10,.95),pk(az,e0+4,1.15),pk(az,e0-10,1.24),pk(az,e0-18,1.22)+d*l*.6+V((0,0,l*.75))],.024,.5)
# Hoergeraet rechts
b=bmesh.new();bmesh.ops.create_cube(b,size=1);me=bpy.data.meshes.new('hg');b.to_mesh(me);me.transform(M.Translation((-.080,-.030,1.815))@Euler((.2,0,.15)).to_matrix().to_4x4()@M.Diagonal((.018,.030,.052,1)));me.materials.append(farbe('hg','#3a4054'));o=bpy.data.objects.new('hg',me);col.objects.link(o);o.modifiers.new('b','BEVEL').width=.004;starr(o,'head')
s_=body.modifiers.new('s','SUBSURF');s_.render_levels=1
