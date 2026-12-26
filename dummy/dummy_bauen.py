"""Baut den Test-Dummy: Modell, Skelett, Test-Animationen.

    pip install bpy numpy
    python dummy_bauen.py   -> dummy.blend, dummy.glb

Masse in Metern, Blick nach -Y, Z oben, links am Koerper = +X.
"""
import math, os
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

HIER = os.path.dirname(os.path.abspath(__file__))
FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True)
szene = bpy.context.scene
szene.render.fps = FPS

# ---------------------------------------------------------------- Material
MATS = {}
def material(name, rgb, rau, metall=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rau
    b.inputs['Metallic'].default_value = metall
    m.diffuse_color = (*rgb, 1)
    MATS[name] = len(MATS)
    return m
MATLISTE = [
    material('Schale', (0.72, 0.68, 0.60), 0.48),
    material('Gelenk', (0.035, 0.038, 0.045), 0.55),
    material('Marker_Gelb', (0.95, 0.55, 0.02), 0.45),
    material('Marker_Schwarz', (0.012, 0.012, 0.014), 0.5),
    material('Links_Blau', (0.03, 0.20, 0.62), 0.45),
    material('Rechts_Rot', (0.62, 0.045, 0.03), 0.45),
]

# ---------------------------------------------------------------- Netz
V, F, FM, W = [], [], [], []     # Punkte, Flaechen, Material je Flaeche, Gewichte je Punkt

def add(verts, faces, mats, bone):
    o = len(V)
    V.extend(Vector(v) for v in verts)
    F.extend([tuple(i + o for i in f) for f in faces])
    FM.extend(mats)
    W.extend([bone(v) if callable(bone) else {bone: 1.0} for v in verts])

def loft(ringe, achse, segs=32, unter=5, kappe=(0.5, 0.5), form=None, band=None, mat='Schale'):
    """Schale aus Querschnitten (t, a, b, ra, rb, n): t laeuft auf der Achse,
    a/b = Mitte, ra/rb = Radien, n = 2 rund ... 4 kantig."""
    R = np.array(ringe, float)
    t = R[:, 0]
    s = np.arange(len(R))
    fein = np.linspace(0, len(R) - 1, (len(R) - 1) * unter + 1)
    d = np.gradient(R, axis=0)
    out = []
    for u in fein:
        i = min(int(u), len(R) - 2); x = u - i
        h = (2*x**3-3*x**2+1, x**3-2*x**2+x, -2*x**3+3*x**2, x**3-x**2)
        out.append(h[0]*R[i] + h[1]*d[i] + h[2]*R[i+1] + h[3]*d[i+1])
    out = np.array(out)
    def dom(r, richtung, k):
        tiefe = min(r[3], r[4]) * k
        res = []
        for w in np.linspace(0, math.pi/2, 7)[1:-1]:
            q = r.copy(); q[0] += richtung*tiefe*math.sin(w)
            q[3] *= math.cos(w); q[4] *= math.cos(w); res.append(q)
        pol = r.copy(); pol[0] += richtung*tiefe
        return res, pol
    vz = 1 if t[-1] > t[0] else -1
    a0, p0 = dom(out[0], -vz, kappe[0]); a1, p1 = dom(out[-1], vz, kappe[1])
    alle = a0[::-1] + list(out) + a1
    def pt(tt, a, b):
        return {'Z': (a, b, tt), 'X': (tt, a, b), 'Y': (a, tt, b)}[achse]
    vs = []
    for r in alle:
        for j in range(segs):
            w = 2*math.pi*j/segs; c, si = math.cos(w), math.sin(w); e = 2/r[5]
            vs.append(pt(r[0], r[1] + r[3]*math.copysign(abs(c)**e, c),
                               r[2] + r[4]*math.copysign(abs(si)**e, si)))
    fs, ms = [], []
    for i in range(len(alle)-1):
        tm = (alle[i][0] + alle[i+1][0]) / 2
        m = band[2] if band and band[0] <= tm <= band[1] else mat
        for j in range(segs):
            k = (j+1) % segs
            fs.append((i*segs+j, i*segs+k, (i+1)*segs+k, (i+1)*segs+j)); ms.append(MATS[m])
    n = len(vs); vs += [pt(p0[0], p0[1], p0[2]), pt(p1[0], p1[1], p1[2])]
    L = (len(alle)-1)*segs
    for j in range(segs):
        k = (j+1) % segs
        fs += [(n, k, j), (n+1, L+j, L+k)]; ms += [MATS[mat]]*2
    vs = [Vector(v) for v in vs]
    if form: vs = [form(v) for v in vs]
    return vs, fs, ms

def kugel(c, r, mat='Gelenk', segs=24, ringe=14):
    vs = [Vector((0, 0, 1))]
    for i in range(1, ringe):
        p = math.pi*i/ringe
        vs += [Vector((math.sin(p)*math.cos(2*math.pi*j/segs), math.sin(p)*math.sin(2*math.pi*j/segs), math.cos(p))) for j in range(segs)]
    vs.append(Vector((0, 0, -1)))
    fs = [(0, 1+j, 1+(j+1) % segs) for j in range(segs)]
    for i in range(ringe-2):
        for j in range(segs):
            a, b = 1+i*segs, 1+(i+1)*segs; k = (j+1) % segs
            fs.append((a+j, b+j, b+k, a+k))
    e = len(vs)-1; a = 1+(ringe-2)*segs
    fs += [(e, a+(j+1) % segs, a+j) for j in range(segs)]
    c = Vector(c)
    return [c + v*r for v in vs], fs, [MATS[mat]]*len(fs)

def kapsel(p, q, r0, r1):
    p, q = Vector(p), Vector(q); L = (q-p).length
    vs, fs, ms = loft([(0, 0, 0, r0, r0, 2), (L/2, 0, 0, (r0+r1)/2, (r0+r1)/2, 2), (L, 0, 0, r1, r1, 2)],
                      'Z', segs=14, unter=2, kappe=(.9, .9))
    M = Vector((0, 0, 1)).rotation_difference(q-p).to_matrix()
    return [p + M @ v for v in vs], fs, ms

def marker(teil, mitte, richtung, r, bone):
    """Crashtest-Zielscheibe, auf die Schale projiziert."""
    vs0, fs0, _ = teil
    baum = BVHTree.FromPolygons(vs0, fs0)
    d = Vector(richtung).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix()
    RN, SN = 6, 48
    def pro(x, y):
        o = Vector(mitte) + q @ Vector((x, y, 0))
        hit, nor, _, _ = baum.ray_cast(o + d*0.5, -d)
        if hit is None: raise RuntimeError('Marker trifft die Schale nicht')
        return hit + d*0.0016
    vs = [pro(0, 0)] + [pro(r*i/RN*math.cos(2*math.pi*j/SN), r*i/RN*math.sin(2*math.pi*j/SN))
                        for i in range(1, RN+1) for j in range(SN)]
    def m(i, j):
        if i == RN-1: return MATS['Marker_Schwarz']
        return MATS['Marker_Gelb'] if (j*4//SN) % 2 else MATS['Marker_Schwarz']
    fs, ms = [], []
    for j in range(SN):
        k = (j+1) % SN
        fs.append((0, 1+j, 1+k)); ms.append(m(0, j))
        for i in range(1, RN):
            a, b = 1+(i-1)*SN, 1+i*SN
            fs.append((a+j, b+j, b+k, a+k)); ms.append(m(i, j))
    add(vs, fs, ms, bone)

def seite(teil, bone, s):
    vs, fs, ms = teil
    if s < 0:
        vs = [Vector((-v.x, v.y, v.z)) for v in vs]
        fs = [f[::-1] for f in fs]
        ms = [MATS['Rechts_Rot'] if m == MATS['Links_Blau'] else m for m in ms]
    t = (vs, fs, ms)
    add(*t, bone + ('.L' if s > 0 else '.R'))
    return t

g = lambda x, s: math.exp(-(x/s)**2)

# Kopf: glatte Maske mit Augenmulden, Nase, Kinn
def gesicht(v):
    v = v.copy()
    if v.y < 0:
        k = min(1, -v.y/0.05)
        z = v.z
        v.y -= k*0.016*g(v.x, .011)*g(z-1.660, .021)*(1.15 if z < 1.66 else 1)
        v.y -= k*0.006*g(v.x, .010)*g(z-1.690, .022)
        v.y += k*0.012*(g(v.x-.031, .021)+g(v.x+.031, .021))*g(z-1.689, .016)
        v.y -= k*0.004*g(v.x, .05)*g(z-1.718, .012)
        v.y += k*0.004*g(v.x, .026)*g(z-1.618, .006)
    return v
kopf = loft([(1.578, 0, -.050, .030, .030, 2.2), (1.592, 0, -.040, .044, .050, 2.2), (1.625, 0, -.022, .059, .074, 2.2),
             (1.665, 0, -.006, .070, .091, 2.15), (1.705, 0, .001, .0765, .099, 2.1), (1.745, 0, .004, .073, .094, 2.05),
             (1.770, 0, .005, .0605, .078, 2), (1.787, 0, .005, .043, .055, 2), (1.796, 0, .005, .023, .030, 2)],
            'Z', segs=80, unter=8, kappe=(.35, .17), form=gesicht)
add(*kopf, 'Head')
marker(kopf, (0, .01, 1.725), (1, 0, 0), .025, 'Head')
marker(kopf, (0, .01, 1.725), (-1, 0, 0), .025, 'Head')

# Hals mit Rippen
def rippen(z0, teilung, h, cy=0):
    def f(v):
        k = 1 + h*math.cos(2*math.pi*(v.z-z0)/teilung)
        return Vector((v.x*k, cy+(v.y-cy)*k, v.z))
    return f
def misch(stufen):
    def f(v):
        for (z0, b0), (z1, b1) in zip(stufen, stufen[1:]):
            if v.z <= z1:
                x = max(0, min(1, (v.z-z0)/(z1-z0))); x = x*x*(3-2*x)
                return {b0: 1.0} if b0 == b1 else {b0: 1-x, b1: x}
        return {stufen[-1][1]: 1.0}
    return f
add(*loft([(1.46, 0, .012, .049, .049, 2), (1.53, 0, .008, .046, .047, 2), (1.61, 0, .004, .045, .046, 2)], 'Z', unter=20,
          form=rippen(1.46, .022, .045, .008), mat='Gelenk'), misch([(1.47, 'Chest'), (1.50, 'Neck'), (1.555, 'Neck'), (1.595, 'Head')]))

# Brustkorb
def brust(v):
    v = v.copy()
    if v.y < 0:
        v.y -= .013*(g(v.x-.070, .055)+g(v.x+.070, .055))*g(v.z-1.375, .045)
    else:
        v.y -= .010*g(v.x, .020)*g(v.z-1.33, .12)
    return v
torso = loft([(1.195, 0, .002, .112, .080, 2.4), (1.225, 0, .002, .124, .090, 2.4), (1.29, 0, .003, .142, .102, 2.4), (1.35, 0, .003, .156, .106, 2.4),
              (1.41, 0, .004, .158, .100, 2.4), (1.445, 0, .006, .138, .085, 2.3), (1.472, 0, .009, .100, .069, 2.1), (1.498, 0, .010, .064, .058, 2)],
             'Z', segs=72, unter=8, kappe=(.25, .15), form=brust)
add(*torso, 'Chest')
marker(torso, (0, 0, 1.305), (0, -1, 0), .042, 'Chest')
marker(torso, (0, 0, 1.36), (0, 1, 0), .042, 'Chest')

# Bauch (biegsam) und Becken
add(*loft([(.985, 0, 0, .118, .082, 2.3), (1.07, 0, 0, .105, .076, 2.3), (1.14, 0, 0, .104, .075, 2.3), (1.235, 0, .002, .112, .080, 2.3)],
          'Z', segs=48, unter=20, form=rippen(.985, .032, .028), mat='Gelenk'),
    misch([(1.0, 'Hips'), (1.09, 'Spine'), (1.12, 'Spine'), (1.205, 'Chest')]))
becken = loft([(.868, 0, 0, .040, .055, 2.2), (.895, 0, .002, .072, .076, 2.3), (.935, 0, .005, .118, .092, 2.4), (.975, 0, .005, .139, .096, 2.4),
               (1.015, 0, .003, .137, .090, 2.4), (1.045, 0, .001, .126, .083, 2.4)], 'Z', segs=64, unter=6, kappe=(.5, .2))
add(*becken, 'Hips')

# Gelenkpunkte (linke Seite)
SCHULTER, ELLE, HAND = Vector((.198, 0, 1.418)), Vector((.470, 0, 1.418)), Vector((.725, 0, 1.418))
HUEFTE, KNIE, KNOECHEL = Vector((.094, 0, .925)), Vector((.094, 0, .500)), Vector((.094, 0, .085))
BALLEN = Vector((.094, -.118, .022))
FERSE_Y, BALLEN_Y = .062, -.118
z = SCHULTER.z
FINGER = {}
for n, y, x0, l in (('Index', -.0315, .826, (.040, .025, .021)), ('Middle', -.0105, .830, (.044, .028, .022)),
                    ('Ring', .0105, .827, (.041, .026, .021)), ('Pinky', .0310, .820, (.032, .020, .018))):
    p = [Vector((x0, y, z))]
    for q in l: p.append(p[-1] + Vector((q, 0, 0)))
    FINGER[n] = p
d = Vector((.66, -.73, -.18)).normalized(); p = [Vector((.752, -.028, z-.004))]
for q in (.040, .032, .026): p.append(p[-1] + d*q)
FINGER['Thumb'] = p

for s in (1, -1):
    seite(kugel(SCHULTER, .049), 'UpperArm', s)
    oa = seite(loft([(.226, 0, z, .045, .047, 2.1), (.265, 0, z, .0475, .050, 2.1), (.33, 0, z, .044, .045, 2.1), (.40, 0, z, .038, .038, 2), (.438, 0, z, .036, .035, 2)],
              'X', unter=8, kappe=(.55, .4), band=(.383, .407, 'Links_Blau')), 'UpperArm', s)
    seite(kugel(ELLE, .0345), 'LowerArm', s)
    seite(loft([(.500, 0, z, .036, .035, 2.1), (.55, 0, z, .040, .038, 2.1), (.62, 0, z, .034, .031, 2.1), (.698, 0, z, .027, .023, 2.2)],
              'X', unter=8, kappe=(.4, .4), band=(.655, .680, 'Links_Blau')), 'LowerArm', s)
    seite(kugel(HAND, .0225), 'Hand', s)
    seite(loft([(.745, 0, z, .026, .0155, 2.6), (.775, 0, z, .037, .0175, 2.8), (.808, .0, z, .041, .0155, 3)],
              'X', unter=5, kappe=(.5, .6)), 'Hand', s)
    for n, p in FINGER.items():
        r = .0112 if n == 'Thumb' else (.0082 if n == 'Pinky' else .0095)
        for i in range(3):
            u = (p[i+1]-p[i]).normalized(); r0, r1 = r*(1-.07*i), r*(1-.07*(i+1))
            seite(kugel(p[i], r0*.98, segs=12, ringe=8), f'{n}{i+1}', s)
            seite(kapsel(p[i]+u*r*.85, p[i+1]-u*r*(.75 if i < 2 else .4), r0, r1), f'{n}{i+1}', s)
    x = HUEFTE.x
    seite(kugel(HUEFTE, .066), 'UpperLeg', s)
    seite(loft([(.880, x+.002, 0, .070, .078, 2.1), (.83, x+.002, -.001, .076, .083, 2.1), (.73, x, -.003, .068, .074, 2.1), (.62, x, -.002, .054, .058, 2.1), (.545, x, 0, .049, .050, 2.1)],
               'Z', segs=40, unter=8, kappe=(.55, .35), band=(.605, .638, 'Links_Blau')), 'UpperLeg', s)
    seite(kugel(KNIE, .0455), 'LowerLeg', s)
    seite(loft([(.462, x, .000, .045, .047, 2.1), (.40, x, .010, .049, .054, 2.1), (.33, x, .010, .046, .050, 2.1), (.21, x, .003, .034, .036, 2.1), (.128, x, 0, .032, .034, 2.1)],
               'Z', segs=40, unter=8, kappe=(.4, .35), band=(.185, .213, 'Links_Blau')), 'LowerLeg', s)
    seite(kugel(KNOECHEL, .034), 'Foot', s)
    # Schuhform: Sohle bleibt exakt auf z = 0
    def sohle(v): return Vector((v.x, v.y, max(0.0, v.z)))
    seite(loft([(.050, x, .033, .029, .034, 2.8), (.02, x, .038, .034, .040, 2.8), (-.03, x, .036, .036, .038, 2.8), (-.075, x+.002, .029, .042, .031, 2.8), (-.112, x+.003, .023, .046, .025, 2.8)],
               'Y', segs=40, unter=5, kappe=(.5, .25), form=sohle), 'Foot', s)
    seite(loft([(-.130, x+.003, .021, .046, .0225, 2.8), (-.158, x+.002, .019, .043, .020, 2.7), (-.182, x, .017, .034, .0175, 2.5)],
               'Y', segs=40, unter=5, kappe=(.3, .8), form=sohle), 'Toes', s)

me = bpy.data.meshes.new('Dummy')
me.from_pydata(V, [], F)
for m in MATLISTE: me.materials.append(m)
me.polygons.foreach_set('material_index', FM)
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces: f.smooth = True
bm.to_mesh(me); bm.free()
# Markerscheiben sind offen: Normalen nach aussen erzwingen
ob = bpy.data.objects.new('Dummy', me); szene.collection.objects.link(ob)
fl = [p.index for p in me.polygons if p.material_index in (MATS['Marker_Gelb'], MATS['Marker_Schwarz'])
      and p.normal.dot(Vector((p.center.x, p.center.y, 0)) if p.center.z < 1.5 else Vector((p.center.x, 0, 0))) < 0]
if fl:
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in fl]); bm.to_mesh(me); bm.free()

