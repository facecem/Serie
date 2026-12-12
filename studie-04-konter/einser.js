// ---------------------------------------------------------------
// Studie 04 – Einser: aus Keys und Breakdowns wird jedes der 144 Bilder eine eigene Pose.
//  - SEG: pro Abschnitt (Startbild) Spacing-Kurve, Halt am Anfang (Hitstop), eigene Kurve für die Hüfte
//  - LAG: Overlap. Teile hängen um n Bilder nach (Wert aus der Pose n Bilder früher)
//  - BREATH: Moving Hold (Wippen) in Ruhephasen
// ---------------------------------------------------------------
(function () {
const S = typeof module !== 'undefined' ? require('./posen.js') : window.KONTER;
const { lerpPose } = typeof module !== 'undefined' ? require('./rig.js') : window;
const FIRST = 1, LAST = 144;
const KF = Object.keys(S.KEYFRAMES).map(Number).sort((a, b) => a - b);

const EASE = {
  lin: t => t,
  inout: t => t * t * (3 - 2 * t),
  in: t => t * t,                       // beschleunigt: Schlag, Fallen
  in3: t => t * t * t,
  out: t => 1 - (1 - t) ** 2,           // bremst: Reaktion, Steigen, Rutschen
  out3: t => 1 - (1 - t) ** 3,
  outback: t => { const c = 1.4; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; },   // federt über das Ziel hinaus
};

// Abschnitte je Figur, Schlüssel = Startkey. ease: Kurve, hold: Bilder Halt am Anfang, hipX/hipY: eigene Kurven der Hüfte
const SEG = {
  grey: {
    1: { ease: 'inout' }, 8: { ease: 'inout' }, 16: { ease: 'inout' },
    18: { ease: 'in3', hold: 1 },              // Jab kommt: Deckung wird ruckartig ins Gesicht gedrückt
    21: { ease: 'outback', hold: 1 },          // 1 Bild Halt, dann federt die Deckung zurück
    26: { ease: 'inout' }, 30: { ease: 'in' },
    33: { ease: 'out' },                       // taucht schnell ab
    35: { ease: 'inout' }, 39: { ease: 'inout' },
    45: { ease: 'in3' },                       // Haken: schnell durch, hart rein
    48: { ease: 'out', hold: 3 },              // Hitstop, dann Nachdruck
    56: { ease: 'inout' },
    62: { ease: 'in', hold: 4 },               // Pause: bleibt geladen, dann steigt er
    70: { ease: 'in3' },                       // Aufwärtshaken
    74: { ease: 'out3', hold: 5 },             // Finisher-Hitstop, dann schießt der Arm durch
    84: { ease: 'inout' }, 90: { ease: 'inout' },
    96: { ease: 'outback' },                   // landet in der Deckung und federt aus
    104: { ease: 'inout' }, 120: { ease: 'inout' }, 132: { ease: 'inout' },
  },
  black: {
    1: { ease: 'in' }, 8: { ease: 'out' },     // Schritt rein
    16: { ease: 'inout' },
    18: { ease: 'in3' },                       // Jab
    21: { ease: 'out', hold: 1 },              // sofort zurück
    26: { ease: 'inout' },                     // weit ausholen, langsam
    30: { ease: 'in' }, 33: { ease: 'in3' },   // Gerade: Hüfte zuerst, dann der Arm
    35: { ease: 'out' },                       // überstreckt, kippt nach
    39: { ease: 'inout' }, 45: { ease: 'inout' },
    48: { ease: 'out3', hold: 3 },             // getroffen: Hitstop, dann klappt er schnell ein
    56: { ease: 'inout' }, 62: { ease: 'inout' }, 70: { ease: 'inout' },
    74: { ease: 'out3', hold: 5 },             // Kinn getroffen: Hitstop, dann hochgerissen
    84: { ease: 'out', hipX: 'lin', hipY: 'out', feetRel: true },   // steigt im Bogen (wird langsamer)
    90: { ease: 'inout', hipX: 'lin', hipY: 'in', feetRel: true },  // fällt (wird schneller)
    96: { ease: 'out3' },                      // rutscht aus
    104: { ease: 'inout' },
    120: { ease: 'out3', hold: 9 },            // liegt still, dann zuckt der Arm hoch
    132: { ease: 'inout' },
  },
};

// Overlap: Grundwerte und Sonderfälle je Abschnitt (in Bildern)
const LAG = { head: 1, torso: 0, upper: 0, fore: 0.6 };
const LAG_AT = {
  grey: { 45: { fore: 0 }, 48: { fore: 0 }, 70: { fore: 0 }, 74: { fore: 0, head: 1.5 } },   // Schlagarm hängt nicht nach
  black: {
    18: { fore: 0 }, 30: { fore: 0 }, 33: { fore: 0 },
    48: { head: 2, torso: 0, upper: 1.2, fore: 2 },    // Körpertreffer: Rumpf zuerst, Kopf und Arme hängen nach
    74: { head: 0, torso: 1, upper: 1.5, fore: 2.2 },  // Kopftreffer: Kopf schnappt zuerst, Rumpf folgt
    84: { head: 1.5, upper: 1.5, fore: 2.5 }, 90: { head: 1.5, upper: 1.5, fore: 2.5 },
    96: { head: 2, upper: 2, fore: 3 },
  },
};
const BREATH = { grey: [[1, 18], [104, 144]], black: [[1, 6]] };

const segStart = f => KF.filter(k => k <= f).pop();
function raw(who, f) {                    // Pose bei (auch gebrochenem) Bild f, ohne Overlap
  const P = who === 'grey' ? S.G : S.B;
  f = Math.max(FIRST, Math.min(LAST, f));
  const a = segStart(Math.floor(f)), b = KF[KF.indexOf(a) + 1];
  if (b === undefined) return P[a];
  const sg = SEG[who][a] || { ease: 'inout' }, hold = sg.hold || 0;
  const t = Math.max(0, Math.min(1, (f - a - hold) / (b - a - hold)));
  const e = EASE[sg.ease](t);
  const pose = lerpPose(P[a], P[b], e);
  if (sg.hipX || sg.hipY) {
    const px = lerpPose(P[a], P[b], EASE[sg.hipX || sg.ease](t)).hip[0];
    const py = lerpPose(P[a], P[b], EASE[sg.hipY || sg.ease](t)).hip[1];
    const dx = px - pose.hip[0], dy = py - pose.hip[1];
    pose.hip = [px, py];
    // Füße in der Luft wandern mit der Hüfte mit
    for (const k of ['vB', 'hB']) if (pose[k].foot[1] < S.GROUND - 4) pose[k].foot = [pose[k].foot[0] + dx, pose[k].foot[1] + dy];
  }
  if (sg.feetRel) {     // im Flug: Beine drehen mit dem Körper (Winkel und Länge relativ zur Hüfte), statt quer durch die Hüfte zu wandern
    for (const k of ['vB', 'hB']) {
      const pa = [P[a][k].foot[0] - P[a].hip[0], P[a][k].foot[1] - P[a].hip[1]], pb = [P[b][k].foot[0] - P[b].hip[0], P[b][k].foot[1] - P[b].hip[1]];
      const aa = Math.atan2(pa[1], pa[0]); let dA = Math.atan2(pb[1], pb[0]) - aa;
      while (dA > Math.PI) dA -= 2 * Math.PI; while (dA < -Math.PI) dA += 2 * Math.PI;
      const ang = aa + dA * e, r = Math.hypot(...pa) + (Math.hypot(...pb) - Math.hypot(...pa)) * e;
      pose[k] = { ...pose[k], foot: [pose.hip[0] + Math.cos(ang) * r, Math.min(S.GROUND, pose.hip[1] + Math.sin(ang) * r)] };
    }
  }
  return pose;
}
// Knie folgen der Bewegung: jedes Knie bleibt auf der Seite, auf der es im Bild davor war.
// Nur wenn das Bein fast gestreckt ist (dort klappt nichts sichtbar um), gilt die Vorgabe des nächsten Keys.
const { solvePose: SP } = typeof module !== 'undefined' ? require('./rig.js') : window;
const cache = { grey: [], black: [] };
function poseAt(who, f) {
  if (cache[who][f]) return cache[who][f];
  const p = poseAtFree(who, f), dir = who === 'grey' ? 1 : -1;
  if (f > FIRST) {
    const prev = SP(poseAt(who, f - 1), dir), P = who === 'grey' ? S.G : S.B;
    const next = P[KF.find(k => k >= f) || LAST];
    for (const [k, kn] of [['vB', 'k1'], ['hB', 'k2']]) {
      const d = Math.hypot(p[k].foot[0] - p.hip[0], p[k].foot[1] - p.hip[1]), len = 86 * (p[k].s || 1);
      if (d > 0.96 * len) { p[k] = { ...p[k], knee: next[k].knee }; continue; }
      let best = null;
      for (const fl of ['f', 'b']) {
        const q = SP({ ...p, [k]: { ...p[k], knee: fl } }, dir)[kn];
        const dd = Math.hypot(q[0] - prev[kn][0], q[1] - prev[kn][1]);
        if (!best || dd < best.dd) best = { fl, dd };
      }
      p[k] = { ...p[k], knee: best.fl };
    }
  }
  return (cache[who][f] = p);
}
function poseAtFree(who, f) {
  const base = raw(who, f);
  const lg = Object.assign({}, LAG, (LAG_AT[who] || {})[segStart(f)]);
  const late = n => n ? raw(who, f - n) : base;
  const p = { ...base, vA: [...base.vA], hA: [...base.hA] };
  p.head = late(lg.head).head;
  p.torso = late(lg.torso).torso;
  for (const k of ['vA', 'hA']) { p[k][0] = late(lg.upper)[k][0]; p[k][1] = late(lg.fore)[k][1]; }
  // Overlap darf keine Hand in den Boden drücken: dann für diesen Arm ohne Nachlauf
  const { solvePose } = typeof module !== 'undefined' ? require('./rig.js') : window;
  const q = solvePose(p, who === 'grey' ? 1 : -1);
  for (const [k, e, h] of [['vA', 'e1', 'h1'], ['hA', 'e2', 'h2']])
    if (q[e][1] > S.GROUND - 6 || q[h][1] > S.GROUND - 6) p[k] = [...base[k]];
  // Moving Hold
  for (const [a, b] of BREATH[who]) if (f >= a && f <= b) {
    const env = Math.min(1, (f - a) / 4, (b - f) / 4), ph = who === 'grey' ? 0 : Math.PI;
    const s = Math.sin(2 * Math.PI * f / 20 + ph) * env;
    p.hip = [p.hip[0], p.hip[1] + 1.6 * s]; p.torso += 1.2 * s; p.head += 1.5 * s;
  }
  return p;
}
const E = { FIRST, LAST, SEG, LAG, LAG_AT, BREATH, EASE, raw, poseAt };
if (typeof window !== 'undefined') window.EINSER = E;
if (typeof module !== 'undefined') module.exports = E;
})();
