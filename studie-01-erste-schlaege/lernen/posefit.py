#!/usr/bin/env python3
"""
Lernender Pose-Finder für die Strichfiguren.

Idee (Analyse durch Synthese):
  1. Das Rig (feste Knochenlängen, wie rig.js) wird als Silhouette gerastert.
  2. Die Pose wird so lange verändert, bis die Silhouette die Figur im Originalbild abdeckt.
  3. Was dabei "plausibel" ist, LERNT der Finder aus den korrigierten Posen des Animators:
     typische Winkel (Arm zum Rumpf, Ellbogen, Knie ...) mit ihrer Streuung.
     Je mehr korrigierte Bilder, desto genauer das Vorwissen.
  4. Bild an Bild: jede Pose startet bei der vorigen und darf nur so weit springen,
     wie es im gelernten Material üblich ist.
  5. Markierungen aus dem Editor (rot = falsch, Strich = Soll) wirken als Zusatzziel.

Keine Originalbilder im Repo: die Bilder werden zur Laufzeit aus einem Ordner gelesen.
"""
import json, math, sys, argparse
import numpy as np
from PIL import Image

RIG = dict(torso=62, head=22, upper=34, fore=27, thigh=43, shin=43)
R_LIMB, R_HEAD = 7.0, 22.0
FACE = {'grey': 1, 'black': -1}

def wrap(a): return (a + 180) % 360 - 180
def at(p, deg, l): r = math.radians(deg); return (p[0] + math.cos(r) * l, p[1] + math.sin(r) * l)

# ---------------------------------------------------------------- Rig (wie rig.js)
def solve(P, facing):
    o = {'hip': tuple(P['hip'])}
    o['neck'] = at(o['hip'], P['torso'], RIG['torso'] * P.get('tLen', 1))
    o['head'] = at(o['neck'], P['head'], RIG['head'])
    for k, e, h in (('vA', 'e1', 'h1'), ('hA', 'e2', 'h2')):
        u, f = P[k][0], P[k][1]; s = P[k][2] if len(P[k]) > 2 else 1
        o[e] = at(o['neck'], u, RIG['upper'] * s); o[h] = at(o[e], f, RIG['fore'] * s)
    for k, kn, ft in (('vB', 'k1', 'f1'), ('hB', 'k2', 'f2')):
        L = P[k]; sc = L.get('s', 1); th, sh = RIG['thigh'] * sc, RIG['shin'] * sc
        hip = o['hip']; v = (L['foot'][0] - hip[0], L['foot'][1] - hip[1]); d = max(1e-3, math.hypot(*v))
        st = max(1, d / (th + sh - 0.5))
        ca = ((th * st) ** 2 + d * d - (sh * st) ** 2) / (2 * th * st * d)
        a = math.acos(max(-1, min(1, ca))); base = math.atan2(v[1], v[0])
        c1 = at(hip, math.degrees(base + a), th * st); c2 = at(hip, math.degrees(base - a), th * st)
        mid = ((hip[0] + L['foot'][0]) / 2, (hip[1] + L['foot'][1]) / 2)
        def score(c): return (c[0] - mid[0]) * facing - ((c[1] - mid[1]) * 0.5 if abs(v[0]) > abs(v[1]) else 0)
        fwd, back = (c1, c2) if score(c1) > score(c2) else (c2, c1)
        o[kn] = fwd if L['knee'] == 'f' else back; o[ft] = tuple(L['foot'])
    return o

SEGS = [('neck', 'hip'), ('neck', 'e1'), ('e1', 'h1'), ('neck', 'e2'), ('e2', 'h2'),
        ('hip', 'k1'), ('k1', 'f1'), ('hip', 'k2'), ('k2', 'f2')]