# ---------------------------------------------------------------- Skelett
ad = bpy.data.armatures.new('Skelett'); arm = bpy.data.objects.new('Dummy_Rig', ad)
szene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
ELTERN = {}
def knochen(n, a, b, eltern, roll_z, deform=True):
    e = ad.edit_bones.new(n); e.head, e.tail = a, b; e.align_roll(Vector(roll_z)); e.use_deform = deform
    if eltern:
        e.parent = ad.edit_bones[eltern]
        e.use_connect = (e.parent.tail - e.head).length < 1e-5
    ELTERN[n] = eltern
VORN = (0, -1, 0); OBEN = (0, 0, 1)
knochen('Root', (0, 0, 0), (0, .25, 0), None, OBEN, False)
knochen('Hips', (0, 0, .945), (0, 0, 1.045), 'Root', VORN)
knochen('Spine', (0, 0, 1.045), (0, 0, 1.17), 'Hips', VORN)
knochen('Chest', (0, 0, 1.17), (0, 0, 1.475), 'Spine', VORN)
knochen('Neck', (0, 0, 1.475), (0, 0, 1.58), 'Chest', VORN)
knochen('Head', (0, 0, 1.58), (0, 0, 1.80), 'Neck', VORN)
for s, e in ((1, '.L'), (-1, '.R')):
    S = lambda v: Vector((v.x*s, v.y, v.z))
    knochen('Shoulder'+e, S(Vector((.035, 0, 1.44))), S(SCHULTER), 'Chest', OBEN)
    knochen('UpperArm'+e, S(SCHULTER), S(ELLE), 'Shoulder'+e, OBEN)
    knochen('LowerArm'+e, S(ELLE), S(HAND), 'UpperArm'+e, OBEN)
    knochen('Hand'+e, S(HAND), S(Vector((.82, 0, z))), 'LowerArm'+e, OBEN)
    for n, p in FINGER.items():
        for i in range(3):
            knochen(f'{n}{i+1}{e}', S(p[i]), S(p[i+1]), 'Hand'+e if i == 0 else f'{n}{i}{e}', OBEN)
    knochen('UpperLeg'+e, S(HUEFTE), S(KNIE), 'Hips', VORN)
    knochen('LowerLeg'+e, S(KNIE), S(KNOECHEL), 'UpperLeg'+e, VORN)
    knochen('Foot'+e, S(KNOECHEL), S(BALLEN), 'LowerLeg'+e, OBEN)
    knochen('Toes'+e, S(BALLEN), S(BALLEN+Vector((0, -.075, 0))), 'Foot'+e, OBEN)
