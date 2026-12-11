# Ganze Figur pixelgenau nachziehen (lokale Suche), Startpunkt = Arm-Fit.
import json, sys, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posefit as pf
from armpix import maps, cap, SP
STEPS = [('hip', 0, [-6, -3, 3, 6]), ('hip', 1, [-6, -3, 3, 6]), ('torso', None, [-10, -5, 5, 10]), ('tLen', None, [-.08, -.04, .04, .08]),
         ('head', None, [-20, -10, 10, 20]), ('vA', 0, [-10, -5, 5, 10]), ('vA', 1, [-10, -5, 5, 10]), ('hA', 0, [-10, -5, 5, 10]), ('hA', 1, [-10, -5, 5, 10]),
         ('vB.foot', 0, [-6, -3, 3, 6]), ('vB.foot', 1, [-4, 4]), ('hB.foot', 0, [-6, -3, 3, 6]), ('hB.foot', 1, [-4, 4]),
         ('vB.s', None, [-.06, .06]), ('hB.s', None, [-.06, .06])]
def render(o, X, Y):
    m = (X - o['head'][0]) ** 2 + (Y - o['head'][1]) ** 2 <= 22 ** 2
    for a, b in pf.SEGS: m |= cap(*o[a], *o[b], X, Y)
    return m
def refine(P, who, M, P0, rounds=4, lock=()):
    fc = pf.FACE[who]; T, B = M[who]; P = pf.clone(P)
    hx, hy = P['hip']; Y, X = np.mgrid[int(hy) - 150:int(hy) + 110, int(hx) - 130:int(hx) + 130].astype(float)
    Yi, Xi = np.clip(Y.astype(int), 0, 479), np.clip(X.astype(int), 0, 853); Tl, Bl = T[Yi, Xi], B[Yi, Xi]
    def cost(Q):
        try: R = render(pf.solve(Q, fc), X, Y)
        except Exception: return 1e9
        reg = sum(abs(pf.get(Q, k, i) - pf.get(P0, k, i)) * (30 if k in ('tLen', 'vB.s', 'hB.s') else 0.08) for k, i, _ in STEPS if k != 'head')
        return (R & Bl).sum() + (Tl & ~R).sum() + 4 * reg
    c = cost(P)
    for _ in range(rounds):
        for k, i, dv in STEPS:
            if k in lock: continue
            for v in dv:
                Q = pf.clone(P); pf.put(Q, k, i, pf.get(P, k, i) + v); cq = cost(Q)
                if cq < c: P, c = Q, cq
        for leg in ('vB', 'hB'):
            Q = pf.clone(P); Q[leg] = dict(Q[leg], knee='b' if Q[leg]['knee'] == 'f' else 'f'); cq = cost(Q)
            if cq < c: P, c = Q, cq
    return P
if __name__ == '__main__':
    K = json.load(open(SP + 'ap99.json')); U = json.load(open(SP + 'u99.json')); out = {'grey': {}, 'black': {}}
    for f in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        M, _ = maps(f)
        for who in ('grey', 'black'):
            MK = json.load(open(SP + 'marks99.json'))
            lk = {('vA' if b.startswith('vArm') else 'hA') for b in MK.get(str(f), {}).get(who, []) if 'Arm' in b}
            out[who][str(f)] = refine(K[who][str(f)], who, M, K[who][str(f)], lock=lk)
        print(f, flush=True)
    json.dump(out, open(SP + f'bodypix_{sys.argv[1]}.json', 'w'))