def capsule(o, a, b, X, Y):
    ax, ay = o[a]; bx, by = o[b]; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy or 1e-6
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1)
    return (X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2 <= R_LIMB ** 2

def raster(o, X, Y, parts=False):
    """Silhouette der Figur auf dem Pixelgitter X,Y (bool). parts=True: zusätzlich Kopf und Arme einzeln."""
    head = (X - o['head'][0]) ** 2 + (Y - o['head'][1]) ** 2 <= R_HEAD ** 2
    arms = np.zeros_like(head); body = head.copy()
    for a, b in SEGS:
        c = capsule(o, a, b, X, Y)
        if a in ('e1', 'e2') or b in ('e1', 'e2'):
            # Oberarm erst ab etwas Abstand zur Schulter zählen (dort überlappt er natürlich)
            arms |= c & ((X - o['neck'][0]) ** 2 + (Y - o['neck'][1]) ** 2 > 12 ** 2)
        else: body |= c
    m = body | arms
    return (m, head, arms) if parts else m

# ---------------------------------------------------------------- Merkmale & gelerntes Vorwissen
def feats(P, facing):
    """Winkel relativ, auf 'schaut nach rechts' gespiegelt – so lernen beide Figuren voneinander."""
    m = (lambda a: a) if facing > 0 else (lambda a: 180 - a)
    T = m(P['torso'])
    f = {'rumpf': wrap(T + 90), 'kopf': wrap(m(P['head']) - T), 'tLen': P.get('tLen', 1)}
    for k in ('vA', 'hA'):
        u, fo = m(P[k][0]), m(P[k][1])
        f[k + '_ober'] = wrap(u - T); f[k + '_unter'] = wrap(fo - u)
    for k in ('vB', 'hB'):
        f[k + '_s'] = P[k].get('s', 1)
        f[k + '_dx'] = (P[k]['foot'][0] - P['hip'][0]) * facing; f[k + '_dy'] = P[k]['foot'][1] - P['hip'][1]
    return f

ANG = {'rumpf', 'kopf', 'vA_ober', 'vA_unter', 'hA_ober', 'hA_unter'}
FLOOR = {'tLen': .08, 'vB_s': .08, 'hB_s': .08, 'vB_dx': 12, 'vB_dy': 8, 'hB_dx': 12, 'hB_dy': 8}

def learn(examples):
    """examples: Liste (Pose, facing). Liefert Mittelwert/Streuung je Merkmal + typische Sprünge Bild->Bild."""
    F = [feats(P, fc) for P, fc in examples]
    prior = {}
    for k in F[0]:
        v = np.array([x[k] for x in F], float)
        if k in ANG:
            c = math.degrees(math.atan2(np.sin(np.radians(v)).mean(), np.cos(np.radians(v)).mean()))
            sd = math.sqrt(np.mean(np.array([wrap(x - c) for x in v]) ** 2))
            prior[k] = (c, max(sd, 18.0))
        else:
            prior[k] = (float(v.mean()), max(float(v.std()), FLOOR.get(k, .05)))
    return prior

def prior_cost(P, facing, prior):
    f = feats(P, facing); c = 0.0
    for k, (mu, sd) in prior.items():
        d = wrap(f[k] - mu) if k in ANG else f[k] - mu
        c += (d / sd) ** 2
    return c

def step_cost(P, Q):
    """Sprung zum vorigen Bild (Gelenkwinkel + Hüfte)."""
    if Q is None: return 0.0
    c = ((P['hip'][0] - Q['hip'][0]) ** 2 + (P['hip'][1] - Q['hip'][1]) ** 2) / 15 ** 2
    for k in ('torso', 'head'): c += (wrap(P[k] - Q[k]) / 35) ** 2
    for k in ('vA', 'hA'):
        for i in (0, 1): c += (wrap(P[k][i] - Q[k][i]) / 60) ** 2
    for k in ('vB', 'hB'):   # Füße bleiben stehen, außer es ist ein Schritt
        d = math.hypot(P[k]['foot'][0] - Q[k]['foot'][0], P[k]['foot'][1] - Q[k]['foot'][1])
        c += min(d / 4, 3) ** 2
    return c

# ---------------------------------------------------------------- Zielbild
def masks(img):
    g = np.asarray(img.convert('L')).astype(int)
    black = g < 45
    grey = (g > 60) & (g < 130)
    return {'black': (black, np.zeros_like(black)), 'grey': (grey, black)}   # (Ziel, "unbekannt" = verdeckt)

# ---------------------------------------------------------------- Optimierung
PARAMS = [('hip', 0, 4), ('hip', 1, 4), ('torso', None, 8), ('tLen', None, .08), ('head', None, 15),
          ('vA', 0, 20), ('vA', 1, 25), ('hA', 0, 20), ('hA', 1, 25),
          ('vB.foot', 0, 6), ('vB.foot', 1, 3), ('hB.foot', 0, 6), ('hB.foot', 1, 3), ('vB.s', None, .08), ('hB.s', None, .08)]

def get(P, k, i):
    if '.' in k: a, b = k.split('.'); v = P[a].get(b, 1) if b == 's' else P[a][b]
    else: v = P.get(k, 1) if k == 'tLen' else P[k]
    return v if i is None else v[i]

def put(P, k, i, val):
    if '.' in k:
        a, b = k.split('.')
        if i is None: P[a][b] = val
        else: P[a][b] = list(P[a][b]); P[a][b][i] = val
    elif i is None: P[k] = val
    else:
        P[k] = list(P[k])
        while len(P[k]) <= i: P[k].append(1)
        P[k][i] = val

def clone(P): return json.loads(json.dumps(P))

def fit(P0, facing, target, unknown, prior, prev, W, marks=None, iters=3):
    """Pose P0 an die Silhouette anpassen. W = Gewichte (Silhouette, Vorwissen, Sprung)."""
    hx, hy = P0['hip']; x0, y0 = int(hx - 120), int(hy - 160)
    Y, X = np.mgrid[y0:y0 + 260:2, x0:x0 + 240:2].astype(float)
    Yi, Xi = np.clip(Y.astype(int), 0, target.shape[0] - 1), np.clip(X.astype(int), 0, target.shape[1] - 1)
    T, U = target[Yi, Xi], unknown[Yi, Xi]
    nT = max(T.sum(), 1)
    def cost(P):
        try: o = solve(P, facing)
        except Exception: return 1e9
        R, H, A = raster(o, X, Y, parts=True)
        miss = (T & ~R).sum(); extra = (R & ~T & ~U).sum()
        onhead = (A & H).sum()          # Arm liegt auf dem eigenen Kopf: im Original fast nie
        c = W['sil'] * (miss + 0.7 * extra + W.get('head', 1.0) * onhead) / nT * 100
        c += W['prior'] * prior_cost(P, facing, prior) + W['step'] * step_cost(P, prev)
        if marks: c += W['mark'] * mark_cost(o, marks)
        for k in ('vB.s', 'hB.s'):
            s = get(P, k, None)
            if not .45 <= s <= 1.3: c += 50
        if not .45 <= P.get('tLen', 1) <= 1.4: c += 50
        return c
    P = clone(P0); best = cost(P)
    for scale in (1.0, .5, .25)[:iters]:
        improved = True
        while improved:
            improved = False
            for k, i, st in PARAMS:
                for d in (+1, -1):
                    Q = clone(P); put(Q, k, i, get(Q, k, i) + d * st * scale)
                    c = cost(Q)
                    if c < best - 1e-6: P, best, improved = Q, c, True
        # Knie umklappen probieren
        for k in ('vB', 'hB'):
            Q = clone(P); Q[k]['knee'] = 'b' if Q[k]['knee'] == 'f' else 'f'
            c = cost(Q)
            if c < best: P, best = Q, c
    # Arme vorn/hinten tauschen probieren
    Q = clone(P); Q['vA'], Q['hA'] = Q['hA'], Q['vA']
    if cost(Q) < best: P = Q
    return P

def mark_cost(o, marks):
    """Markierte Glieder sollen auf dem gezeichneten Soll-Strich liegen."""
    c = 0.0
    for bone, line in marks:
        a, b = BONE_J[bone]; pts = np.array(line, float)
        for p in (o[a], o[b]) if bone != 'kopf' else (o[b],):
            c += np.min(np.hypot(pts[:, 0] - p[0], pts[:, 1] - p[1])) ** 2 / 100
    return c

BONE_J = {'rumpf': ('hip', 'neck'), 'kopf': ('neck', 'head'), 'vArm_ober': ('neck', 'e1'), 'vArm_unter': ('e1', 'h1'),
          'hArm_ober': ('neck', 'e2'), 'hArm_unter': ('e2', 'h2'), 'vBein_ober': ('hip', 'k1'), 'vBein_unter': ('k1', 'f1'),
          'hBein_ober': ('hip', 'k2'), 'hBein_unter': ('k2', 'f2')}

# ---------------------------------------------------------------- Messen
def joint_err(P, Q, facing):
    a, b = solve(P, facing), solve(Q, facing)
    return {j: math.hypot(a[j][0] - b[j][0], a[j][1] - b[j][1]) for j in a}

def run_sequence(frames, init, facing, who, prior, W, frame_dir, start_prev=None, marks=None):
    out, prev = {}, start_prev
    for f in frames:
        img = Image.open(f'{frame_dir}/f{f:03d}.png')
        tgt, unk = masks(img)[who]
        P0 = clone(prev) if prev is not None else clone(init[str(f)])
        # zwei Startpunkte: vorige Pose und bisheriger Vorschlag – der bessere gewinnt
        cands = [fit(P0, facing, tgt, unk, prior, prev, W, (marks or {}).get(f))]
        if prev is not None:
            cands.append(fit(clone(init[str(f)]), facing, tgt, unk, prior, prev, W, (marks or {}).get(f)))
        def total(P):
            return prior_cost(P, facing, prior) * W['prior'] + step_cost(P, prev) * W['step'] + sil_only(P, facing, tgt, unk) * W['sil']
        P = min(cands, key=total)
        out[f] = P; prev = P
    return out

def sil_only(P, facing, tgt, unk):
    hx, hy = P['hip']; Y, X = np.mgrid[int(hy) - 160:int(hy) + 100:2, int(hx) - 120:int(hx) + 120:2].astype(float)
    Yi, Xi = np.clip(Y.astype(int), 0, tgt.shape[0] - 1), np.clip(X.astype(int), 0, tgt.shape[1] - 1)
    T, U = tgt[Yi, Xi], unk[Yi, Xi]; R = raster(solve(P, facing), X, Y)
    return ((T & ~R).sum() + 0.7 * (R & ~T & ~U).sum()) / max(T.sum(), 1) * 100

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('aufgabe', choices=['test', 'abschnitt', 'vorschlag'])
    ap.add_argument('--daten', required=True, help='JSON mit Posen (siehe README)')
    ap.add_argument('--bilder', required=True, help='Ordner mit fNNN.png aus dem Video (nicht im Repo)')
    ap.add_argument('--von', type=int); ap.add_argument('--bis', type=int)
    ap.add_argument('--out')
    a = ap.parse_args()
    D = json.load(open(a.daten))
    W = dict(sil=1.0, prior=0.35, step=0.6, mark=4.0)
    if a.aufgabe == 'test':
        # ehrlicher Test: für jede Hälfte von 80–98 wird nur aus der ANDEREN Hälfte gelernt
        halves = [list(range(80, 90)), list(range(90, 99))]
        res = {'claude_alt': [], 'finder': []}
        for hi, test in enumerate(halves):
            train = halves[1 - hi]
            for who in ('grey', 'black'):
                fc = FACE[who]
                prior = learn([(D['user80'][w][str(f)], FACE[w]) for w in ('grey', 'black') for f in train])
                start = D['user80'][who][str(test[0] - 1)] if str(test[0] - 1) in D['user80'][who] else None
                found = run_sequence(test, D['claude80'][who], fc, who, prior, W, a.bilder, start_prev=start)
                for f in test:
                    U = D['user80'][who][str(f)]
                    res['claude_alt'].append(np.mean(list(joint_err(D['claude80'][who][str(f)], U, fc).values())))
                    res['finder'].append(np.mean(list(joint_err(found[f], U, fc).values())))
        for k, v in res.items(): print(f'{k:12s} mittlerer Gelenkfehler zu deinen Posen: {np.mean(v):5.1f} px  (Median {np.median(v):5.1f})')
    elif a.aufgabe == 'abschnitt':
        # neuer Abschnitt: gelernt wird nur aus allen FRÜHEREN freigegebenen Abschnitten,
        # verglichen wird mit deiner Freigabe (user<von>) – gegen meinen Vorschlag (claude<von>)
        tr = [k for k in D if k.startswith('user') and int(k[4:]) < a.von]
        prior = learn([(P, FACE[w]) for k in tr for w in ('grey', 'black') for P in D[k][w].values()])
        res = {'claude_alt': [], 'finder': []}; per = {}
        for who in ('grey', 'black'):
            fc = FACE[who]; start = None
            for k in tr: start = D[k][who].get(str(a.von - 1), start)
            found = run_sequence(range(a.von, a.bis + 1), D[f'claude{a.von}'][who], fc, who, prior, W, a.bilder, start_prev=start)
            for f in range(a.von, a.bis + 1):
                U = D[f'user{a.von}'][who][str(f)]
                for name, P in (('claude_alt', D[f'claude{a.von}'][who][str(f)]), ('finder', found[f])):
                    e = joint_err(P, U, fc); res[name].append(np.mean(list(e.values())))
                    for j, v in e.items(): per.setdefault((name, j), []).append(v)
        print(f'gelernt aus {len(tr)} Abschnitt(en), getestet auf {a.von}-{a.bis}')
        for k, v in res.items(): print(f'{k:12s} mittlerer Gelenkfehler zu deinen Posen: {np.mean(v):5.1f} px  (Median {np.median(v):5.1f})')
        js = sorted({j for _, j in per})
        print('Gelenk   ' + ' '.join(f'{j:>6s}' for j in js))
        for name in res: print(f'{name:9s}' + ' '.join(f'{np.mean(per[name, j]):6.1f}' for j in js))
    else:
        prior = learn([(D['user80'][w][f], FACE[w]) for w in ('grey', 'black') for f in D['user80'][w]])
        out = {}
        for who in ('grey', 'black'):
            start = D['user80'][who].get(str(a.von - 1))
            out[who] = {str(f): P for f, P in run_sequence(range(a.von, a.bis + 1), D['claude99'][who], FACE[who], who, prior, W, a.bilder, start_prev=start).items()}
        json.dump(out, open(a.out, 'w'))
        print('geschrieben', a.out)

if __name__ == '__main__':
    main()


# ================================================================ Markierungen umsetzen
# Markiertes Glied + gezeichneter Strich -> nur dieses Glied wird so gedreht, dass es auf dem Strich liegt.
LIMB_PARAMS = {
    'rumpf': [('torso', None, range(-60, 61, 2)), ('tLen', None, [x / 100 for x in range(-30, 31, 3)])],
    'kopf': [('head', None, range(-90, 91, 3))],
    'vArm_ober': [('vA', 0, range(-180, 180, 3))], 'vArm_unter': [('vA', 1, range(-180, 180, 3))],
    'hArm_ober': [('hA', 0, range(-180, 180, 3))], 'hArm_unter': [('hA', 1, range(-180, 180, 3))],
}
CHAIN = {'vArm': ('neck', 'e1', 'h1'), 'hArm': ('neck', 'e2', 'h2'), 'vBein': ('hip', 'k1', 'f1'), 'hBein': ('hip', 'k2', 'f2')}

def _samples(o, chain):
    pts = []
    for a, b in zip(chain, chain[1:]):
        for t in np.linspace(0, 1, 8): pts.append((o[a][0] + (o[b][0] - o[a][0]) * t, o[a][1] + (o[b][1] - o[a][1]) * t))
    return np.array(pts)

def chamfer(A, B):
    d = np.hypot(A[:, None, 0] - B[None, :, 0], A[:, None, 1] - B[None, :, 1])
    return d.min(1).mean() + d.min(0).mean()

STRETCH = np.array([1, 1.15, 1.3, 1.5, 1.75, 2.0, 2.3, 2.6])

def fit_arm(neck, A, idx, S, step=3):
    """Ganzer Arm (Oberarm, Unterarm, Dehnung) auf den Strich S. idx: markierte Teile (0=ober, 1=unter).
    Auch bei nur 'unter' darf der Oberarm mitgehen (der Unterarm hängt am Ellbogen), kostet aber etwas."""
    u0, f0 = A[0], A[1]; s0 = A[2] if len(A) > 2 else 1.0
    g = np.arange(-180, 180, step, dtype=float)
    U, F, Sg = np.meshgrid(g, g, STRETCH, indexing='ij'); U, F, Sg = U.ravel(), F.ravel(), Sg.ravel()
    r = np.pi / 180
    E = np.stack([neck[0] + np.cos(U * r) * 34 * Sg, neck[1] + np.sin(U * r) * 34 * Sg], 1)
    H = np.stack([E[:, 0] + np.cos(F * r) * 27 * Sg, E[:, 1] + np.sin(F * r) * 27 * Sg], 1)
    N = np.broadcast_to(np.array(neck, float), E.shape)
    t = np.linspace(0, 1, 8)[None, :, None]
    segs = ([(N, E)] if 0 in idx else []) + ([(E, H)] if 1 in idx else [])
    X = np.concatenate([a[:, None] + (b - a)[:, None] * t for a, b in segs], 1)     # (n, m, 2)
    cost = np.empty(len(U))
    for i in range(0, len(U), 4000):
        d = np.hypot(X[i:i+4000, :, None, 0] - S[None, None, :, 0], X[i:i+4000, :, None, 1] - S[None, None, :, 1])
        cost[i:i+4000] = d.min(2).mean(1) + d.min(1).mean(1)
    wd = lambda a, b: np.abs((a - b + 180) % 360 - 180)
    cost += (0.06 if 0 not in idx else 0.01) * wd(U, u0) + (0.06 if 1 not in idx else 0.01) * wd(F, f0)
    cost += 6 * np.abs(Sg - 1)
    j = int(np.argmin(cost)); out = [round(float(U[j])), round(float(F[j]))]
    return out + ([round(float(Sg[j]), 2)] if Sg[j] != 1 else [])

def apply_frame(poses, mark, facings={'grey': 1, 'black': -1}):
    """Alle Markierungen eines Bildes: jedem markierten Glied den passenden Strich zuordnen
    (jeder Strich nur einmal, billigste Zuordnung zuerst), dann umsetzen."""
    strokes = [np.array(s, float) for s in mark.get('striche', [])]
    groups = []
    for w in ('grey', 'black'):
        gs = {}
        for b in mark.get(w, []): gs.setdefault(b.split('_')[0], []).append(b)
        groups += [(w, g, bs) for g, bs in gs.items()]
    trials = {}
    for gi, (w, g, bs) in enumerate(groups):
        for si, S in enumerate(strokes):
            Q, _ = apply_marks(poses[w], facings[w], bs, [S.tolist()])
            o = solve(Q, facings[w])
            seg = CHAIN.get(g, ('hip', 'neck') if g == 'rumpf' else ('neck', 'head'))
            if g.endswith('Arm') and len(bs) == 1: seg = seg[:2] if bs[0].endswith('ober') else seg[1:]
            trials[gi, si] = (chamfer(_samples(o, seg), S), Q)
    out = {w: clone(p) for w, p in poses.items()}; used, done, offen = set(), set(), []
    for (gi, si), (c, Q) in sorted(trials.items(), key=lambda kv: kv[1][0]):
        if gi in done or si in used: continue
        w, g, bs = groups[gi]
        Q2, _ = apply_marks(out[w], facings[w], bs, [strokes[si].tolist()])
        out[w] = Q2; done.add(gi); used.add(si)
    for gi, (w, g, bs) in enumerate(groups):
        if gi not in done: offen.append(f'{w} {g}: kein Strich übrig')
    return out, offen

def apply_marks(P, facing, bones, strokes):
    """bones: markierte Glieder einer Figur; strokes: Soll-Striche des Bildes. Gibt neue Pose + offene Punkte."""
    P = clone(P); offen = []
    groups = {}
    for b in bones: groups.setdefault(b.split('_')[0], []).append(b)
    for g, bs in groups.items():
        o = solve(P, facing)
        chain = CHAIN.get(g, ('hip', 'neck') if g == 'rumpf' else ('neck', 'head'))
        if g in ('vArm', 'hArm'):
            idx = [0] if bs == [g + '_ober'] else [1] if bs == [g + '_unter'] else [0, 1]
            seg = chain if idx == [0, 1] else chain[idx[0]:idx[0] + 2]
        elif g in ('vBein', 'hBein'): seg = chain
        else: seg = chain
        if not strokes: offen.append(f'{g}: markiert, aber kein Strich'); continue
        S0 = _samples(o, seg)
        st = min(strokes, key=lambda s: chamfer(S0, np.array(s, float)))   # nächstliegender Strich
        S = np.array(st, float)
        if g in ('vArm', 'hArm'):
            k = 'vA' if g == 'vArm' else 'hA'
            P[k] = fit_arm(o['neck'], P[k], idx, S)
        elif g in ('vBein', 'hBein'):
            k = 'vB' if g == 'vBein' else 'hB'; best = None
            ys = S[:, 1]; foot = S[np.argmax(ys)]          # unterstes Ende des Strichs = Fuß
            for knee in ('f', 'b'):
                for s in [x / 100 for x in range(50, 131, 5)]:
                    for dx in range(-12, 13, 4):
                        Q = clone(P); Q[k] = dict(Q[k], knee=knee, s=s, foot=[float(foot[0] + dx), float(foot[1])])
                        c = chamfer(_samples(solve(Q, facing), seg), S)
                        if best is None or c < best[0]: best = (c, Q)
            P = best[1]
        else:
            best = None
            for b in bs:
                for k, i, rng in LIMB_PARAMS[b]:
                    for v in rng:
                        Q = clone(P); put(Q, k, i, get(P, k, i) + v)
                        c = chamfer(_samples(solve(Q, facing), seg), S)
                        if best is None or c < best[0]: best = (c, Q)
                    P = best[1]
    return P, offen