bpy.ops.object.mode_set(mode='OBJECT')
arm.show_in_front = True; ad.display_type = 'OCTAHEDRAL'

gruppen = {b.name: ob.vertex_groups.new(name=b.name) for b in ad.bones if b.use_deform}
for i, w in enumerate(W):
    for b, x in w.items():
        if x > 1e-4: gruppen[b].add([i], x, 'ADD')
ob.parent = arm
ob.modifiers.new('Skelett', 'ARMATURE').object = arm

# ---------------------------------------------------------------- Posen
rad = math.radians
RX = lambda w: Matrix.Rotation(rad(w), 3, 'X')
RY = lambda w: Matrix.Rotation(rad(w), 3, 'Y')
RZ = lambda w: Matrix.Rotation(rad(w), 3, 'Z')
REST = {b.name: b.matrix_local.to_3x3() for b in ad.bones}
KOPF = {b.name: b.head_local.copy() for b in ad.bones}
REIHE = [b.name for b in ad.bones]
MAXFEHLER = [0.0]

def spalten(x, y, z): return Matrix((x, y, z)).transposed()

def zweiknochen(a, ziel, l1, l2, pol):
    v = ziel - a; D = v.length; L = (l1+l2)*.998
    if D > L: v *= L/D; D = L
    u = v/D; q = (pol - u*pol.dot(u)).normalized()
    c = (l1*l1 + D*D - l2*l2)/(2*l1*D); s = math.sqrt(max(0, 1-c*c))
    mitte = a + u*(l1*c) + q*(l1*s)
    return mitte, a + v, u, q

