// ---------------------------------------------------------------
// Stickfigur-Rig – wie in Stick Nodes / Pivot
//
// Eine Pose wird nicht als Punkte gespeichert, sondern so, wie ein Animator sie stellt:
//   hip    [x, y]       Position der Hüfte
//   torso  Grad         Richtung Hüfte -> Hals   (-90 = aufrecht, 0 = rechts, 180 = links, 90 = unten)
//   tLen   Faktor       Rumpf stauchen/strecken (Squash & Stretch), 1 = normal
//   head   Grad         Richtung Hals -> Kopf
//   vA/hA  [ober, unter] vorderer / hinterer Arm: absolute Winkel von Ober- und Unterarm, optional 3. Wert = Stretch
//   vB/hB  {foot:[x,y], knee:'f'|'b', s}  vorderes / hinteres Bein: Fuß steht fest (IK),
//          Knie zeigt in Blickrichtung ('f') oder nach hinten ('b'), s = Verkürzung (angezogenes Bein)
// "vorn" heißt immer: auf der Seite des Gegners.
// ---------------------------------------------------------------
const RIG = { torso: 62, head: 22, upper: 34, fore: 27, thigh: 43, shin: 43 };
const D2R = Math.PI / 180;
const wrapD = a => { while (a > 180) a -= 360; while (a < -180) a += 360; return a; };
const at = (p, deg, l) => [p[0] + Math.cos(deg*D2R)*l, p[1] + Math.sin(deg*D2R)*l];

// Pose -> Punkte für Zeichnen
function solvePose(P, facing) {
  const o = { hip: P.hip };
  o.neck = at(P.hip, P.torso, RIG.torso * (P.tLen || 1));
  o.head = at(o.neck, P.head, RIG.head);
  for (const [k, e, h] of [['vA','e1','h1'], ['hA','e2','h2']]) {
    const [u, f, s = 1] = P[k];
    o[e] = at(o.neck, u, RIG.upper * s);
    o[h] = at(o[e], f, RIG.fore * s);
  }
  for (const [k, kn, ft] of [['vB','k1','f1'], ['hB','k2','f2']]) {
    const L = P[k], sc = L.s || 1;
    const th = RIG.thigh * sc, sh = RIG.shin * sc;
    const v = [L.foot[0] - P.hip[0], L.foot[1] - P.hip[1]];
    const d = Math.hypot(v[0], v[1]);
    const st = Math.max(1, d / (th + sh - 0.5));            // zu weit: Bein streckt sich minimal
    const a = Math.acos(Math.max(-1, Math.min(1, ((th*st)**2 + d*d - (sh*st)**2) / (2*th*st*d))));
    const base = Math.atan2(v[1], v[0]);
    const c1 = at(P.hip, (base + a) / D2R, th*st), c2 = at(P.hip, (base - a) / D2R, th*st);
    // welches der beiden Knie zeigt in Blickrichtung?
    const mid = [(P.hip[0] + L.foot[0]) / 2, (P.hip[1] + L.foot[1]) / 2];
    const score = c => (c[0] - mid[0]) * facing - (Math.abs(v[0]) > Math.abs(v[1]) ? (c[1] - mid[1]) * 0.5 : 0);
    const fwd = score(c1) > score(c2) ? c1 : c2, back = fwd === c1 ? c2 : c1;
    o[kn] = L.knee === 'f' ? fwd : back;
    o[ft] = L.foot;
  }
  return o;
}

// Zwischen zwei Posen: Winkel drehen (kürzester Weg, außer 'dir' erzwingt Richtung), Positionen schieben
function lerpPose(A, B, t, opts = {}) {
  const L = (a, b) => a + (b - a) * t;
  const LA = (a, b, key) => {
    let d = wrapD(b - a);
    if (opts.spin && opts.spin[key]) d = opts.spin[key] > 0 ? (d < 0 ? d + 360 : d) : (d > 0 ? d - 360 : d);
    return a + d * t;
  };
  const leg = (a, b, key) => {
    const dist = Math.hypot(b.foot[0] - a.foot[0], b.foot[1] - a.foot[1]);
    const lift = dist > 8 ? Math.sin(Math.PI * t) * Math.min(16, dist * 0.3) : 0;   // Schritt: Fuß hebt ab
    return { foot: [L(a.foot[0], b.foot[0]), L(a.foot[1], b.foot[1]) - lift],
             knee: t < 0.5 ? a.knee : b.knee, s: L(a.s || 1, b.s || 1) };
  };
  return {
    hip: [L(A.hip[0], B.hip[0]), L(A.hip[1], B.hip[1])],
    torso: LA(A.torso, B.torso, 'torso'), tLen: L(A.tLen || 1, B.tLen || 1),
    head: LA(A.head, B.head, 'head'),
    vA: [LA(A.vA[0], B.vA[0], 'vA0'), LA(A.vA[1], B.vA[1], 'vA1'), L(A.vA[2] || 1, B.vA[2] || 1)],
    hA: [LA(A.hA[0], B.hA[0], 'hA0'), LA(A.hA[1], B.hA[1], 'hA1'), L(A.hA[2] || 1, B.hA[2] || 1)],
    vB: leg(A.vB, B.vB), hB: leg(A.hB, B.hB),
  };
}

