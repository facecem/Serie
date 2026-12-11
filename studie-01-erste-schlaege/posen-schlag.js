// ---------------------------------------------------------------
// Studie 02 – ein einziger Schlag (Plan: studie-02-eigene/plan.md)
// Grau (links, facing +1) schlägt eine hintere Gerade ins Gesicht von Schwarz (rechts, facing -1).
// 24 Bilder auf Einsern: Keys (K) und Breakdowns (B) von Hand, die Zwischenbilder entstehen aus
// Spacing und Overlap (unten) und können im Editor einzeln nachkorrigiert werden.
// Winkel absolut: -90 = oben, 0 = rechts, 180 = links. vA/vB = vorne (zum Gegner), hA/hB = hinten.
// ---------------------------------------------------------------
(function () {
const CHOREO = [
  { f: [1, 4],   text: 'Deckung',   grey: 'wippt leicht, Fäuste am Kinn', black: 'wippt gegenphasig, Fäuste am Kinn' },
  { f: [5, 9],   text: 'Ausholen',  grey: 'Gewicht nach hinten, Schulter und Ellbogen drehen zurück', black: 'merkt nichts' },
  { f: [10, 11], text: 'Losgehen',  grey: 'Hüfte dreht zuerst nach vorn, der Arm folgt (11 = Wisch)', black: '–' },
  { f: [12, 14], text: 'Treffer',   grey: 'Arm gestreckt ins Gesicht, drückt nach', black: 'Kopf schnappt zurück, Schultern folgen, Hüfte zuletzt' },
  { f: [15, 24], text: 'Ausklang',  grey: 'zieht zurück in die Deckung', black: 'taumelt einen Schritt zurück, federt nach und fängt sich' },
];
const KEYFRAMES = { 1: 'K', 5: 'K', 9: 'K', 10: 'B', 12: 'K', 14: 'K', 17: 'B', 20: 'B', 24: 'K' };

const G = {
  1:  { hip:[358,306], torso:-78, tLen:0.85, head:-62, vA:[45,-75],  hA:[85,-50],
        vB:{foot:[412,369],knee:'f'}, hB:{foot:[290,369],knee:'b'} },
  5:  { hip:[356,309], torso:-80, tLen:0.84, head:-60, vA:[48,-72],  hA:[88,-48],
        vB:{foot:[412,369],knee:'f'}, hB:{foot:[290,369],knee:'b'} },
  9:  { hip:[342,313], torso:-100, tLen:0.83, head:-72, vA:[15,-35],  hA:[128,-62],
        vB:{foot:[412,369],knee:'f'}, hB:{foot:[290,369],knee:'b'} },
  10: { hip:[356,309], torso:-84, tLen:0.85, head:-64, vA:[60,-75],  hA:[140,-30],
        vB:{foot:[412,369],knee:'f'}, hB:{foot:[291,369],knee:'b'} },
  12: { hip:[384,304], torso:-62, tLen:0.90, head:-36, vA:[100,-65], hA:[-18,-18,1.09],
        vB:{foot:[414,369],knee:'f'}, hB:{foot:[298,367],knee:'b',s:1.04} },
  14: { hip:[388,305], torso:-60, tLen:0.90, head:-40, vA:[100,-70], hA:[-20,-20,1.06],
        vB:{foot:[414,369],knee:'f'}, hB:{foot:[298,367],knee:'b',s:1.04} },
  17: { hip:[376,306], torso:-68, tLen:0.88, head:-50, vA:[75,-65],  hA:[40,-40],
        vB:{foot:[414,369],knee:'f'}, hB:{foot:[296,369],knee:'b'} },
  20: { hip:[364,307], torso:-75, tLen:0.86, head:-58, vA:[50,-72],  hA:[80,-55],
        vB:{foot:[413,369],knee:'f'}, hB:{foot:[293,369],knee:'b'} },
  24: { hip:[359,306], torso:-78, tLen:0.85, head:-61, vA:[45,-75],  hA:[85,-50],
        vB:{foot:[413,369],knee:'f'}, hB:{foot:[292,369],knee:'b'} },
};
const B = {
  1:  { hip:[510,306], torso:-100, tLen:0.88, head:-115, vA:[135,-105], hA:[95,-130],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  5:  { hip:[510,303], torso:-98,  tLen:0.88, head:-118, vA:[132,-108], hA:[92,-132],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  9:  { hip:[510,307], torso:-101, tLen:0.87, head:-114, vA:[136,-104], hA:[96,-128],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  10: { hip:[510,306], torso:-100, tLen:0.88, head:-115, vA:[135,-105], hA:[95,-130],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  12: { hip:[510,306], torso:-97,  tLen:0.88, head:-100,  vA:[125,-140], hA:[92,-125],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  14: { hip:[513,306], torso:-80,  tLen:0.90, head:-46,  vA:[150,-100], hA:[50,-80],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  17: { hip:[526,308], torso:-70,  tLen:0.90, head:-58,  vA:[140,-110], hA:[60,-95],
        vB:{foot:[460,369],knee:'f'}, hB:{foot:[588,369],knee:'b'} },
  20: { hip:[533,310], torso:-80,  tLen:0.88, head:-95,  vA:[138,-112], hA:[88,-125],
        vB:{foot:[470,369],knee:'f'}, hB:{foot:[590,369],knee:'b'} },
  24: { hip:[528,306], torso:-100, tLen:0.88, head:-114, vA:[135,-105], hA:[95,-130],
        vB:{foot:[474,369],knee:'f'}, hB:{foot:[590,369],knee:'b'} },
};
// ---------------------------------------------------------------
// Einser: alle 24 Bilder aus Keys/Breakdowns
//  - SPACING: Lage jedes Zwischenbildes zwischen seinen beiden Posen (0 = vorige, 1 = nächste)
//  - Winkel werden gedreht (FK), dadurch laufen Fäuste und Kopf auf Bögen
//  - Overlap: jedes Körperteil bekommt eine eigene Kurve t^e (e > 1 hängt nach, e < 1 führt)
// ---------------------------------------------------------------
const SPACING = {
  grey:  { 2:.15, 3:.45, 4:.8,   6:.2, 7:.55, 8:.85,   11:.6,   13:.6,   15:.4, 16:.75,   18:.35, 19:.7,   21:.3, 22:.6, 23:.85 },
  black: { 2:.2, 3:.55, 4:.85,   6:.2, 7:.5, 8:.8,     11:.1,   13:.65,  15:.4, 16:.75,   18:.35, 19:.7,   21:.3, 22:.6, 23:.85 },
};
const LAG = { head: 1.5, upper: 1.15, fore: 1.6, torso: 1, hip: 1, legs: 1 };           // Standard
const LAG_AT = {                                                                         // je Abschnitt (Startbild)
  grey:  { 10: { hip: .8, torso: .85, upper: 1.2, fore: 1.7 },                         // Hüfte führt, Unterarm peitscht nach
           14: { fore: 1.3 } },
  black: { 12: { head: .55, torso: 1, hip: 1.9, legs: 1.9, upper: 1.4, fore: 2 },       // Kopf zuerst, Hüfte zuletzt
           14: { head: 1.3, hip: 1.3, fore: 1.8 } },
};
function bake(who, P, spacing) {   // spacing: optional eigene Werte (Editor), sonst SPACING
  const lerp = (typeof lerpPose !== 'undefined') ? lerpPose : require('./rig.js').lerpPose;
  const ks = Object.keys(P).map(Number).sort((a, b) => a - b), out = {};
  for (let f = 1; f <= 24; f++) {
    if (P[f]) { out[f] = JSON.parse(JSON.stringify(P[f])); continue; }
    const a = ks.filter(k => k < f).pop(), b = ks.find(k => k > f);
    const sp = Object.assign({}, SPACING[who], spacing || {});
    const t = sp[f] ?? (f - a) / (b - a);
    const L = Object.assign({}, LAG, (LAG_AT[who] || {})[a]);
    const at = e => lerp(P[a], P[b], Math.pow(t, e));
    const q = at(1), h = at(L.head), u = at(L.upper), fo = at(L.fore), to = at(L.torso), hp = at(L.hip), lg = at(L.legs);
    const r = v => Math.round(v * 10) / 10, r2 = v => Math.round(v * 100) / 100;
    const arm = k => { const v = [r(u[k][0]), r(fo[k][1])]; const s2 = r2(q[k][2]); if (Math.abs(s2 - 1) > .005) v.push(s2); return v; };
    const leg = l => { const o = { foot: [r(lg[l].foot[0]), r(lg[l].foot[1])], knee: lg[l].knee }; if (Math.abs(lg[l].s - 1) > .005) o.s = r2(lg[l].s); return o; };
    out[f] = { hip: [r(hp.hip[0]), r(hp.hip[1])], torso: r(to.torso), tLen: r2(q.tLen), head: r(h.head),
               vA: arm('vA'), hA: arm('hA'), vB: leg('vB'), hB: leg('hB') };
  }
  return out;
}
const S = { first: 1, last: 24, label: 'Schlag 1–24 (Studie 02)', CHOREO, KEYFRAMES, KEYS_GREY: bake('grey', G), KEYS_BLACK: bake('black', B), SPACING, LAG, LAG_AT, bake, POSES_GREY: G, POSES_BLACK: B };
if (typeof window !== 'undefined') (window.SECTIONS = window.SECTIONS || {})['schlag'] = S;
if (typeof module !== 'undefined') module.exports = S;
})();