DAUMEN_FAUST = ((.45, -.45, -.77), (.62, 0, -.78), (.25, .96, -.05))
def spiegel(q, s, anteil):
    m = Quaternion().slerp(q, anteil).to_matrix()
    S = Matrix.Diagonal((s, 1, 1))
    return S @ m @ S

def pose(P):
    """P -> Drehung je Knochen relativ zur Ruhepose, in Koerperachsen (G = absolut)."""
    G = {'Root': Matrix.Identity(3)}; pos = {'Root': Vector()}
    G['Hips'] = RZ(P['hz']) @ RX(P['hx']) @ RY(P['hy'])
    pos['Hips'] = Vector((P['px'], P['py'], P['pz']))
    def haenge(n, lok=None):
        e = ELTERN[n]
        pos[n] = pos[e] + G[e] @ (KOPF[n]-KOPF[e])
        if lok is not None: G[n] = G[e] @ lok
    haenge('Spine', RZ(P['cz']*.4) @ RX(P['cx']*.5) @ RY(P['cy']*.5))
    haenge('Chest', RZ(P['cz']*.6) @ RX(P['cx']*.5) @ RY(P['cy']*.5))
    kopfziel = RZ(P['kz']) @ RX(P['kx'])
    haenge('Neck'); G['Neck'] = G['Chest'].to_quaternion().slerp(kopfziel.to_quaternion(), .5).to_matrix()
    haenge('Head'); G['Head'] = kopfziel
    for s, e in ((1, '.L'), (-1, '.R')):
        haenge('Shoulder'+e, RZ(-s*P['sv'+e]) @ RY(-s*P['sh'+e]))
        haenge('UpperArm'+e)
        a = pos['UpperArm'+e]; k = P.get('ik'+e, P['ik'])
        # locker haengend (Vorwaertskinematik)
        U = G['Chest'] @ RX(P['as'+e]) @ RY(s*P['ad'+e]); Lo = U @ RZ(-s*P['ae'+e]); H = Lo
        if k > 0:
            ziel = Vector((P['ax'+e], P['ay'+e], P['az'+e]))
            pol = RZ(P['hz']+P['cz']) @ Vector((s*P['pol'+e], .25, -1))
            m, end, _, _ = zweiknochen(a, ziel, (ELLE-SCHULTER).length, (HAND-ELLE).length, pol)
            x1, x2 = (m-a).normalized()*s, (end-m).normalized()*s
            zz = x1.cross(x2)*-1*s
            zz = zz.normalized()
            U2 = spalten(x1, zz.cross(x1), zz)
            Lo2 = spalten(x2, zz.cross(x2), zz) @ RX(P['roll'+e])
            mix = lambda A, B: A.to_quaternion().slerp(B.to_quaternion(), k).to_matrix()
            U, Lo = mix(U, U2), mix(Lo, Lo2); H = Lo
        G['UpperArm'+e] = U; haenge('LowerArm'+e); G['LowerArm'+e] = Lo
        haenge('Hand'+e); G['Hand'+e] = H @ RY(s*P['hb'+e])
        c = P['faust'+e]
        for n in FINGER:
            for i in range(3):
                if n == 'Thumb':
                    # Faust: Daumen legt sich unter die gebeugten Finger
                    ruhe = FINGER[n][1]-FINGER[n][0]
                    lage = [spiegel(ruhe.rotation_difference(Vector(r)), s, c) for r in DAUMEN_FAUST]
                    lok = lage[i] if i == 0 else lage[i-1].transposed() @ lage[i]
                else: lok = RY(s*(6+[78, 92, 62][i]*c))
                haenge(f'{n}{i+1}{e}', lok)
        # Bein: Fuss ist fest, Knie wird berechnet
        fw = P['fw'+e]; fp = P['fp'+e]
        haenge('UpperLeg'+e); h = pos['UpperLeg'+e]
        dreh = Vector((0, BALLEN_Y, BALLEN.z)) if fp > 0 else Vector((0, FERSE_Y, 0))
        F_ = RZ(fw) @ RX(fp)
        kn = Vector((0, 0, KNOECHEL.z))
        # Nullpunkt = Fussmitte unter dem Knoechel
        ziel = Vector((P['fx'+e], P['fy'+e], P['fz'+e])) + RZ(fw) @ (dreh + RX(fp) @ (kn-dreh))
        pol = RZ(fw*.7+P['hz']*.3) @ Vector((s*P['kp'+e], -1, 0))
        pol += Vector((0, 0, max(0, min(1, (P['fz'+e]-.2)/.2))))
        m, end, _, _ = zweiknochen(h, ziel, (KNIE-HUEFTE).length, (KNOECHEL-KNIE).length, pol)
        MAXFEHLER[0] = max(MAXFEHLER[0], (end-ziel).length)
        d1, d2 = (m-h).normalized(), (end-m).normalized()
        xx = d1.cross(d2)                       # Scharnierachse
        xx = xx.normalized() if xx.length > 1e-6 else RZ(fw) @ Vector((1, 0, 0))
        if xx.dot(RZ(fw) @ Vector((1, 0, 0))) < 0: xx = -xx
        G['UpperLeg'+e] = spalten(xx, (-d1).cross(xx), -d1)
        haenge('LowerLeg'+e); G['LowerLeg'+e] = spalten(xx, (-d2).cross(xx), -d2)
        haenge('Foot'+e); G['Foot'+e] = F_
        haenge('Toes'+e, RX(-P['zeh'+e]))
    huefte = pos['Hips']
    if P.get('salto'):                      # ganze Figur um den Schwerpunkt drehen
        R = RX(P['salto']); mitte = huefte + G['Hips'] @ Vector((0, 0, .10))
        huefte = mitte + R @ (huefte - mitte)
        G = {b: (m if b == 'Root' else R @ m) for b, m in G.items()}
    return G, huefte - KOPF['Hips']