// Zeichnen im Stil des Originals:
//  - Knochen fast gerade, aber Knie und Ellbogen sind rund statt spitz geknickt
//    (Rundung mit festem Radius, dazu ein Hauch Biegung in den Knochen)
//  - kleine Fußballen, die in Blickrichtung zeigen
//  - etwas kräftigerer Strich
const STYLE = { line: 14.5, head: 22, foot: [8.5, 7], curve: true, radius: 24, bow: 0.2 };
function bend(ctx, A, B, C) {
  ctx.moveTo(...A);
  if (!STYLE.curve) { ctx.lineTo(...B); ctx.lineTo(...C); return; }
  // Gelenk etwas nach außen schieben (leichte Biegung), dann mit Radius abrunden
  const m = [(A[0]+C[0])/2, (A[1]+C[1])/2], J = [B[0] + (B[0]-m[0])*STYLE.bow, B[1] + (B[1]-m[1])*STYLE.bow];
  const la = Math.hypot(J[0]-A[0], J[1]-A[1]), lc = Math.hypot(C[0]-J[0], C[1]-J[1]);
  // bei spitzem Gelenkwinkel (Arm ganz eingeklappt) Radius so begrenzen, dass die Rundung auf den Knochen bleibt
  const ua = [(A[0]-J[0])/la, (A[1]-J[1])/la], uc = [(C[0]-J[0])/lc, (C[1]-J[1])/lc];
  const th = Math.acos(Math.max(-1, Math.min(1, ua[0]*uc[0] + ua[1]*uc[1])));
  const r = Math.min(STYLE.radius, Math.tan(th/2) * Math.min(la, lc) * 0.45);
  if (r < 0.5 || !isFinite(r)) ctx.lineTo(...J); else ctx.arcTo(J[0], J[1], C[0], C[1], r);
  ctx.lineTo(...C);
}
function drawStick(ctx, p, color, alpha = 1, facing) {
  ctx.save();
  ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.fillStyle = color;
  ctx.lineWidth = STYLE.line; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(...p.neck); ctx.lineTo(...p.hip); ctx.stroke();
  for (const c of [['neck','e1','h1'], ['neck','e2','h2'], ['hip','k1','f1'], ['hip','k2','f2']]) {
    ctx.beginPath(); bend(ctx, p[c[0]], p[c[1]], p[c[2]]); ctx.stroke();
  }
  // Fußballen: kleine Ellipse, leicht nach vorn (Richtung Knie bzw. Blickrichtung) versetzt
  const fx = facing || Math.sign((p.head[0] - p.hip[0]) || 1);
  for (const [k, f] of [['k1','f1'], ['k2','f2']]) {
    const F = p[f];
    ctx.beginPath(); ctx.ellipse(F[0] + fx*3, F[1] + 0.5, STYLE.foot[0], STYLE.foot[1], 0, 0, Math.PI*2); ctx.fill();
  }
  ctx.beginPath(); ctx.arc(p.head[0], p.head[1], STYLE.head, 0, Math.PI*2); ctx.fill();
  ctx.restore();
}

// Rig-Linien zum Prüfen: vorderer Arm/Bein gelb, hinterer cyan
function drawBones(ctx, p) {
  ctx.save(); ctx.lineWidth = 2.5; ctx.lineCap = 'round';
  const seg = (a, b, c) => { ctx.strokeStyle = c; ctx.beginPath(); ctx.moveTo(...p[a]); ctx.lineTo(...p[b]); ctx.stroke(); };
  seg('neck','hip','#fff'); seg('neck','head','#fff');
  seg('neck','e1','#ffd400'); seg('e1','h1','#ffd400'); seg('hip','k1','#ffd400'); seg('k1','f1','#ffd400');
  seg('neck','e2','#00e5ff'); seg('e2','h2','#00e5ff'); seg('hip','k2','#00e5ff'); seg('k2','f2','#00e5ff');
  ctx.restore();
}

if (typeof module !== 'undefined') module.exports = { RIG, STYLE, solvePose, lerpPose, drawStick, drawBones };
