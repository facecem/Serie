// ---------------------------------------------------------------
// Studie 03 – Choreografie-Engine für einen 3-Minuten-Kampf auf Einsern
//
// Idee: Keine Move-Bibliothek mit fertigen Posen. Jeder Schlag wird beim Aufruf NEU posiert:
//  - Fäuste und Füße zielen per IK auf den echten Kopf/Körper des Gegners in diesem Moment
//  - Winkel, Höhe, Ausholweite und Timing bekommen pro Ausführung eigene Werte (Zufall mit festem Seed)
//  - die Reaktion des Getroffenen hängt von Treffer-Stelle, Richtung und Wucht ab
// Danach wird jedes einzelne Bild aus den Keys berechnet (Spacing + Overlap) -> alles auf Einsern.
//
// Koordinaten: Posen werden "lokal" gebaut, als würde die Figur nach rechts schauen.
// Für Schwarz (schaut nach links) werden sie gespiegelt (x -> -x, Winkel a -> 180 - a).
// ---------------------------------------------------------------
const R = require('../studie-01-erste-schlaege/rig.js');
const D = Math.PI / 180;
const wrap = a => { while (a > 180) a -= 360; while (a < -180) a += 360; return a; };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const GROUND = 369;

// ---------- Zufall mit festem Seed (gleiche Datei -> gleicher Film) ----------
let seed = 20261211;
function rnd() { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
const rr = (a, b) => a + (b - a) * rnd();
const ri = (a, b) => Math.round(rr(a, b));
const pick = arr => arr[Math.floor(rnd() * arr.length)];
const jit = v => v + rr(-1, 1);

// ---------- Posen-Werkzeug (lokal, Blick nach rechts, Anker = Mitte zwischen den Füßen bei x = 0) ----------
const clone = o => JSON.parse(JSON.stringify(o));
function guard(o = {}) {
  const c = o.c || 0, w = o.w || 0, j = o.j || 0, h = o.h || 0;
  return { hip: [h, 306 + c], torso: -78 + j, tLen: .85, head: -62 + j * 1.5,
    vA: [45 + j, -75 - j], hA: [85 - j, -50 + j],
    vB: { foot: [54 + w, GROUND], knee: 'f' }, hB: { foot: [-67 - w, GROUND], knee: 'b' } };
}
const neckL = P => [P.hip[0] + Math.cos(P.torso * D) * 62 * (P.tLen || 1), P.hip[1] + Math.sin(P.torso * D) * 62 * (P.tLen || 1)];
const headL = P => { const n = neckL(P); return [n[0] + Math.cos(P.head * D) * 22, n[1] + Math.sin(P.head * D) * 22]; };
// Arm-IK: Hand an einen Punkt bringen, Ellbogen unten oder oben, notfalls etwas strecken
function armTo(P, tg, elbow = 'down', maxS = 1.16) {
  const n = neckL(P), dx = tg[0] - n[0], dy = tg[1] - n[1], d = Math.hypot(dx, dy) || 1;
  const s = clamp(d / 60, 1, maxS), l1 = 34 * s, l2 = 27 * s, dd = Math.min(d, l1 + l2 - .3);
  const base = Math.atan2(dy, dx), a = Math.acos(clamp((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1));
  const up = base + (elbow === 'down' ? a : -a), e = [n[0] + Math.cos(up) * l1, n[1] + Math.sin(up) * l1];
  const fore = Math.atan2(tg[1] - e[1], tg[0] - e[0]);
  return [Math.round(up / D), Math.round(fore / D), Math.round(s * 100) / 100];
}
// Bein-Ziel: Fuß maximal so weit, wie das Bein reicht (sonst Fuß an der Reichweitengrenze)
function legTo(P, tg, reach = 86) {
  const dx = tg[0] - P.hip[0], dy = tg[1] - P.hip[1], d = Math.hypot(dx, dy) || 1;
  const k = Math.min(1, reach / d); return [Math.round(P.hip[0] + dx * k), Math.round(P.hip[1] + dy * k)];
}

// ---------- Welt ----------
function wa(a, face) { return face > 0 ? a : wrap(180 - a); }
function toWorld(P, x, face) {
  const leg = L => { const o = { foot: [x + L.foot[0] * face, L.foot[1]], knee: L.knee }; if (L.s && L.s !== 1) o.s = L.s; return o; };
  const arm = A => [wa(A[0], face), wa(A[1], face), A[2] || 1];
  const o = { hip: [x + P.hip[0] * face, P.hip[1]], torso: wa(P.torso, face), tLen: P.tLen || .85, head: wa(P.head, face),
    vA: arm(P.vA), hA: arm(P.hA), vB: leg(P.vB), hB: leg(P.hB) };
  if (P.spin) o.spin = P.spin;
  return o;
}
function toLocal(pt, F) { return [(pt[0] - F.x) * F.face, pt[1]]; }
function toWorldPt(pt, F) { return [F.x + pt[0] * F.face, pt[1]]; }

const W = {
  grey:  { name: 'grey',  x: 250, face: 1,  cur: guard(), keys: [], down: false },
  black: { name: 'black', x: 600, face: -1, cur: guard(), keys: [], down: false },
};
const other = who => who === 'grey' ? 'black' : 'grey';
let T = 1;                                 // Cursor: aktuelles Bild
const FX = [], SHAKE = {}, IMPACT = {}, PUNCH = {}, NOSMEAR = { grey: new Set(), black: new Set() }, MARKS = [];

// Key setzen: P lokal, ease = wie die Bilder VOR diesem Key auf ihn zulaufen
function K(who, f, P, o = {}) {
  const F = W[who]; if (o.x != null) F.x = o.x;
  F.cur = clone(P); f = Math.round(f);
  const k = { f, P: toWorld(P, F.x, F.face), L: clone(P), x: F.x, ease: o.ease || 'io', lag: o.lag || null };
  const i = F.keys.findIndex(q => q.f === f); if (i >= 0) F.keys[i] = k; else F.keys.push(k);
}
// alles nach Bild f verwerfen (eine neue Aktion übernimmt), Zustand auf den letzten Key zurücksetzen
function cut(who, f) {
  const F = W[who]; F.keys = F.keys.filter(k => k.f <= f);
  const l = F.keys.reduce((a, k) => (!a || k.f > a.f) ? k : a, null);
  if (l) { F.cur = clone(l.L); F.x = l.x; }
}
const lastKey = who => W[who].keys.reduce((a, k) => k.f > a.f ? k : a, { f: 0 });
// Abstand der Anker; Grau bleibt links
const gap = () => W.black.x - W.grey.x;

function fx(f, type, o) { FX.push(Object.assign({ f: [Math.round(f), Math.round(f + (o.dur || 1) - 1)], type }, o)); }
function shake(f, a, n = 3) { for (let i = 0; i < n; i++) SHAKE[Math.round(f + i)] = Math.max(SHAKE[Math.round(f + i)] || 0, a * (1 - i / n)); }
function punch(f, z, n = 8) { for (let i = 0; i < n; i++) PUNCH[Math.round(f + i)] = Math.max(PUNCH[Math.round(f + i)] || 0, z * Math.pow(1 - i / n, 2)); }
function impact(f, n = 1) { for (let i = 0; i < n; i++) IMPACT[Math.round(f + i)] = 1; }
function mark(text) { MARKS.push({ f: T, text }); }

// ---------- Ruhe / Bewegung ----------
// Beide wippen gegenphasig in der Deckung (kein Bild steht still)
function idle(n, o = {}) {
  for (const w of ['grey', 'black']) if (!W[w].down) cut(w, T);
  const per = o.per || ri(7, 10), end = T + n;
  // zu nah? beide gehen auseinander (Abstand der Anker ~185–200)
  const g0 = gap(), want = o.want || ri(185, 200);
  if (g0 < want - 12 && !W.grey.down && !W.black.down && n >= 6) {
    const d = (want - g0) / 2, m = Math.min(n, ri(6, 9));
    for (const who of ['grey', 'black']) { const F = W[who]; const P = guard({ c: rr(1, 4), j: rr(-2, 2) }); K(who, T + m, P, { x: F.x - d * F.face, ease: 'io' }); }
    T += m; n -= m;
  }
  const end2 = T + n;
  for (const who of ['grey', 'black']) {
    if (W[who].down) continue;
    const ph = who === 'grey' ? 0 : 1;
    for (let f = T + per, i = 1; f <= end2; f += per, i++) K(who, f, guard({ c: ((i + ph) % 2) * rr(2, 5), j: rr(-2, 2), w: o.w || 0 }));
  }
  T = end2;
}
function step(who, dx, n = 6, o = {}) {        // dx lokal: + = auf den Gegner zu
  cut(who, T); const F = W[who], P = guard({ c: rr(0, 4), j: rr(-3, 3) });
  const mid = clone(P); mid.hip[0] += dx * .15; mid.torso += dx > 0 ? -5 : 5;
  K(who, T + Math.round(n * .45), mid, { ease: 'io' });
  K(who, T + n, P, { x: F.x + dx * F.face, ease: 'io' });
  if (!o.keep) T += n;
}
function dash(who, dx, n = 7) {                // schneller Sprint: tiefer Vorlage-Lauf
  cut(who, T); dx = Math.min(dx, gap() - 190); if (dx < 20) return; const F = W[who], x0 = F.x, steps = Math.max(2, Math.round(Math.abs(dx) / 55));
  for (let i = 1; i <= steps; i++) {
    const P = { hip: [8, 312], torso: -55, tLen: .86, head: -40, vA: [120, -150], hA: [150, 175],
      vB: { foot: i % 2 ? [40, GROUND] : [-30, 350], knee: 'f', s: i % 2 ? 1 : .8 }, hB: { foot: i % 2 ? [-40, 350] : [30, GROUND], knee: 'b', s: i % 2 ? .8 : 1 } };
    K(who, T + Math.round(n * i / steps), P, { x: x0 + dx * F.face * i / steps, ease: 'lin' });
  }
  fx(T + n, 'cloud', { x: F.x - 30 * F.face, y: GROUND, r: 18, n: 6, dur: 7 });
  T += n;
}

// ---------- Ziele am Gegner (Welt) ----------
function targetPt(defWho, where, P = W[defWho].cur) {
  const F = W[defWho], Pw = toWorld(P, F.x, F.face), S = R.solvePose(Pw, F.face);
  const side = -F.face;                       // Seite, die zum Angreifer zeigt
  if (where === 'head') return [S.head[0] + side * 18, S.head[1] + rr(-4, 6)];
  if (where === 'chin') return [S.head[0] + side * 12, S.head[1] + 16];
  if (where === 'body') { const m = [lerp(S.hip[0], S.neck[0], .55), lerp(S.hip[1], S.neck[1], .55)]; return [m[0] + side * 8, m[1]]; }
  if (where === 'legs') return [Math.min(S.f1[0], S.f2[0]) * (side < 0 ? 0 : 1) + Math.max(S.f1[0], S.f2[0]) * (side < 0 ? 1 : 0) + side * 4, GROUND - 14];
  return S.head;
}

// ---------- Angriffs-Posen (lokal) ----------
// jede Funktion liefert { wind, hit, follow } und welches Glied trifft
function buildStrike(type, A, tgL, pw) {
  const g = A.cur && A.cur.hip ? guard({ j: rr(-3, 3) }) : guard();
  const P = (o) => Object.assign(clone(g), o);
  const fwd = tgL[0];
  switch (type) {
    case 'jab': {
      const wind = P({ hip: [rr(-4, 2), 308], torso: rr(-82, -78), vA: [rr(55, 70), rr(-95, -80)] });
      const hit = P({ hip: [clamp(fwd - 125, 8, 40), 305], torso: rr(-70, -64), head: rr(-56, -50) }); hit.vA = armTo(hit, tgL, 'down');
      const follow = P({ hip: [hit.hip[0] * .7, 306], torso: -72 }); follow.vA = [rr(20, 35), rr(-70, -55)];
      return { wind, hit, follow, limb: 'vA', w: ri(2, 3), s: 2 };
    }
    case 'cross': {
      const wind = P({ hip: [rr(-12, -6), 309], torso: rr(-88, -84), hA: [rr(100, 115), rr(-75, -60)] });
      const hit = P({ hip: [clamp(fwd - 118, 18, 48), 304], torso: rr(-64, -58), head: -42, vA: [rr(95, 110), rr(-85, -70)] });
      hit.hB.foot = [-60, GROUND - 4]; hit.hA = armTo(hit, tgL, 'down');
      const follow = P({ hip: [hit.hip[0] * .8, 305], torso: -66, head: -46 }); follow.hA = [rr(10, 25), rr(-40, -25), 1.02];
      return { wind, hit, follow, limb: 'hA', w: ri(3, 4), s: 2 };
    }
    case 'hook': {
      const wind = P({ hip: [rr(-6, 0), 308], torso: rr(-90, -86), head: -66, vA: [rr(60, 75), rr(-135, -120)] });
      const hit = P({ hip: [clamp(fwd - 112, 12, 40), 306], torso: rr(-66, -60), head: -48 }); hit.vA = armTo(hit, tgL, 'up');
      const follow = P({ hip: [hit.hip[0], 306], torso: -64 }); follow.vA = [rr(-40, -25), rr(-175, -160)];
      return { wind, hit, follow, limb: 'vA', w: ri(3, 5), s: 2 };
    }
    case 'upper': {
      const wind = P({ hip: [rr(0, 8), 326], torso: rr(-70, -64), tLen: .8, head: -45, hA: [rr(105, 115), rr(-30, -10)] });
      const hit = P({ hip: [clamp(fwd - 100, 14, 42), 304], torso: rr(-84, -78), tLen: .92, head: -62 }); hit.hA = armTo(hit, tgL, 'down');
      hit.hB.foot = [-58, GROUND - 5];
      const follow = P({ hip: [hit.hip[0], 300], torso: -86, tLen: .93 }); follow.hA = [rr(-75, -60), rr(-100, -90), 1.04];
      return { wind, hit, follow, limb: 'hA', w: ri(4, 5), s: 2 };
    }
    case 'body': {
      const wind = P({ hip: [rr(4, 10), 322], torso: -60, tLen: .8, head: -34, vA: [rr(105, 115), rr(15, 30)] });
      const hit = P({ hip: [clamp(fwd - 105, 16, 44), 318], torso: rr(-62, -56), tLen: .84, head: -38 }); hit.vA = armTo(hit, tgL, 'down');
      hit.vB.foot = [70, GROUND];
      const follow = P({ hip: [hit.hip[0], 316], torso: -60, tLen: .84 }); follow.vA = clone(hit.vA);
      return { wind, hit, follow, limb: 'vA', w: ri(3, 4), s: 2 };
    }
    case 'elbow': {
      const wind = P({ hip: [rr(-4, 2), 308], torso: -88, hA: [rr(150, 170), rr(-40, -20)] });
      const hit = P({ hip: [clamp(fwd - 90, 20, 56), 306], torso: rr(-64, -58), head: -46 });
      const n = neckL(hit), a = Math.atan2(tgL[1] - n[1], tgL[0] - n[0]) / D;
      hit.hA = [Math.round(a), Math.round(a - 165), 1.05];
      const follow = P({ hip: [hit.hip[0] * .8, 306], torso: -64 }); follow.hA = [Math.round(a - 20), Math.round(a - 180)];
      return { wind, hit, follow, limb: 'hA', w: ri(3, 4), s: 1 };
    }
    case 'front': {             // Front-Kick mit dem vorderen Bein
      const wind = P({ hip: [rr(-12, -6), 302], torso: -96, head: -74 }); wind.vB = { foot: [24, 322], knee: 'f', s: .72 };
      const hit = P({ hip: [rr(-6, 4), 300], torso: rr(-112, -104), head: -80, vA: [rr(70, 90), rr(-110, -95)], hA: [rr(110, 130), rr(-80, -60)] });
      hit.vB = { foot: legTo(hit, tgL, 85), knee: 'f' }; hit.hB.foot = [-50, GROUND];
      const follow = clone(wind);
      return { wind, hit, follow, limb: 'vB', w: ri(3, 4), s: 2 };
    }
    case 'round': {             // Roundhouse mit dem hinteren Bein, Kopf- oder Körperhöhe
      const wind = P({ hip: [rr(4, 10), 304], torso: -100, head: -70, vA: [rr(80, 100), rr(-100, -85)], hA: [rr(150, 170), rr(150, 175)] });
      wind.hB = { foot: [-8, 318], knee: 'f', s: .7 }; wind.vB.foot = [40, GROUND];
      const hit = P({ hip: [rr(4, 12), 298], torso: rr(-150, -138), tLen: .88, head: rr(-110, -95), vA: [rr(150, 170), rr(110, 140)], hA: [rr(100, 120), rr(-60, -30)] });
      hit.vB = { foot: [30, GROUND], knee: 'f' }; hit.hB = { foot: legTo(hit, tgL, 87), knee: 'b' };
      const follow = clone(wind); follow.torso = -110; follow.hB = { foot: [30, 322], knee: 'f', s: .7 };
      return { wind, hit, follow, limb: 'hB', w: ri(4, 6), s: 2 };
    }
    case 'side': {              // Seit-/Dreh-Tritt: kompaktes Knie, Bein wie ein Kolben
      const wind = P({ hip: [rr(-8, 0), 300], torso: rr(-118, -110), head: -40, vA: [rr(95, 105), rr(-80, -70)], hA: [rr(75, 85), rr(-110, -100)] });
      wind.hB = { foot: [8, 310], knee: 'f', s: .8 }; wind.vB.foot = [0, GROUND];
      const hit = P({ hip: [rr(4, 12), 292], torso: rr(-142, -134), tLen: .9, head: rr(-34, -26), vA: [rr(75, 85), rr(-135, -125)], hA: [rr(50, 60), rr(-155, -145)] });
      hit.vB = { foot: [-8, GROUND], knee: 'f' }; hit.hB = { foot: legTo(hit, tgL, 88), knee: 'b' };
      const follow = clone(wind);
      return { wind, hit, follow, limb: 'hB', w: ri(4, 6), s: 2 };
    }
    case 'knee': {
      const wind = P({ hip: [rr(4, 10), 306], torso: -84, vA: [rr(10, 30), rr(-60, -40), 1.05], hA: [rr(0, 20), rr(-50, -30), 1.05] });
      const hit = P({ hip: [clamp(fwd - 46, 20, 70), 300], torso: rr(-112, -100), head: -60, vA: [rr(10, 25), rr(60, 80)], hA: [rr(0, 15), rr(60, 85)] });
      hit.hB = { foot: [hit.hip[0] + 6, 334], knee: 'f', s: .62 }; hit.vB.foot = [hit.hip[0] - 6, GROUND];
      const follow = clone(wind);
      return { wind, hit, follow, limb: 'hB', w: ri(3, 4), s: 2, kneeHit: true };
    }
    case 'sweep': {
      const wind = P({ hip: [rr(-6, 0), 336], torso: rr(-60, -50), tLen: .8, head: -30, vA: [rr(90, 100), rr(80, 100)], hA: [rr(140, 160), rr(100, 120)] });
      wind.hB = { foot: [-60, GROUND], knee: 'b' }; wind.vB = { foot: [30, GROUND], knee: 'f', s: .7 };
      const hit = P({ hip: [rr(-4, 4), 346], torso: rr(-150, -140), tLen: .8, head: -100, vA: [rr(100, 115), rr(95, 110)], hA: [rr(150, 165), rr(110, 130)] });
      hit.vB = { foot: [-6, GROUND], knee: 'f', s: .6 }; hit.hB = { foot: [Math.min(90, tgL[0]), GROUND - 6], knee: 'b' };
      const follow = clone(wind);
      return { wind, hit, follow, limb: 'hB', w: ri(3, 4), s: 2, low: true };
    }
    case 'backfist': {          // Dreh-Backfist
      const wind = P({ hip: [rr(-6, 0), 306], torso: rr(-110, -100), head: -40, hA: [rr(150, 170), rr(170, 185)], vA: [rr(120, 140), rr(-160, -140)] });
      wind.spin = { torso: -1 };
      const hit = P({ hip: [clamp(fwd - 115, 10, 40), 304], torso: rr(-72, -64), head: -50 }); hit.hA = armTo(hit, tgL, 'up');
      const follow = P({ hip: [hit.hip[0], 305], torso: -70 }); follow.hA = [rr(-30, -15), rr(-20, 0)];
      return { wind, hit, follow, limb: 'hA', w: ri(5, 6), s: 2 };
    }
  }
}

// ---------- Reaktionen (lokal, Blick zum Angreifer) ----------
function reactPose(where, pw, F) {
  const g = guard();
  if (where === 'block') {
    const P = Object.assign(clone(g), { hip: [-rr(4, 8) * pw, 310], torso: rr(-96, -88), head: rr(-80, -72), vA: [rr(15, 30), rr(-100, -90)], hA: [rr(35, 50), rr(-105, -95)] });
    return P;
  }
  if (where === 'blockLow') return Object.assign(clone(g), { hip: [-6 * pw, 318], torso: -72, tLen: .82, head: -55, vA: [rr(70, 85), rr(20, 40)], hA: [rr(80, 95), rr(0, 20)] });
  if (where === 'body') {
    const P = Object.assign(clone(g), { hip: [-rr(10, 16) * pw, 314], torso: rr(-52, -44), tLen: .8, head: rr(5, 20), vA: [rr(95, 110), rr(160, 175)], hA: [rr(70, 85), rr(170, 185)] });
    P.vB.foot = [44, GROUND]; return P;
  }
  // Kopf: Kopf schnappt zurück, Schultern folgen, Arme fliegen
  const P = Object.assign(clone(g), { hip: [-rr(8, 14) * pw, 302 - pw * 2], torso: -96 - pw * rr(6, 10), tLen: .88, head: -120 - pw * rr(12, 18),
    vA: [rr(130, 160), rr(-140, -110)], hA: [rr(60, 90), rr(-150, -120)] });
  return P;
}
// Liegen (lokal): auf dem Rücken, Kopf vom Angreifer weg
function lying(o = {}) {
  return { hip: [0, 356], torso: 182 + rr(-3, 3), tLen: .9, head: 180 + rr(-6, 6), vA: [rr(-170, -150), rr(170, 190)], hA: [rr(150, 170), rr(170, 185)],
    vB: { foot: [rr(82, 86), 364], knee: 'f' }, hB: { foot: [rr(80, 84), 350], knee: 'f' } };
}

// ---------- Angriff ----------
// result: hit | block | slip | duck | jump | parry
function strike(atk, type, where, result = 'hit', pw = 1, o = {}) {
  const A = W[atk], dw = other(atk), Dd = W[dw];
  const t0 = T;
  const reeling = lastKey(dw).f >= t0 - 3 && Dd.cur && Dd.cur.torso < -88;
  cut(atk, t0); cut(dw, t0);
  // Treffpunkt aus der Pose, die der Verteidiger im Kontaktbild hat (taumelt er noch, dann aus dieser)
  const defBase = guard({ j: rr(-2, 2) });
  let defAt = reeling ? clone(Dd.cur) : defBase;
  if (result === 'block') defAt = reactPose(where === 'body' || where === 'legs' ? 'blockLow' : 'block', .5, Dd);
  const tgW = targetPt(dw, where === 'head' && type === 'upper' ? 'chin' : where, defAt);
  // Abstand: passt die Reichweite nicht, macht der Angreifer einen Schritt rein (Anker verschiebt sich)
  const reach = { jab: 135, cross: 132, hook: 120, upper: 115, body: 118, elbow: 100, front: 95, round: 104, side: 104, knee: 70, sweep: 92, backfist: 128 }[type];
  let tgL = toLocal(tgW, A);
  let extra = 0;
  if (tgL[0] > reach + 4) {
    let dx = tgL[0] - reach; dx = Math.min(dx, Math.abs(A.x - Dd.x) - 150);   // nie am Gegner vorbei
    if (dx > 0) { A.x += dx * A.face; extra = dx > 80 ? Math.round((dx - 80) / 28) : 0; }
    tgL = toLocal(tgW, A);
  }
  if (tgL[0] < reach - 22) { const dx = (reach - 14) - tgL[0]; A.x -= dx * A.face; tgL = toLocal(tgW, A); }   // zu nah: Angreifer nimmt Abstand
  const S = buildStrike(type, A, tgL, pw);
  const w = (o.w || S.w) + extra, s = o.s || S.s, c = t0 + w + s;          // c = Kontaktbild
  // Angreifer
  K(atk, t0 + w, S.wind, { ease: 'io', x: A.x });
  if (s > 1) { const mid = R.lerpPose(S.wind, S.hit, .55); K(atk, c - 1, Object.assign(mid, { vB: S.hit.vB, hB: S.hit.hB, vA: S.hit.vA, hA: S.hit.hA }), { ease: 'in' }); }
  K(atk, c, S.hit, { ease: 'in' });
  NOSMEAR[atk].add(c);
  const hold = o.hold || ri(2, 3);
  K(atk, c + hold, S.follow.hip ? S.follow : S.hit, { ease: 'out' });

  // Verteidiger
  let back = 0;
  if (result === 'hit') {
    K(dw, c - 1, defAt, { ease: 'io' });
    K(dw, c, defAt, { ease: 'lin' });
    const where2 = where === 'legs' ? 'head' : (where === 'chin' ? 'head' : where);
    const rp = reactPose(where2, pw, Dd);
    back = (where2 === 'body' ? 10 : 16) * pw + rr(0, 8);
    K(dw, c + 2, rp, { ease: 'out', x: Dd.x - back * Dd.face * .7, lag: where2 === 'head' ? { head: .5, hip: 1.6, fore: 1.8 } : { head: 1.6, torso: .7 } });
    const rp2 = clone(rp); rp2.torso = lerp(rp.torso, -80, .35); rp2.head = lerp(rp.head, -70, .3);
    K(dw, c + 2 + ri(3, 5) + pw * 2, rp2, { ease: 'out', x: Dd.x - back * Dd.face * .3 });
    fxHit(c, atk, dw, S, tgW, where2, pw, type);
  } else if (result === 'block') {
    K(dw, c - ri(3, 4), defAt, { ease: 'out' });
    const pushed = clone(defAt); pushed.hip[0] -= 6 * pw; pushed.torso -= 5;
    K(dw, c + 2, pushed, { ease: 'out', x: Dd.x - (6 + 6 * pw) * Dd.face });
    fx(c, 'sparks', { x: tgW[0], y: tgW[1], ang: A.face > 0 ? 0 : 180, n: 7 + pw * 2, dur: 3 });
    fx(c, 'lines', { x: tgW[0], y: tgW[1], ang: A.face > 0 ? 0 : 180, len: 24 + 8 * pw, n: 3, dur: 1 });
    shake(c, 1.5 * pw, 2);
  } else if (result === 'slip' || result === 'duck' || result === 'parry' || result === 'jump') {
    const dodge = clone(guard());
    if (result === 'slip') Object.assign(dodge, { hip: [-rr(14, 20), 304], torso: rr(-118, -110), head: rr(-130, -120) });
    if (result === 'duck') Object.assign(dodge, { hip: [rr(0, 6), 344], torso: rr(-48, -38), tLen: .8, head: rr(-25, -15), vA: [rr(80, 95), rr(-80, -60)], hA: [rr(95, 110), rr(-60, -45)] });
    if (result === 'parry') Object.assign(dodge, { hip: [-6, 306], torso: -86, vA: [rr(-30, -15), rr(-130, -110)] });
    if (result === 'jump') { Object.assign(dodge, { hip: [0, 250], torso: -84, head: -66 }); dodge.vB = { foot: [26, 300], knee: 'f', s: .62 }; dodge.hB = { foot: [-24, 306], knee: 'b', s: .62 }; }
    K(dw, c - ri(2, 3), dodge, { ease: 'out' });
    K(dw, c + 1, dodge, { ease: 'lin' });
    if (result === 'jump') { const land = guard({ c: 10 }); K(dw, c + 5, land, { ease: 'in' }); }
    if (result === 'parry') fx(c, 'sparks', { x: tgW[0], y: tgW[1], ang: A.face > 0 ? -40 : -140, n: 6, dur: 3 });
    fx(c, 'whoosh', { x: tgW[0], y: tgW[1], ang: A.face > 0 ? 0 : 180, dur: 2 });
  }
  T = c + hold;
  return { c, tgW, back };
}

function fxHit(c, atk, dw, S, p, where, pw, type) {
  const A = W[atk], ang = A.face > 0 ? 0 : 180, big = pw >= 3;
  const kind = pick(['burst', 'star', 'ring']);
  if (where === 'body') {
    fx(c, 'ring', { x: p[0], y: p[1], rx: 8 + pw * 3, ry: 18 + pw * 6, dur: 4 });
    fx(c, 'lines', { x: p[0], y: p[1], ang: ang + rr(-8, 8), len: 30 + pw * 14, n: 3 + pw, dur: 2 });
  } else {
    fx(c, 'burst', { x: p[0], y: p[1], r: 14 + pw * 6 + rr(-2, 3), dur: 1 });
    if (kind !== 'burst') fx(c + 1, kind === 'star' ? 'star' : 'ring', { x: p[0] + 6 * A.face, y: p[1], r: 14 + pw * 5, rx: 6 + pw * 3, ry: 14 + pw * 5, dur: 3 });
    fx(c, 'lines', { x: p[0], y: p[1], ang: ang + rr(-15, 15) + (type === 'upper' ? (A.face > 0 ? -70 : 70) : 0), len: 40 + pw * 18, n: 3 + pw, dur: 2 });
  }
  if (pw >= 2) fx(c + 1, 'dust', { x: p[0] + 14 * A.face, y: p[1] - 6, r: 16 + pw * 6, dur: 5 + pw * 2 });
  shake(c, 1.5 + pw * 1.7, 2 + pw);
  if (big) { impact(c, 2); punch(c, .12, 10); }
  else if (pw === 2 && rnd() < .35) impact(c, 1);
}

// ---------- Größere Ereignisse ----------
// Weggeschleudert: Bogen durch die Luft, Aufprall, Rutschen, liegen
function launch(who, c, dist = 160, height = 70, o = {}) {
  cut(who, c); const F = W[who], x0 = F.x, dir = -F.face;   // vom Angreifer weg
  const air = n => { const t = n / 3; return { hip: [0, 300 - height * Math.sin(Math.PI * t * .9) + 34 * t * t], torso: lerp(-110, -175, t), tLen: .9, head: lerp(-140, 175, t),
    vA: [lerp(150, 190, t), lerp(-130, 200, t)], hA: [lerp(120, 200, t), lerp(-120, 190, t)],
    vB: { foot: [lerp(50, 90, t), lerp(360, 300 - height * .5, t)], knee: 'f', s: lerp(1, .85, t) }, hB: { foot: [lerp(-30, 70, t), lerp(365, 320 - height * .5, t)], knee: 'b', s: lerp(1, .8, t) } }; };
  const tf = o.tf || ri(9, 12);
  for (let i = 1; i <= 3; i++) K(who, c + Math.round(tf * i / 3), air(i), { ease: i === 1 ? 'out' : 'lin', x: x0 + dir * dist * (i / 3) * .85 });
  const hitG = c + tf + 1;
  const imp = lying(); imp.hip[1] = 350; imp.vB = { foot: [58, 290], knee: 'f' }; imp.hB = { foot: [76, 298], knee: 'f' };
  K(who, hitG, imp, { ease: 'in', x: x0 + dir * dist * .92, lag: { head: 1.6, fore: 1.8 } });
  fx(hitG, 'cloud', { x: F.x, y: GROUND, r: 30, n: 12, dur: 14 });
  shake(hitG, 4, 4);
  const sl = lying(); K(who, hitG + 7, sl, { ease: 'out', x: x0 + dir * dist, lag: { legs: 1.5 } });
  fx(hitG + 2, 'skid', { x: x0 + dir * dist * .95, y: GROUND, len: dist * .1, dur: 8 });
  F.down = true;
  return hitG + 7;
}
function getup(who, n = 18) {
  cut(who, T); const F = W[who];
  const sit = { hip: [0, 352], torso: -150, tLen: .85, head: -120, vA: [150, 160], hA: [120, 150], vB: { foot: [60, GROUND], knee: 'f', s: .85 }, hB: { foot: [40, GROUND], knee: 'f', s: .8 } };
  const kneel = { hip: [10, 336], torso: -70, tLen: .85, head: -60, vA: [100, -40], hA: [120, -30], vB: { foot: [44, GROUND], knee: 'f' }, hB: { foot: [-28, GROUND], knee: 'b', s: .85 } };
  K(who, T + Math.round(n * .35), sit, { ease: 'io' });
  K(who, T + Math.round(n * .7), kneel, { ease: 'io' });
  K(who, T + n, guard({ c: 4 }), { ease: 'io' });
  F.down = false; T += n;
}
function kipup(who, n = 12) {     // Aufspringen aus dem Liegen
  cut(who, T); const F = W[who];
  const tuck = { hip: [0, 352], torso: 175, tLen: .85, head: 170, vA: [-150, -170], hA: [-160, 180], vB: { foot: [-10, 300], knee: 'f', s: .6 }, hB: { foot: [-20, 310], knee: 'f', s: .6 }, spin: {} };
  const pop = { hip: [6, 280], torso: -95, tLen: .9, head: -80, vA: [160, -150], hA: [20, -50], vB: { foot: [40, 330], knee: 'f', s: .7 }, hB: { foot: [-30, 340], knee: 'b', s: .7 } };
  K(who, T + Math.round(n * .35), tuck, { ease: 'out' });
  K(who, T + Math.round(n * .65), pop, { ease: 'out' });
  K(who, T + n, guard({ c: 12 }), { ease: 'in' });
  fx(T + n, 'cloud', { x: F.x, y: GROUND, r: 18, n: 6, dur: 8 });
  shake(T + n, 1.5, 2);
  F.down = false; T += n;
}
// Sprung (Ausweichen oder Anlauf für Luftangriff)
function jumpPose(h, o = {}) {
  const P = guard(); P.hip = [o.dx || 0, 306 - h]; P.torso = o.torso || -84; P.head = -66;
  P.vB = { foot: [-6 + (o.dx || 0), 306 - h + 40], knee: 'f', s: .62 }; P.hB = { foot: [-30 + (o.dx || 0), 306 - h + 30], knee: 'f', s: .6 };
  return P;
}
// Flugtritt: Anlauf, Absprung, Bein in den Gegner
function flyingKick(atk, where = 'head', result = 'hit', pw = 3) {
  const A = W[atk], dw = other(atk), Dd = W[dw];
  cut(atk, T); cut(dw, T);
  const crouch = guard({ c: 16 }); crouch.torso = -60; crouch.head = -40; crouch.vA = [130, -160]; crouch.hA = [160, 180];
  crouch.vA = [rr(100, 120), rr(-60, -40)]; crouch.hA = [rr(140, 160), rr(160, 180)];
  K(atk, T + 4, crouch, { ease: 'io' });
  fx(T + 5, 'cloud', { x: A.x, y: GROUND, r: 16, n: 6, dur: 7 });
  const defAt = guard();
  const tgW = targetPt(dw, where === 'head' ? 'head' : 'body', defAt);
  const xAt0 = tgW[0] - A.face * 96;
  const apex = jumpPose(rr(70, 90), { torso: -72 }); apex.vA = [rr(55, 70), rr(-115, -100)]; apex.hA = [rr(90, 110), rr(-85, -70)];
  K(atk, T + 8, apex, { ease: 'out', x: lerp(A.x, xAt0, .6) });
  const c = T + 11;
  const xAt = xAt0;
  const hit = { hip: [0, tgW[1] + 26], torso: rr(-126, -116), tLen: .88, head: -55, vA: [rr(110, 125), rr(-80, -65)], hA: [rr(75, 90), rr(-125, -110)], vB: { foot: [0, 0], knee: 'f' }, hB: { foot: [-30, tgW[1] + 60], knee: 'b', s: .6 } };
  A.x = xAt; hit.vB.foot = legTo(hit, toLocal(tgW, A), 90);
  K(atk, c, hit, { ease: 'in', x: xAt });
  NOSMEAR[atk].add(c);
  const fall = jumpPose(40, { torso: -95 }); K(atk, c + 5, fall, { ease: 'out', x: xAt - A.face * 20 });
  K(atk, c + 9, guard({ c: 14 }), { ease: 'in', x: xAt - A.face * 30 });
  fx(c + 9, 'cloud', { x: xAt - A.face * 30, y: GROUND, r: 18, n: 6, dur: 7 });
  K(dw, c - 1, defAt, { ease: 'io' }); K(dw, c, defAt, { ease: 'lin' });
  fxHit(c, atk, dw, { limb: 'vB' }, tgW, where === 'head' ? 'head' : 'body', pw, 'fly');
  T = c + 1;
  if (pw >= 3) { T = launch(dw, c, ri(150, 190), ri(50, 70)); return c; }
  const rp = reactPose(where === 'head' ? 'head' : 'body', 3, Dd);
  K(dw, c + 3, rp, { ease: 'out', x: Dd.x - Dd.face * 46, lag: { head: 1.6, torso: .7 } });
  const rp2 = clone(rp); rp2.torso = lerp(rp.torso, -80, .5); rp2.head = lerp(rp.head, -70, .5);
  K(dw, c + 12, rp2, { ease: 'out', x: Dd.x - Dd.face * 24 });
  fx(c + 2, 'skid', { x: Dd.x + Dd.face * 30, y: GROUND, len: 34, dur: 10 });
  return c;
}

// ---------- Kopf-an-Kopf: beide schlagen gleichzeitig, Fäuste prallen aufeinander ----------
function clash(n = 14) {
  cut('grey', T); cut('black', T);
  const g = W.grey, b = W.black;
  const mid = (g.x + b.x) / 2, gp = gap();
  for (const who of ['grey', 'black']) { const F = W[who]; const wind = guard({ c: 6 }); wind.torso = -88; wind.hA = [115, -60]; K(who, T + 5, wind, { ease: 'io' }); }
  const c = T + 8;
  for (const who of ['grey', 'black']) {
    const F = W[who]; F.x = mid - F.face * 108;
    const hit = guard(); hit.hip = [30, 304]; hit.torso = -62; hit.head = -44; hit.hB.foot = [-60, GROUND - 4];
    hit.hA = armTo(hit, toLocal([mid, 252], F), 'down');
    K(who, c, hit, { ease: 'in', x: F.x }); NOSMEAR[who].add(c);
    const rec = guard({ c: 8 }); rec.torso = -96; rec.head = -100;
    K(who, c + n, rec, { ease: 'out', x: F.x - F.face * 40, lag: { hip: 1.4 } });
    fx(c + 2, 'skid', { x: F.x - F.face * 30, y: GROUND, len: 30, dur: n });
  }
  fx(c, 'shock', { x: mid, y: 252, r: 30, dur: 12 });
  fx(c, 'burst', { x: mid, y: 252, r: 34, dur: 2 });
  fx(c + 1, 'cloud', { x: mid, y: GROUND, r: 30, n: 14, dur: 14 });
  impact(c, 3); shake(c, 9, 8); punch(c, .18, 14);
  T = c + n;
}

// ---------- Kräfte (Anime-Stickfight-Genre): Aura, Teleport mit Nachbild, Energiekugel, Strahlen-Duell, Luft-Kombo ----------
function worldPts(who, P, x) { const F = W[who]; return R.solvePose(toWorld(P, x ?? F.x, F.face), F.face); }
// Aufladen: geduckt, Fäuste geballt, dann aufrichten und Arme raus – Aura, Bodenrisse, Steine steigen auf
function powerUp(who, n = 40) {
  cut(who, T); const F = W[who];
  const crouch = guard({ c: 14 }); Object.assign(crouch, { torso: -84, head: -40, vA: [rr(70, 80), rr(80, 100)], hA: [rr(95, 105), rr(80, 95)] });
  crouch.vB.foot = [60, GROUND]; crouch.hB.foot = [-60, GROUND];
  const strain = clone(crouch); strain.hip[1] += 4; strain.head = -30; strain.vA = [rr(60, 70), rr(100, 115)]; strain.hA = [rr(105, 115), rr(70, 85)];
  const roar = guard({ c: 4 }); Object.assign(roar, { torso: -95, head: -110, vA: [rr(-30, -20), rr(-40, -25)], hA: [rr(-160, -150), rr(-150, -135)] });
  roar.vB.foot = [62, GROUND]; roar.hB.foot = [-64, GROUND];
  K(who, T + 8, crouch, { ease: 'io' });
  for (let i = 1; i * 6 < n - 8; i++) K(who, T + 8 + i * 6, i % 2 ? strain : crouch, { ease: 'io' });
  K(who, T + n, roar, { ease: 'out' });
  K(who, T + n + 14, guard({ c: 6 }), { ease: 'io' });
  fx(T + 6, 'aura', { who, dur: n + 22, grow: 1 });
  fx(T + 10, 'rocks', { x: F.x, y: GROUND, n: 10, dur: n });
  fx(T + n, 'crack', { x: F.x, y: GROUND, r: 70, dur: 120 });
  fx(T + n, 'shock', { x: F.x, y: 250, r: 26, dur: 14 });
  for (let f = T + 10; f < T + n; f += 2) SHAKE[f] = Math.max(SHAKE[f] || 0, 1 + (f - T) / n * 2);
  shake(T + n, 6, 6); impact(T + n, 1); punch(T + n, .1, 12);
  T += n + 14;
}
// Teleport: Nachbild bleibt stehen, die Figur ist im nächsten Bild woanders
function teleport(who, toX, o = {}) {
  cut(who, T); const F = W[who], x0 = F.x;
  K(who, T, F.cur, { ease: 'lin' });
  fx(T, 'ghost', { who, src: T, dur: 6 });
  fx(T, 'zip', { x0: x0, x1: toX, y: 300, dur: 3 });
  const P = o.pose || guard({ c: rr(4, 10), j: rr(-4, 4) });
  K(who, T + 1, P, { ease: 'lin', x: toX });
  fx(T + 1, 'ghost', { who, src: T + 1, dur: 2, fadeIn: 1 });
  T += o.keep ? 0 : 2;
}
// Energiekugel: laden (Hände zusammen an der Hüfte), stoßen, Kugel fliegt; Ergebnis hit | block | deflect
function blast(atk, result = 'hit', o = {}) {
  const A = W[atk], dw = other(atk), Dd = W[dw];
  cut(atk, T); cut(dw, T);
  const charge = guard({ c: 10 }); Object.assign(charge, { hip: [-10, 316], torso: -92, head: -60, vA: [rr(130, 140), rr(30, 45)], hA: [rr(140, 150), rr(20, 35)] });
  const n = o.n || ri(14, 18);
  K(atk, T + 6, charge, { ease: 'io' });
  const hc = worldPts(atk, charge);
  fx(T + 6, 'orb', { path: [[hc.h1[0], hc.h1[1]], [hc.h1[0], hc.h1[1]]], r0: 3, r1: 12, dur: n - 6 });
  const fire = guard({ c: 4 }); Object.assign(fire, { hip: [22, 306], torso: -70, head: -55 });
  const tgW = targetPt(dw, 'body', guard());
  fire.vA = armTo(fire, [100, tgW[1] - 10], 'down'); fire.hA = armTo(fire, [98, tgW[1] - 2], 'down');
  const c0 = T + n;
  K(atk, c0, fire, { ease: 'in' }); NOSMEAR[atk].add(c0);
  K(atk, c0 + 8, fire, { ease: 'lin' });
  K(atk, c0 + 16, guard({ c: 4 }), { ease: 'io' });
  const hf = worldPts(atk, fire), start = [hf.h1[0] + A.face * 8, hf.h1[1]];
  const fly = o.fly || ri(6, 8), hitF = c0 + fly;
  shake(c0, 3, 3); fx(c0, 'burst', { x: start[0], y: start[1], r: 16, dur: 1 });
  if (result === 'deflect') {
    const up = [tgW[0] - A.face * 30, tgW[1] - 220];
    fx(c0, 'orb', { path: [start, [tgW[0] - A.face * 26, tgW[1] - 6]], r0: 12, r1: 12, dur: fly, trail: 1 });
    fx(hitF, 'orb', { path: [[tgW[0] - A.face * 26, tgW[1] - 6], up], r0: 12, r1: 10, dur: 8, trail: 1 });
    const sw = guard(); Object.assign(sw, { hip: [-6, 306], torso: -88, vA: [rr(-60, -45), rr(-110, -95)] });
    K(dw, hitF - 2, guard({ c: 6 }), { ease: 'io' }); K(dw, hitF, sw, { ease: 'out' }); K(dw, hitF + 10, guard(), { ease: 'io' });
    fx(hitF, 'sparks', { x: tgW[0] - A.face * 26, y: tgW[1] - 6, ang: -90, n: 10, dur: 4 }); shake(hitF, 3, 3);
    fx(hitF + 8, 'boom', { x: up[0], y: Math.max(40, up[1]), r: 40, dur: 14 });
    T = c0 + 16; return hitF;
  }
  fx(c0, 'orb', { path: [start, [tgW[0], tgW[1]]], r0: 12, r1: 13, dur: fly, trail: 1 });
  if (result !== 'hit') K(dw, c0, guard({ c: 8, j: -3 }), { ease: 'io' }); else K(dw, c0 + 2, guard({ c: 4, j: 4 }), { ease: 'io' });
  fx(hitF, 'boom', { x: tgW[0], y: tgW[1], r: result === 'block' ? 34 : 44, dur: 16 });
  shake(hitF, result === 'block' ? 5 : 8, 6); impact(hitF, result === 'block' ? 1 : 2); punch(hitF, .14, 12);
  if (result === 'block') {
    const bx = guard({ c: 10 }); Object.assign(bx, { torso: -90, head: -76, vA: [rr(20, 30), rr(-120, -110)], hA: [rr(40, 50), rr(-80, -70)] });
    K(dw, hitF - 3, bx, { ease: 'out' }); K(dw, hitF, bx, { ease: 'lin' });
    const slid = clone(bx); slid.torso = -100;
    K(dw, hitF + 10, slid, { ease: 'out', x: Dd.x - Dd.face * 70 });
    K(dw, hitF + 20, guard({ c: 6 }), { ease: 'io' });
    fx(hitF + 1, 'skid', { x: Dd.x + Dd.face * 35, y: GROUND, len: 40, dur: 14 });
    T = Math.max(c0 + 16, hitF + 20);
  } else {
    K(dw, hitF, guard(), { ease: 'lin' });
    T = launch(dw, hitF, ri(160, 200), ri(60, 80));
  }
  return hitF;
}
// Strahlen-Duell: beide feuern, die Strahlen treffen sich, der Mittelpunkt wandert hin und her, dann gewinnt einer
function beamClash(n = 96, winner = 'grey') {
  cut('grey', T); cut('black', T);
  const loser = other(winner), mid0 = (W.grey.x + W.black.x) / 2;
  const hands = {};
  for (const who of ['grey', 'black']) {
    const F = W[who];
    const ch = guard({ c: 10 }); Object.assign(ch, { hip: [-10, 316], torso: -92, head: -60, vA: [135, 40], hA: [145, 28] });
    K(who, T + 10, ch, { ease: 'io' });
    const fire = guard({ c: 12 }); Object.assign(fire, { hip: [18, 314], torso: -72, head: -56 }); fire.vB.foot = [70, GROUND]; fire.hB.foot = [-74, GROUND];
    fire.vA = armTo(fire, toLocal([mid0, 262], F), 'down'); fire.hA = armTo(fire, toLocal([mid0, 270], F), 'down');
    K(who, T + 18, fire, { ease: 'in' }); NOSMEAR[who].add(T + 18);
    for (let f = T + 24; f < T + 18 + n; f += 6) { const q = clone(fire); q.hip[1] += rr(-2, 3); q.head += rr(-6, 6); K(who, f, q, { ease: 'io' }); }
    K(who, T + 18 + n, fire, { ease: 'io' });
    const p = worldPts(who, fire); hands[who] = [p.h1[0] + F.face * 8, p.h1[1]];
    fx(T + 6, 'aura', { who, dur: n + 16, grow: 0 });
  }
  // Mittelpunkt: schwankt, zuletzt schiebt der Sieger durch
  const path = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, sway = Math.sin(i * .21) * 22 + Math.sin(i * .07 + 1) * 30, push = t > .78 ? Math.pow((t - .78) / .22, 2) : 0;
    const dirW = W[winner].face;
    path.push([mid0 + sway * (1 - push) + dirW * push * (Math.abs(W[loser].x - mid0) - 30), 266 + Math.sin(i * .5) * 3]);
  }
  fx(T + 18, 'beams', { a: hands.grey, b: hands.black, path, dur: n });
  for (let f = T + 18; f < T + 18 + n; f++) SHAKE[f] = Math.max(SHAKE[f] || 0, 1.5 + Math.sin((f - T) * .3));
  impact(T + 18, 1);
  const hitF = T + 18 + n;
  fx(hitF, 'boom', { x: path[n][0], y: 270, r: 60, dur: 22 });
  fx(hitF, 'crack', { x: W[loser].x, y: GROUND, r: 90, dur: 140 });
  impact(hitF, 3); shake(hitF, 10, 10); punch(hitF, .2, 16);
  K(loser, hitF, W[loser].cur, { ease: 'lin' });
  const end = launch(loser, hitF, ri(200, 240), ri(80, 100), { tf: 14 });
  K(winner, hitF + 18, guard({ c: 6 }), { ease: 'io' });
  T = end;
  return hitF;
}
// Luft-Kombo: Gegner fliegt hoch, Angreifer teleportiert hinterher, Tritt – Schlag – Hammerschlag von oben, Einschlag mit Krater
function airCombo(atk) {
  const A = W[atk], dw = other(atk), Dd = W[dw];
  const r = strike(atk, 'upper', 'head', 'hit', 3, { hold: 2 });
  cut(dw, r.c);
  // Gegner in der Luft (lokal, Blick zum Angreifer): nach hinten gekippt, Arme weg, Beine angewinkelt
  const air = (h, k) => ({ hip: [0, 300 - h], torso: -140 - k * 12 + rr(-4, 4), tLen: .9, head: -165 - k * 10, vA: [rr(-175, -160), rr(-150, -130)], hA: [rr(160, 175), rr(-175, -160)],
    vB: { foot: [rr(48, 56), 300 - h + 52], knee: 'f', s: .9 }, hB: { foot: [rr(18, 26), 300 - h + 70], knee: 'f', s: .9 } });
  const H = [130, 160, 175];
  let f = r.c;
  K(dw, f + 4, air(H[0] * .65, 0), { ease: 'out', x: Dd.x - Dd.face * 12 });
  K(dw, f + 9, air(H[0], .5), { ease: 'out' });
  f += 9;
  const kinds = ['kick', 'punch', 'hammer'];
  for (let i = 0; i < 3; i++) {
    const h = H[i], kind = kinds[i], dP = air(h, i), dpts = worldPts(dw, dP);
    const hipY = 300 - h;
    // Ausholpose = Ankunftspose nach dem Teleport
    let ax, pre, hitP;
    const body = [lerp(dpts.neck[0], dpts.hip[0], .5), lerp(dpts.neck[1], dpts.hip[1], .5)];
    if (kind === 'kick') {
      ax = Dd.x - A.face * 112;
      pre = { hip: [0, hipY + 6], torso: -105, tLen: .88, head: -70, vA: [rr(60, 75), rr(-110, -95)], hA: [rr(110, 125), rr(-70, -55)],
        vB: { foot: [22, hipY + 40], knee: 'f', s: .62 }, hB: { foot: [-24, hipY + 70], knee: 'b', s: .85 } };
      hitP = { hip: [-6, hipY + 4], torso: -122, tLen: .88, head: -78, vA: [rr(130, 145), rr(-60, -40)], hA: [rr(150, 165), rr(170, 185)],
        vB: { foot: [0, 0], knee: 'f' }, hB: { foot: [-30, hipY + 72], knee: 'b', s: .85 } };
    } else if (kind === 'punch') {
      ax = Dd.x - A.face * 104;
      pre = { hip: [0, hipY], torso: -84, tLen: .88, head: -66, vA: [rr(70, 80), rr(-100, -85)], hA: [rr(150, 165), rr(-40, -25)],
        vB: { foot: [26, hipY + 52], knee: 'f', s: .7 }, hB: { foot: [-28, hipY + 64], knee: 'b', s: .75 } };
      hitP = { hip: [14, hipY - 2], torso: -70, tLen: .9, head: -58, vA: [rr(100, 115), rr(-70, -55)], hA: [0, 0],
        vB: { foot: [8, hipY + 66], knee: 'b', s: .8 }, hB: { foot: [52, hipY + 48], knee: 'f', s: .7 } };
    } else {
      ax = Dd.x - A.face * 50;
      pre = { hip: [0, hipY - 92], torso: -100, tLen: .88, head: -60, vA: [rr(-120, -105), rr(-150, -135)], hA: [rr(-115, -100), rr(-140, -125)],
        vB: { foot: [20, hipY - 50], knee: 'f', s: .62 }, hB: { foot: [-16, hipY - 44], knee: 'f', s: .6 } };
      hitP = { hip: [-4, hipY - 78], torso: -66, tLen: .88, head: -30, vA: [0, 0], hA: [0, 0],
        vB: { foot: [16, hipY - 34], knee: 'f', s: .62 }, hB: { foot: [-20, hipY - 30], knee: 'f', s: .6 } };
    }
    T = f;
    teleport(atk, ax, { pose: pre, keep: 1 });
    const tg = kind === 'hammer' ? [body[0] - A.face * 4, lerp(dpts.neck[1], dpts.hip[1], .25)] : [body[0] - A.face * 8, body[1]];
    const tgL = toLocal(tg, A);
    if (kind === 'kick') hitP.vB.foot = legTo(hitP, tgL, 90);
    if (kind === 'punch') hitP.hA = armTo(hitP, tgL, 'down');
    if (kind === 'hammer') { hitP.vA = armTo(hitP, tgL, 'up'); hitP.hA = armTo(hitP, [tgL[0] - 4, tgL[1] - 3], 'up'); }
    const c = f + (kind === 'hammer' ? 5 : 4);
    K(atk, f + 2, pre, { ease: 'out', x: ax });
    K(atk, c, hitP, { ease: 'in' }); NOSMEAR[atk].add(c);
    K(atk, c + 2, hitP, { ease: 'lin' });
    K(dw, c - 1, dP, { ease: 'out' }); K(dw, c, dP, { ease: 'lin' });
    fxHit(c, atk, dw, {}, tg, kind === 'kick' ? 'body' : 'head', i === 2 ? 3 : 2, 'air');
    if (i < 2) {
      const nx = air(H[i + 1] * .97, i + .6);
      K(dw, c + 5, nx, { ease: 'out', x: Dd.x - Dd.face * 14 });
      f = c + 5;
    } else f = c;
  }
  // Schmettern: Gegner rast nach unten in den Boden
  const fall = air(70, 3); fall.torso = -200; fall.head = -190;
  K(dw, f + 2, fall, { ease: 'in', x: Dd.x - Dd.face * 10 });
  const slamF = f + 4;
  const imp = lying(); imp.hip[1] = 352; imp.vB = { foot: [58, 290], knee: 'f' }; imp.hB = { foot: [76, 298], knee: 'f' };
  K(dw, slamF, imp, { ease: 'in' });
  K(dw, slamF + 8, lying(), { ease: 'out' });
  Dd.down = true;
  fx(f + 1, 'lines', { x: Dd.x, y: 200, ang: 90, len: 70, n: 5, dur: 3 });
  fx(slamF, 'crack', { x: Dd.x, y: GROUND, r: 100, dur: 160 });
  fx(slamF, 'rocks', { x: Dd.x, y: GROUND, n: 14, dur: 22, burst: 1 });
  fx(slamF, 'cloud', { x: Dd.x, y: GROUND, r: 40, n: 14, dur: 20 });
  fx(slamF, 'shock', { x: Dd.x, y: 360, r: 20, dur: 12 });
  impact(slamF, 2); shake(slamF, 11, 10); punch(slamF, .2, 14);
  // Angreifer schwebt kurz nach und landet
  const after = jumpPose(150, { torso: -90 }); after.vA = [60, -100]; after.hA = [100, -80];
  K(atk, f + 6, after, { ease: 'out', x: A.x - A.face * 20 });
  const landF = f + 15;
  K(atk, landF, guard({ c: 16 }), { ease: 'in', x: A.x - A.face * 30 });
  fx(landF, 'cloud', { x: A.x, y: GROUND, r: 18, n: 6, dur: 8 });
  shake(landF, 2, 2);
  T = landF + 2;
  return slamF;
}

// Klon: eine dunkle Kopie des Angreifers erscheint auf der anderen Seite des Gegners und spiegelt jede Bewegung (Zangenangriff)
function cloneOn(atk, dur) {
  const dw = other(atk), cx = W[dw].x;
  fx(T, 'clone', { who: atk, cx, dur });
  const mx = 2 * cx - W[atk].x;
  fx(T, 'cloud', { x: mx, y: GROUND, r: 26, n: 10, dur: 10 });
  fx(T, 'ring', { x: mx, y: 290, rx: 24, ry: 50, dur: 6 });
  return { cx, end: T + dur };
}
// Kraftfeld: Blase um den Verteidiger, Treffer prallt ab, Angreifer wird weggedrückt
function shieldBlock(atk, type, where) {
  const A = W[atk], dw = other(atk), Dd = W[dw];
  const r = strike(atk, type, where, 'block', 2, { hold: 2 });
  fx(r.c - 4, 'shield', { who: dw, dur: 18 });
  fx(r.c, 'sparks', { x: r.tgW[0] - A.face * 14, y: r.tgW[1], ang: A.face > 0 ? 180 : 0, n: 12, dur: 5 });
  fx(r.c, 'shock', { x: Dd.x, y: 280, r: 22, dur: 10 });
  impact(r.c, 1); shake(r.c, 6, 5); punch(r.c, .12, 10);
  cut(atk, r.c + 1);
  const pushed = guard({ c: 8 }); pushed.torso = -100; pushed.head = -110; pushed.vA = [150, -140]; pushed.hA = [120, -150];
  K(atk, r.c + 6, pushed, { ease: 'out', x: A.x - A.face * 60, lag: { hip: 1.4 } });
  K(atk, r.c + 16, guard({ c: 6 }), { ease: 'io' });
  fx(r.c + 2, 'skid', { x: A.x + A.face * 30, y: GROUND, len: 36, dur: 12 });
  T = r.c + 16;
  return r;
}

// ---------- Einser backen ----------
const EASE = {
  lin: t => t,
  io: t => t * t * (3 - 2 * t),
  in: t => Math.pow(t, 1.8),                 // langsam weg, schnell an
  out: t => 1 - Math.pow(1 - t, 2.2),        // schnell weg, weich an (nach Treffern)
};
const LAGD = { head: 1.3, upper: 1.08, fore: 1.35, torso: 1, hip: 1, legs: 1 };
function bake(last) {
  const out = {};
  for (const who of ['grey', 'black']) {
    const ks = W[who].keys.slice().sort((a, b) => a.f - b.f), arr = [];
    for (let f = 1; f <= last; f++) {
      let a = null, b = null;
      for (const k of ks) { if (k.f <= f) a = k; else { b = k; break; } }
      if (!a) { arr.push(clean(b.P)); continue; }
      if (!b || a.f === f) { arr.push(clean(a.P)); continue; }
      const t0 = (f - a.f) / (b.f - a.f), t = EASE[b.ease || 'io'](t0);
      const L = Object.assign({}, LAGD, b.lag || {});
      const at = e => R.lerpPose(a.P, b.P, Math.pow(t, e), { spin: b.P.spin || a.P.spin });
      const q = at(1), h = at(L.head), u = at(L.upper), fo = at(L.fore), to = at(L.torso), hp = at(L.hip), lg = at(L.legs);
      arr.push(clean({ hip: hp.hip, torso: to.torso, tLen: q.tLen, head: h.head, vA: [u.vA[0], fo.vA[1], q.vA[2]], hA: [u.hA[0], fo.hA[1], q.hA[2]], vB: lg.vB, hB: lg.hB }));
    }
    out[who] = arr.map(P => groundFix(P, W[who].face));
  }
  return out;
}
// Nichts unter den Boden: Knie -> Bein minimal kürzer (weniger Knick), Ellbogen/Hand -> Winkel flacher
const FLOOR = GROUND + 2;
function groundFix(P, face) {
  for (const k of ['vB', 'hB']) {
    let n = 0; while (n++ < 12) { const q = R.solvePose(P, face), kn = q[k === 'vB' ? 'k1' : 'k2']; if (kn[1] <= FLOOR) break; P[k].s = Math.round(((P[k].s || 1) - .03) * 100) / 100; }
  }
  for (const [k, e, h] of [['vA', 'e1', 'h1'], ['hA', 'e2', 'h2']]) {
    const q = R.solvePose(P, face), sc = P[k][2] || 1;
    if (q[e][1] > FLOOR) { const l = 34 * sc, a = Math.asin(clamp((FLOOR - q.neck[1]) / l, -1, 1)) / D, c = Math.cos(P[k][0] * D) >= 0;
      P[k][0] = Math.round((c ? a : 180 - a) * 10) / 10; }
    const q2 = R.solvePose(P, face);
    if (q2[h][1] > FLOOR) { const l = 27 * sc, a = Math.asin(clamp((FLOOR - q2[e][1]) / l, -1, 1)) / D, c = Math.cos(P[k][1] * D) >= 0;
      P[k][1] = Math.round((c ? a : 180 - a) * 10) / 10; }
  }
  return P;
}
function clean(P) {
  const r = v => Math.round(v * 10) / 10, r2 = v => Math.round(v * 100) / 100;
  const leg = L => { const o = { foot: [r(L.foot[0]), r(L.foot[1])], knee: L.knee }; if (L.s && Math.abs(L.s - 1) > .005) o.s = r2(L.s); return o; };
  const arm = A => { const v = [r(A[0]), r(A[1])]; if (A[2] && Math.abs(A[2] - 1) > .005) v.push(r2(A[2])); return v; };
  return { hip: [r(P.hip[0]), r(P.hip[1])], torso: r(P.torso), tLen: r2(P.tLen || .85), head: r(P.head), vA: arm(P.vA), hA: arm(P.hA), vB: leg(P.vB), hB: leg(P.hB) };
}

module.exports = { cloneOn, shieldBlock, powerUp, teleport, blast, beamClash, airCombo, cut, W, get T() { return T; }, set T(v) { T = v; }, K, guard, idle, step, dash, strike, launch, getup, kipup, flyingKick, clash, jumpPose, lying,
  reactPose, fx, shake, punch, impact, mark, bake, rr, ri, pick, rnd, gap, other, FX, SHAKE, IMPACT, PUNCH, NOSMEAR, MARKS, toLocal, targetPt, armTo, legTo, clone, GROUND };