GRUND = dict(hz=0, hx=0, hy=0, px=0, py=0, pz=.935, cz=0, cx=0, cy=0, kz=0, kx=0, ik=0)
for s, e in ((1, '.L'), (-1, '.R')):
    GRUND.update({k+e: v for k, v in dict(sv=0, sh=0, as_=0, ad=76, ae=14, ax=0, ay=0, az=0, pol=.35, roll=0, hb=0, faust=.22,
                  fx=s*.105, fy=0, fz=0, fw=s*8, fp=0, zeh=0, kp=.08).items() if k != 'as_'})
    GRUND['as'+e] = 0

def schreibe(name, n, funktion):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act
    letzte = {}
    for f in range(n+1):
        G, off = pose({**GRUND, **funktion(f)})
        for b in REIHE:
            pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'
            e = ELTERN[b]
            D = G[e].transposed() @ G[b] if e else G[b]
            q = (REST[b].transposed() @ D @ REST[b]).to_quaternion()
            if b in letzte and letzte[b].dot(q) < 0: q.negate()
            letzte[b] = q; pb.rotation_quaternion = q
            if b != 'Root': pb.keyframe_insert('rotation_quaternion', frame=f, group=b)
        pb = arm.pose.bones['Hips']; pb.location = REST['Hips'].transposed() @ off
        pb.keyframe_insert('location', frame=f, group='Hips')
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, n
    act.use_cyclic = name in ('Idle', 'Gehen')
    return act

def weich(x): x = max(0, min(1, x)); return x*x*(3-2*x)
def kurve(p, keys):
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if a <= p <= b: return u + (v-u)*weich((p-a)/(b-a))
    return keys[-1][1]

def idle(f):
    w = 2*math.pi*f/72; a = math.sin(w)
    return {'pz': .926+.003*a, 'px': .008*math.sin(w), 'hy': .6*a, 'cx': 1.2+1.0*a, 'cy': -.5*a, 'kz': 3*math.sin(w), 'kx': -1*a,
            'sh.L': 1.2*a, 'sh.R': 1.2*a, 'ad.L': 77-1.2*a, 'ad.R': 77-1.2*a, 'ae.L': 15+2*a, 'ae.R': 15+2*a}

