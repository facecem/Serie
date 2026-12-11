# Arme pixelgenau ans Original: Rest der Figur fest, je Arm (Oberarm, Unterarm) Gitter-Suche.
# Kosten = Arm über Hintergrund (falsch) - Arm über eigener Figurfarbe außerhalb des Rests (richtig) + kleine Änderungsstrafe.
import json, os, sys, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posefit as pf
SP = os.environ.get('ARBEIT', '.') + '/'   # Ordner mit all/fNNN.png, u99.json, marks99.json
def maps(f):
    g = np.asarray(Image.open(SP + f'all/f{f:03d}.png').convert('L')).astype(int)
    bg = (np.abs(g - 190) <= 8) | ((g >= 138) & (g <= 160))
    return {'grey': ((g > 60) & (g < 130), bg), 'black': (g < 45, bg | ((g > 60) & (g < 130) & False))}, g
def cap(ax, ay, bx, by, X, Y, r=7.5):
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy or 1e-6
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1)
    return (X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2 <= r * r
def fit_fig(P, who, f, M, other_mask_fn=None, step=5, rounds=2, wchg=0.6, lock=()):
    fc = pf.FACE[who]; T, B = M[who]
    P = pf.clone(P)
    o = pf.solve(P, fc); nx, ny = o['neck']
    x0, y0 = int(nx - 100), int(ny - 100)
    Y, X = np.mgrid[y0:y0 + 200, x0:x0 + 200].astype(float)
    Yi, Xi = np.clip(Y.astype(int), 0, 479), np.clip(X.astype(int), 0, 853)
    Tl, Bl = T[Yi, Xi], B[Yi, Xi]
    for _ in range(rounds):
        for k, e, h, oe, oh in (('vA', 'e1', 'h1', 'e2', 'h2'), ('hA', 'e2', 'h2', 'e1', 'h1')):
            if k in lock: continue
            o = pf.solve(P, fc)
            R0 = np.zeros_like(Tl)
            for a, b in pf.SEGS:
                if a == 'neck' and b in (e,) or a == e: continue
                R0 |= cap(*o[a], *o[b], X, Y)
            R0 |= (X - o['head'][0]) ** 2 + (Y - o['head'][1]) ** 2 <= 22 ** 2
            good, bad = Tl & ~R0, Bl & ~R0
            s = P[k][2] if len(P[k]) > 2 else 1
            u0, f0 = P[k][0], P[k][1]; best = None
            for u in range(-180, 180, step):
                ex, ey = nx + np.cos(np.radians(u)) * 34 * s, ny + np.sin(np.radians(u)) * 34 * s
                cu = cap(nx, ny, ex, ey, X, Y)
                for fo in range(-180, 180, step):
                    hx, hy = ex + np.cos(np.radians(fo)) * 27 * s, ey + np.sin(np.radians(fo)) * 27 * s
                    A = cu | cap(ex, ey, hx, hy, X, Y)
                    c = 1.0 * (A & bad).sum() - (A & good).sum()
                    c += wchg * (abs(pf.wrap(u - u0)) + abs(pf.wrap(fo - f0))) / 10
                    if best is None or c < best[0]: best = (c, u, fo)
            # Feinsuche
            _, ub, fb = best
            for u in range(ub - 4, ub + 5, 2):
                ex, ey = nx + np.cos(np.radians(u)) * 34 * s, ny + np.sin(np.radians(u)) * 34 * s
                cu = cap(nx, ny, ex, ey, X, Y)
                for fo in range(fb - 4, fb + 5, 2):
                    hx, hy = ex + np.cos(np.radians(fo)) * 27 * s, ey + np.sin(np.radians(fo)) * 27 * s
                    A = cu | cap(ex, ey, hx, hy, X, Y)
                    c = 1.0 * (A & bad).sum() - (A & good).sum() + wchg * (abs(pf.wrap(u - u0)) + abs(pf.wrap(fo - f0))) / 10
                    if c < best[0]: best = (c, u, fo)
            P[k] = [int(pf.wrap(best[1])), int(pf.wrap(best[2]))] + P[k][2:]
    return P
if __name__ == '__main__':
    MK = json.load(open(SP + 'marks99.json'))
    lockof = lambda f, w: {('vA' if b.startswith('vArm') else 'hA') for b in MK.get(str(f), {}).get(w, []) if 'Arm' in b}
    K = json.load(open(SP + 'u99.json')); out = {'grey': {}, 'black': {}}
    for f in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        M, _ = maps(f)
        for who in ('grey', 'black'):
            P = fit_fig(K[who][str(f)], who, f, M, lock=lockof(f, who))
            out[who][str(f)] = P
            print(f, who, K[who][str(f)]['vA'], '->', P['vA'], K[who][str(f)]['hA'], '->', P['hA'], flush=True)
    json.dump(out, open(SP + f'armpix_{sys.argv[1]}.json', 'w'))