def gehen(f):
    p = f/22; P = {}; w = 2*math.pi*p; T = .36
    for e, q, s in (('.L', p % 1, 1), ('.R', (p+.5) % 1, -1)):
        if q < .6: y = -T + 2*T*q/.6; lift = 0
        else:
            x = (q-.6)/.4; m = 2*T*.4/.6      # Tempo beim Abheben und Aufsetzen passt zum Boden
            h = (2*x**3-3*x**2+1, x**3-2*x**2+x, -2*x**3+3*x**2, x**3-x**2)
            y = h[0]*T + h[1]*m + h[2]*-T + h[3]*m; lift = .040*math.sin(math.pi*x**.8)
        fp = kurve(q, [(0, -18), (.11, 0), (.34, 0), (.60, 48), (.70, 42), (.90, -16), (1, -18)])
        P.update({'fy'+e: y, 'fz'+e: lift, 'fp'+e: fp, 'fx'+e: s*.075, 'fw'+e: s*5, 'zeh'+e: max(0, fp)*(1 if q <= .6 else max(0, 1-(q-.6)/.30))})
        P['as'+e] = 37*math.cos(w+(0 if s > 0 else math.pi)-.15) + 2
        P['ae'+e] = 34 - 20*math.cos(w+(0 if s > 0 else math.pi)-.5); P['ad'+e] = 79
    P.update(pz=.900-.026*math.cos(2*w-.3), px=.016*math.sin(w), hz=-10*math.cos(w), cz=22*math.cos(w-.1), hy=2.5*math.sin(w), cy=-3*math.sin(w), cx=8, kx=3)
    return P

# Sprung auf der Stelle. Flug = Wurfparabel mit 9,81 m/s2, Abdruck und Landung passen im Tempo dazu.
AB, LAND, ENDE = 18, 33, 58                 # Bild: Abheben, Aufsetzen, Schluss
def sprung(f):
    k = lambda *p: kurve(f, p)
    hoch, tief, tief2 = 1.0, .62, .64       # Huefthoehe beim Abheben, in der Hocke, beim Abfedern
    luft = AB <= f <= LAND
    if f <= 10: pz = k((0, .926), (10, tief))
    elif f <= 12: pz = tief
    elif f <= AB: pz = tief + (hoch-tief)*((f-12)/(AB-12))**2
    elif luft: x = (f-AB)/FPS; pz = hoch + 9.81/2*x*((LAND-AB)/FPS-x)
    elif f <= 39: pz = tief2 + (hoch-tief2)*(1-(f-LAND)/6)**2
    else: pz = k((39, tief2), (41, tief2+.01), (54, .926), (ENDE, .926))
    fp = k((0, 0), (12, 0), (AB, 50), (22, 58), (28, 34), (LAND, 50), (37, 0), (ENDE, 0))
    zeh = k((AB, 1), (AB+4, -.1), (LAND-4, -.1), (LAND, 1)) if luft else 1
    an = math.sin(math.pi*(f-AB)/(LAND-AB))**2 if luft else 0
    P = dict(pz=pz, py=k((0, 0), (10, .10), (12, .10), (AB, -.06), (LAND, -.06), (39, .09), (41, .09), (54, 0), (ENDE, 0)),
             hx=k((0, 0), (10, 34), (12, 34), (AB, 2), (25, 6), (LAND, 8), (39, 32), (41, 31), (54, 0), (ENDE, 0)),
             cx=k((0, 1.2), (10, 26), (12, 27), (AB, -8), (25, 4), (LAND, 6), (39, 25), (42, 24), (55, 1.2), (ENDE, 1.2)),
             kx=k((0, 0), (10, 12), (13, 6), (AB, -14), (25, -4), (LAND, 8), (40, 14), (54, 0), (ENDE, 0)))
    for e in ('.L', '.R'):
        P['fz'+e] = pz-hoch + .17*an if luft else 0
        P['fp'+e] = fp; P['zeh'+e] = fp*zeh
        P['as'+e] = k((0, 0), (9, 58), (12, 62), (AB+1, -152), (25, -138), (LAND, -72), (40, 22), (46, 14), (55, 0), (ENDE, 0))
        P['ae'+e] = k((0, 15), (11, 22), (15, 45), (AB+1, 14), (26, 28), (LAND, 34), (40, 30), (55, 15), (ENDE, 15))
        P['ad'+e] = k((0, 77), (12, 74), (AB, 78), (27, 66), (LAND, 60), (40, 68), (55, 77), (ENDE, 77))
        P['faust'+e] = k((0, .22), (12, .6), (AB, .1), (LAND, .1), (40, .3), (55, .22), (ENDE, .22))
    return P

def spur(f, *p):
    """Wie kurve, aber mit Art der Beschleunigung je Abschnitt: w weich, l gleichmaessig,
    hart = schneller werdend, aus = schnell los und ausrollen, fall = Sturz."""
    for a, b in zip(p, p[1:]):
        if a[0] <= f <= b[0]:
            x = (f-a[0])/(b[0]-a[0]); art = b[2] if len(b) > 2 else 'w'
            x = {'w': weich(x), 'l': x, 'hart': x**1.7, 'aus': 1-(1-x)**2.4, 'fall': x**2.4}[art]
            return a[1] + (b[1]-a[1])*x
    return p[-1][1]

# Anime-Sprung: tiefe Hocke, Abschuss in 3 Bildern, Salto, Schweben, Landung auf Fuss, Knie und Faust
def anime_sprung(f):
    k = lambda *p: spur(f, *p)
    pz = k((0, .926), (5, .945), (12, .50), (17, .465, 'l'), (20, 1.0, 'hart'), (27, 2.70, 'aus'), (32, 2.85, 'aus'),
           (44, .60, 'fall'), (46, .402, 'aus'), (50, .426), (60, .426, 'l'), (76, .926), (82, .926))
    luft = 20 < f < 44
    zittern = .9*(-1)**f if 13 <= f <= 17 else 0
    P = dict(pz=pz, py=k((0, 0), (12, .11), (17, .11), (20, -.06), (40, -.06), (44, 0), (46, .03), (60, .03), (76, 0), (82, 0)),
             salto=k((0, 0), (23, 0), (38, 360), (82, 360)),
             hx=k((0, 0), (5, -4), (12, 42), (17, 46, 'l'), (20, -4), (25, -8), (29, 30), (36, 30), (40, 10), (44, 30), (46, 44), (60, 40, 'l'), (76, 0), (82, 0)),
             cx=k((0, 1.2), (5, -5), (12, 32), (17, 35, 'l'), (20, -14), (25, -16), (29, 38), (36, 36), (40, -8), (44, 22), (46, 32), (60, 28, 'l'), (76, 1.2), (82, 1.2)) + zittern,
             cz=k((0, 0), (36, 0), (40, -26), (44, 22), (60, 20, 'l'), (74, 0), (82, 0)),
             kx=k((0, 0), (12, 12), (17, -4), (20, -28), (25, -22), (29, 48), (36, 42), (40, 20), (44, 30), (46, 44), (54, 42), (57, -6, 'aus'), (66, -2), (76, 0), (82, 0)))
    hoch = max(0, pz-1.0) if luft else 0
    P['fz.L'] = hoch + k((0, 0), (22, 0), (28, .50), (36, .48), (41, .30), (44, 0), (66, 0), (71, .05), (75, 0), (82, 0))
    P['fz.R'] = hoch + k((0, 0), (22, 0), (28, .50), (36, .48), (41, .10), (44, 0), (60, 0), (65, .05), (70, 0), (82, 0))
    P['fy.L'] = k((0, 0), (22, 0), (28, -.30), (36, -.30), (41, -.30), (44, -.20), (66, -.20), (75, 0), (82, 0))
    P['fy.R'] = k((0, 0), (22, 0), (28, -.30), (36, -.28), (41, .20), (44, .36), (60, .36), (70, 0), (82, 0))
    P['fx.L'] = k((0, .105), (36, .105), (43, .17), (66, .17), (75, .105), (82, .105))
    P['fx.R'] = k((0, -.105), (36, -.105), (43, -.13), (60, -.13), (70, -.105), (82, -.105))
    P['fp.L'] = k((0, 0), (17, 0), (20, 50), (24, 65), (30, 30), (40, 20), (44, 0), (82, 0))
    P['fp.R'] = k((0, 0), (17, 0), (20, 50), (24, 65), (30, 30), (40, 45), (44, 72), (60, 72), (70, 0), (82, 0))
    for e in ('.L', '.R'): P['zeh'+e] = P['fp'+e] * (k((20, 1), (23, -.1), (40, -.1), (44, 1)) if luft else 1)
    vor = ((0, 0), (5, -16), (12, 78), (17, 86, 'l'), (20, -158, 'aus'), (25, -168), (29, -62), (36, -58))
    P['as.L'] = k(*vor, (41, 40), (44, 88, 'aus'), (47, 118, 'aus'), (60, 112, 'l'), (76, 0), (82, 0))
    P['as.R'] = k(*vor, (41, -178), (44, -80), (60, -80), (76, 0), (82, 0))
    beuge = ((0, 15), (12, 20), (17, 18), (20, 12), (25, 8), (29, 105), (36, 100))
    P['ae.L'] = k(*beuge, (41, 25), (46, 8), (60, 12), (76, 15), (82, 15))
    P['ae.R'] = k(*beuge, (41, 70), (44, 20), (76, 15), (82, 15))
    P['ad.L'] = k((0, 77), (12, 66), (20, 78), (36, 76), (41, 40), (46, 48), (60, 50), (76, 77), (82, 77))
    P['ad.R'] = k((0, 77), (12, 66), (20, 78), (36, 76), (76, 77), (82, 77))
    P['ik.L'] = 0; P['ik.R'] = k((0, 0), (41, 0), (44, 1), (60, 1), (67, 0), (82, 0))
    P.update({'ax.R': -.13, 'ay.R': -.40, 'az.R': .122, 'pol.R': .6, 'roll.R': 40})
    P['faust.L'] = k((0, .22), (12, .75), (17, .9), (20, .05), (28, .9), (36, .9), (44, .12), (60, .12), (76, .22), (82, .22))
    P['faust.R'] = k((0, .22), (12, .75), (17, .9), (20, .05), (28, .9), (41, 1), (60, 1), (76, .22), (82, .22))
    return P

# Kampfhaltung: links vorn
WACHE = {'ik': 1, 'hz': -32, 'cz': -8, 'cx': 7, 'px': 0, 'py': .01, 'pz': .865, 'kx': 5, 'kz': -4,
         'faust.L': 1, 'faust.R': 1, 'ax.L': .115, 'ay.L': -.36, 'az.L': 1.44, 'ax.R': -.065, 'ay.R': -.235, 'az.R': 1.43,
         'roll.L': 15, 'roll.R': 10, 'pol.L': .30, 'pol.R': .45, 'fx.L': .10, 'fy.L': -.23, 'fw.L': -12, 'fx.R': -.13, 'fy.R': .23, 'fw.R': -48,
         'fp.R': 16, 'zeh.R': 16, 'sh.L': 5, 'sh.R': 5}
def keys(liste):
    voll, st = [], dict(WACHE)
    for f, art, aend in liste:
        st = {**(WACHE if aend is None else st), **(aend or {})}; voll.append((f, art, {**GRUND, **st}))
    def fn(f):
        for (a, _, A), (b, art, B) in zip(voll, voll[1:]):
            if a <= f <= b:
                x = (f-a)/(b-a); x = {'w': weich(x), 'hart': x**1.6, 'aus': 1-(1-x)**2.2, 'l': x}[art]
                return {k: A[k]+(B[k]-A[k])*x for k in A}
        return voll[-1][2]
    return fn, voll[-1][0]

schlag = keys([
    (0, 'w', None),
    (4, 'w', {'py': .07, 'pz': .83, 'hz': -24, 'cz': 4, 'ay.L': -.27, 'az.L': 1.36}),
    (6, 'hart', {'py': -.09, 'pz': .825, 'hz': -46, 'cz': -32, 'cx': 13, 'ax.L': 0, 'ay.L': -1.0, 'az.L': 1.44, 'roll.L': 85, 'sv.L': 20, 'fp.R': 36, 'zeh.R': 36}),
    (9, 'aus', {'py': -.10, 'cz': -35}),
    # weit ausholen, tief gehen
    (14, 'aus', {'py': .10, 'pz': .72, 'hz': -58, 'cz': -34, 'cx': 16, 'kz': 6, 'ax.L': .06, 'ay.L': -.42, 'az.L': 1.30, 'roll.L': 15, 'sv.L': 4,
                 'ax.R': -.30, 'ay.R': .20, 'az.R': 1.08, 'pol.R': 1.0, 'fp.R': 10, 'zeh.R': 10}),
    (17, 'l', {'py': .115, 'pz': .705, 'cz': -37, 'fz.L': .05, 'fy.L': -.26}),
    # Ausfallschritt und Gerade in 2 Bildern, danach stehen lassen
    (19, 'hart', {'py': -.30, 'pz': .72, 'hz': 32, 'cz': 42, 'cx': 20, 'cy': 4, 'kz': 0, 'fz.L': 0, 'fy.L': -.60, 'fw.R': -8, 'fp.R': 52, 'zeh.R': 52,
                  'ax.R': 0, 'ay.R': -1.5, 'az.R': 1.40, 'roll.R': 85, 'sv.R': 22, 'pol.R': .45, 'ax.L': .20, 'ay.L': -.36, 'az.L': 1.10}),
    (21, 'aus', {'py': -.325, 'cz': 46}),
    (28, 'l', {'py': -.32, 'cz': 44}),
    (33, 'w', {'py': -.10, 'pz': .82, 'hz': -8, 'cz': 4, 'cx': 10, 'fz.L': .05, 'fy.L': -.38, 'ax.R': -.09, 'ay.R': -.36, 'az.R': 1.38, 'roll.R': 20, 'sv.R': 4,
               'ax.L': .13, 'ay.L': -.42, 'az.L': 1.36}),
    (38, 'w', None), (44, 'w', None)])

tritt = keys([
    (0, 'w', None),
    (5, 'w', {'pz': .76, 'py': .07, 'cx': 16, 'cz': -20, 'hz': -42, 'fp.R': 24, 'zeh.R': 24}),
    (7, 'l', {'pz': .75, 'py': .075}),
    (10, 'hart', {'pz': .91, 'py': -.20, 'px': .055, 'hz': -4, 'cz': -10, 'cx': 14, 'fx.R': -.09, 'fy.R': -.42, 'fz.R': .66, 'fp.R': 10, 'zeh.R': -15, 'fw.R': -3,
                  'ay.L': -.48, 'ay.R': -.40, 'hx': -6}),
    (12, 'hart', {'pz': .935, 'py': -.24, 'hz': 20, 'hx': -14, 'cx': -8, 'cz': -34, 'kx': 2, 'fx.R': -.02, 'fy.R': -1.02, 'fz.R': 1.17, 'fp.R': -72, 'zeh.R': -32,
                  'fw.L': 14, 'fp.L': 14, 'zeh.L': 14, 'ax.R': -.42, 'ay.R': .12, 'az.R': 1.12, 'ay.L': -.46, 'az.L': 1.40}),
    (14, 'aus', {'py': -.25, 'hx': -15}),
    (20, 'l', {'py': -.25, 'hx': -14}),
    (25, 'w', {'pz': .86, 'py': -.17, 'hz': -8, 'hx': 2, 'cx': 11, 'cz': -12, 'kx': 5, 'fy.R': -.36, 'fz.R': .46, 'fp.R': 5, 'zeh.R': 0, 'fw.L': -8, 'fp.L': 0, 'zeh.L': 0,
               'ax.R': -.09, 'ay.R': -.34, 'az.R': 1.38}),
    (32, 'w', {**{a: WACHE[a] for a in WACHE}, 'pz': .82, 'hx': 0, 'fz.R': 0}),
    (38, 'w', None), (44, 'w', None)])

schreibe('Idle', 72, idle); schreibe('Gehen', 22, gehen); schreibe('Sprung', ENDE, sprung); schreibe('Anime-Sprung', 82, anime_sprung)
schreibe('Schlag', schlag[1], schlag[0]); schreibe('Tritt', tritt[1], tritt[0])
print('groesster Abstand Fuss/Ziel (m):', round(MAXFEHLER[0], 4))

# Ruhepose als eigene Aktion, damit man leicht zurueckkommt
akt = bpy.data.actions.new('T-Pose'); akt.use_fake_user = True; arm.animation_data.action = akt
for pb in arm.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    pb.keyframe_insert('rotation_quaternion', frame=0, group=pb.name)
arm.pose.bones['Hips'].keyframe_insert('location', frame=0, group='Hips')

me.update(); tris = sum(len(p.vertices)-2 for p in me.polygons)
hoehe = max(v.co.z for v in me.vertices); tief = min(v.co.z for v in me.vertices)
print(f'Punkte {len(me.vertices)}  Dreiecke {tris}  Hoehe {hoehe:.3f}  tiefster Punkt {tief:.4f}  Knochen {len(ad.bones)}')

szene.frame_start, szene.frame_end = 0, 72
bpy.ops.export_scene.gltf(filepath=os.path.join(HIER, 'dummy.glb'), export_format='GLB', export_animation_mode='ACTIONS',
                          export_optimize_animation_size=True, export_force_sampling=True, export_yup=True)
arm.animation_data.action = bpy.data.actions['Idle']

# ---------------------------------------------------------------- Kamera, Licht (nur in der .blend)
def licht(n, ort, staerke, gr, farbe=(1, 1, 1)):
    l = bpy.data.lights.new(n, 'AREA'); l.energy, l.size, l.color = staerke, gr, farbe
    o = bpy.data.objects.new(n, l); o.location = ort
    o.rotation_euler = (Vector((0, 0, 1))-Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); szene.collection.objects.link(o)
licht('Hauptlicht', (-2.2, -3.2, 3.4), 170, 1.6); licht('Fuelllicht', (3.2, -2, 1.6), 45, 2.5, (.8, .9, 1)); licht('Kante', (1.5, 3, 3), 170, 1.2)
w = bpy.data.worlds.new('Welt'); szene.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .32, .36, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
bo = bpy.data.meshes.new('Boden'); bo.from_pydata([(-15, -15, 0), (15, -15, 0), (15, 15, 0), (-15, 15, 0)], [], [(0, 1, 2, 3)])
mb = material('Boden', (.20, .215, .24), .8); bo.materials.append(mb); bodeno = bpy.data.objects.new('Boden', bo); szene.collection.objects.link(bodeno)
cam = bpy.data.objects.new('Kamera', bpy.data.cameras.new('Kamera')); szene.collection.objects.link(cam); szene.camera = cam
def kamera(ort, ziel, mm=70):
    cam.location = ort; cam.data.lens = mm; cam.rotation_euler = (Vector(ziel)-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
kamera((-2.6, -5.2, 1.5), (0, 0, .92))
szene.render.engine = 'CYCLES'; szene.cycles.samples = 48; szene.cycles.use_denoising = True
szene.view_settings.view_transform = 'AgX'; szene.view_settings.look = 'AgX - Medium High Contrast'
szene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HIER, 'dummy.blend'), compress=True)
