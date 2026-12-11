// ---------------------------------------------------------------
// Studie 02b – Combo: Grau nimmt Schwarz auseinander (Plan: studie-02-eigene/combo-plan.md)
// Schließt an Bild 24 des ersten Schlags an. 64 Bilder auf Einsern.
// Jeder Move ist neu posiert (keine Bibliothek): Keys (K) und Breakdowns (B) von Hand,
// die Zwischenbilder entstehen aus Spacing und Overlap und lassen sich im Editor nachkorrigieren.
// Winkel absolut: -90 = oben, 0 = rechts, 180 = links. vA/vB = vorne (zum Gegner), hA/hB = hinten.
// ---------------------------------------------------------------
(function () {
const FIRST = 1, LAST = 64;
const CHOREO = [
  { f: [1, 4],   text: 'Schritt rein',   grey: 'kurzer Schritt, Gewicht nach vorn', black: 'sieht es kommen, Deckung zieht hoch' },
  { f: [5, 8],   text: 'Jab 1',          grey: 'vordere Hand auf die Deckung, sofort zurück', black: 'Unterarme werden ins Gesicht gedrückt' },
  { f: [9, 12],  text: 'Jab 2',          grey: '1 Bild Ausholen, Treffer in 11', black: 'Deckung bricht auf, Ellbogen öffnen sich' },
  { f: [13, 22], text: 'Leberhaken',     grey: 'taucht ab, dreht aus der Hüfte, Treffer 18', black: 'klappt seitlich zusammen, Kopf kommt runter' },
  { f: [23, 32], text: 'Aufwärtshaken',  grey: 'lädt aus der Hocke, Treffer 27', black: 'auf die Zehen gehoben, biegt sich nach hinten' },
  { f: [33, 40], text: 'Kopfhaken',      grey: 'vordere Hand aus der Drehung, Treffer 36', black: 'Kopf peitscht weg, Beine verdrehen sich' },
  { f: [41, 48], text: 'Pause',          grey: 'setzt nach, dreht ein, lädt das Bein', black: 'taumelt, sucht Halt' },
  { f: [49, 56], text: 'Drehtritt',      grey: 'hinteres Bein in die Brust, Treffer 53', black: 'wird ausgehoben und fliegt' },
  { f: [57, 64], text: 'Ausklang',       grey: 'landet, zurück in die Deckung', black: 'schlägt auf, rutscht, bleibt liegen' },
];
const KEYFRAMES = { 1:'K', 4:'K', 6:'K', 8:'B', 10:'B', 11:'K', 13:'B', 16:'K', 18:'K', 20:'B', 22:'B', 24:'K',
                    26:'B', 27:'K', 29:'B', 32:'K', 34:'B', 36:'K', 38:'B', 41:'K', 44:'K', 48:'K', 50:'B',
                    53:'K', 54:'K', 56:'K', 58:'K', 60:'B', 64:'K' };
const L = (x, y, knee, s) => { const o = { foot: [x, y], knee }; if (s) o.s = s; return o; };

const G = {
  // Schritt rein
  1:  { hip:[359,306], torso:-78, tLen:.85, head:-61, vA:[45,-75],  hA:[85,-50],  vB:L(413,369,'f'), hB:L(292,369,'b') },
  4:  { hip:[384,308], torso:-74, tLen:.85, head:-58, vA:[40,-70],  hA:[80,-55],  vB:L(440,369,'f'), hB:L(318,369,'b') },
  // Jab 1 auf die Deckung
  6:  { hip:[394,306], torso:-70, tLen:.87, head:-55, vA:[-6,-3,1.1], hA:[82,-60], vB:L(442,369,'f'), hB:L(320,369,'b') },
  8:  { hip:[390,307], torso:-74, tLen:.86, head:-58, vA:[40,-60],  hA:[84,-56],  vB:L(442,369,'f'), hB:L(320,369,'b') },
  // Jab 2
  10: { hip:[392,308], torso:-76, tLen:.85, head:-60, vA:[62,-40],  hA:[85,-58],  vB:L(443,369,'f'), hB:L(320,369,'b') },
  11: { hip:[400,305], torso:-66, tLen:.88, head:-52, vA:[-10,-8,1.14], hA:[80,-62], vB:L(446,369,'f'), hB:L(322,369,'b') },
  // Leberhaken
  13: { hip:[404,310], torso:-72, tLen:.85, head:-58, vA:[50,-35],  hA:[86,-60],  vB:L(448,369,'f'), hB:L(324,369,'b') },
  16: { hip:[424,322], torso:-55, tLen:.80, head:-30, vA:[112,25],  hA:[60,-50],  vB:L(468,369,'f'), hB:L(350,369,'b') },
  18: { hip:[434,318], torso:-62, tLen:.84, head:-38, vA:[15,-10,1.15], hA:[60,-55], vB:L(470,369,'f'), hB:L(358,369,'b') },
  20: { hip:[436,319], torso:-60, tLen:.84, head:-38, vA:[12,-6,1.15],  hA:[62,-55], vB:L(470,369,'f'), hB:L(360,369,'b') },
  // Aufwärtshaken
  22: { hip:[436,324], torso:-64, tLen:.80, head:-42, vA:[70,-60],  hA:[110,-10], vB:L(472,369,'f'), hB:L(360,369,'b') },
  24: { hip:[440,328], torso:-68, tLen:.80, head:-44, vA:[60,-75],  hA:[105,-25], vB:L(474,369,'f'), hB:L(362,369,'b') },
  26: { hip:[450,320], torso:-74, tLen:.86, head:-52, vA:[62,-80],  hA:[85,-70,1.04], vB:L(478,369,'f'), hB:L(366,369,'b') },
  27: { hip:[456,322], torso:-74, tLen:.84, head:-54, vA:[65,-82],  hA:[66,-66,1.1], vB:L(482,369,'f'), hB:L(370,369,'b') },
  29: { hip:[458,302], torso:-84, tLen:.93, head:-66, vA:[78,-82],  hA:[-62,-92,1.05], vB:L(482,369,'f'), hB:L(374,366,'b') },
  // Kopfhaken
  32: { hip:[466,305], torso:-80, tLen:.88, head:-60, vA:[25,-150], hA:[90,-52],  vB:L(492,369,'f'), hB:L(382,369,'b') },
  34: { hip:[472,303], torso:-70, tLen:.88, head:-55, vA:[-80,-30], hA:[92,-55],  vB:L(498,369,'f'), hB:L(390,369,'b') },
  36: { hip:[476,302], torso:-64, tLen:.90, head:-50, vA:[-70,15,1.05], hA:[95,-55], vB:L(500,369,'f'), hB:L(394,369,'b') },
  38: { hip:[478,303], torso:-66, tLen:.89, head:-52, vA:[-40,-165], hA:[95,-55], vB:L(500,369,'f'), hB:L(396,369,'b') },
  // Pause: eindrehen, Bein laden
  41: { hip:[476,306], torso:-80, tLen:.86, head:-62, vA:[40,-80],  hA:[88,-55],  vB:L(500,369,'f'), hB:L(396,369,'b') },
  44: { hip:[486,306], torso:-92, tLen:.86, head:-70, vA:[70,-85],  hA:[95,-70],  vB:L(504,369,'f'), hB:L(432,369,'b') },
  48: { hip:[488,304], torso:-110, tLen:.85, head:-50, vA:[110,-110], hA:[130,-100], vB:L(500,369,'f'), hB:L(482,318,'f',.72) },
  // Drehtritt
  50: { hip:[490,300], torso:-140, tLen:.86, head:-70, vA:[160,-150], hA:[-170,170], vB:L(500,369,'f'), hB:L(514,298,'f',.62) },
  53: { hip:[494,296], torso:-165, tLen:.90, head:-100, vA:[150,100], hA:[-150,-170], vB:L(500,369,'f'), hB:L(568,276,'b') },
  54: { hip:[496,296], torso:-162, tLen:.90, head:-104, vA:[148,104], hA:[-148,-172], vB:L(500,369,'f'), hB:L(572,278,'b') },
  56: { hip:[498,300], torso:-125, tLen:.86, head:-75, vA:[140,-150], hA:[170,-160], vB:L(500,369,'f'), hB:L(530,322,'f',.7) },
  // Landung, zurück in die Deckung
  58: { hip:[506,306], torso:-100, tLen:.85, head:-72, vA:[60,-80],  hA:[92,-58],  vB:L(470,369,'f'), hB:L(552,369,'f') },
  60: { hip:[500,310], torso:-86, tLen:.84, head:-64, vA:[50,-78],  hA:[88,-52],  vB:L(456,369,'f'), hB:L(550,369,'f') },
  64: { hip:[494,306], torso:-78, tLen:.85, head:-62, vA:[45,-75],  hA:[85,-50],  vB:L(442,369,'b'), hB:L(546,369,'f') },
};

const B = {
  // sieht es kommen
  1:  { hip:[528,306], torso:-100, tLen:.88, head:-114, vA:[135,-105], hA:[95,-130], vB:L(474,369,'f'), hB:L(590,369,'b') },
  4:  { hip:[528,308], torso:-102, tLen:.87, head:-120, vA:[128,-100], hA:[100,-118], vB:L(474,369,'f'), hB:L(590,369,'b') },
  6:  { hip:[528,308], torso:-102, tLen:.87, head:-120, vA:[130,-102], hA:[100,-118], vB:L(474,369,'f'), hB:L(590,369,'b') },
  // Deckung wird zurückgedrückt
  8:  { hip:[533,307], torso:-95,  tLen:.87, head:-106, vA:[118,-114], hA:[96,-124], vB:L(476,369,'f'), hB:L(592,369,'b') },
  10: { hip:[533,307], torso:-100, tLen:.87, head:-116, vA:[130,-104], hA:[98,-124], vB:L(478,369,'f'), hB:L(592,369,'b') },
  11: { hip:[533,307], torso:-100, tLen:.87, head:-116, vA:[132,-104], hA:[98,-124], vB:L(478,369,'f'), hB:L(592,369,'b') },
  // Deckung bricht auf
  13: { hip:[540,306], torso:-86,  tLen:.90, head:-78,  vA:[-165,-125], hA:[-55,-100], vB:L(484,369,'f'), hB:L(598,369,'b') },
  16: { hip:[540,307], torso:-94,  tLen:.88, head:-100, vA:[-170,-135], hA:[60,-125], vB:L(486,369,'f'), hB:L(598,369,'b') },
  18: { hip:[538,307], torso:-95,  tLen:.88, head:-104, vA:[-165,-130], hA:[70,-125], vB:L(486,369,'f'), hB:L(598,369,'b') },
  // klappt seitlich zusammen
  20: { hip:[552,313], torso:-108, tLen:.78, head:155, vA:[105,165], hA:[70,175], vB:L(492,369,'f'), hB:L(600,369,'f') },
  22: { hip:[556,317], torso:-105, tLen:.75, head:150, vA:[100,160], hA:[75,170], vB:L(508,369,'f'), hB:L(594,369,'f') },
  24: { hip:[556,316], torso:-106, tLen:.76, head:152, vA:[98,158],  hA:[76,168], vB:L(508,369,'f'), hB:L(594,369,'f') },
  26: { hip:[556,314], torso:-108, tLen:.79, head:158, vA:[98,156],  hA:[76,166], vB:L(508,369,'f'), hB:L(594,369,'f') },
  27: { hip:[555,312], torso:-108, tLen:.82, head:-160, vA:[100,155], hA:[78,165], vB:L(508,369,'f'), hB:L(594,369,'f') },
  // auf die Zehen gehoben
  29: { hip:[556,296], torso:-70,  tLen:.93, head:-30,  vA:[-150,-120], hA:[-25,-45], vB:L(506,364,'f'), hB:L(604,366,'b') },
  32: { hip:[560,298], torso:-86,  tLen:.90, head:-75,  vA:[125,150], hA:[-10,-60], vB:L(516,368,'f'), hB:L(608,369,'b') },
  34: { hip:[560,298], torso:-87,  tLen:.90, head:-78,  vA:[122,148], hA:[-8,-62],  vB:L(518,369,'f'), hB:L(608,369,'b') },
  36: { hip:[560,298], torso:-86,  tLen:.90, head:-76,  vA:[120,150], hA:[-10,-60], vB:L(518,369,'f'), hB:L(608,369,'b') },
  // Kopf peitscht weg, Beine verdrehen sich
  38: { hip:[568,302], torso:-66,  tLen:.88, head:5,    vA:[-120,-60], hA:[20,60],   vB:L(546,369,'f'), hB:L(614,369,'b') },
  41: { hip:[580,300], torso:-62,  tLen:.86, head:-5,   vA:[60,100],   hA:[30,80],   vB:L(560,369,'f'), hB:L(630,366,'b') },
  // taumelt, sucht Halt
  44: { hip:[590,302], torso:-80,  tLen:.85, head:-40,  vA:[100,110],  hA:[40,10],   vB:L(566,369,'f'), hB:L(628,369,'f') },
  48: { hip:[582,303], torso:-100, tLen:.86, head:-112, vA:[110,120],  hA:[80,95], vB:L(546,369,'f'), hB:L(618,369,'f') },
  50: { hip:[582,303], torso:-102, tLen:.86, head:-118, vA:[115,125],  hA:[82,98], vB:L(546,369,'f'), hB:L(618,369,'f') },
  53: { hip:[582,303], torso:-100, tLen:.86, head:-116, vA:[115,124],  hA:[82,96], vB:L(546,369,'f'), hB:L(618,369,'f') },
  // ausgehoben, fliegt
  54: { hip:[598,300], torso:-62,  tLen:.90, head:-140, vA:[175,165],  hA:[-170,175], vB:L(560,360,'f'), hB:L(614,369,'b') },
  56: { hip:[650,284], torso:-25,  tLen:.92, head:-20,  vA:[-160,-150], hA:[-175,170], vB:L(570,300,'f'), hB:L(574,318,'b') },
  // schlägt auf, rutscht, bleibt liegen
  58: { hip:[700,348], torso:-10,  tLen:.90, head:0,    vA:[-110,-150], hA:[-60,-100], vB:L(660,290,'b'), hB:L(648,302,'b') },
  60: { hip:[716,352], torso:-6,   tLen:.90, head:5,    vA:[-150,170],  hA:[-40,-20],  vB:L(632,346,'b'), hB:L(636,360,'b') },
  64: { hip:[726,356], torso:-3,   tLen:.90, head:2,    vA:[175,178],   hA:[-10,5],    vB:L(640,362,'b'), hB:L(642,346,'b') },
};

// ---------------------------------------------------------------
// Einser: Zwischenbilder aus Keys/Breakdowns (wie beim ersten Schlag)
//  - SPACING: Lage jedes Zwischenbildes zwischen seinen beiden Posen (0 = vorige, 1 = nächste); fehlt ein Wert: gleichmäßig
//  - Overlap: jedes Körperteil bekommt eine eigene Kurve t^e (e > 1 hängt nach, e < 1 führt)
// ---------------------------------------------------------------
const SPACING = {
  grey:  { 2:.25, 3:.7,  5:.6,  7:.55, 9:.5,  12:.5,  14:.3, 15:.7,  17:.6,  19:.5, 21:.5, 23:.6,  25:.35,  28:.65,
           30:.45, 31:.8,  33:.4, 35:.6,  37:.6,  39:.4, 40:.75,  42:.3, 43:.7,  45:.2, 46:.5, 47:.8,  49:.5,
           51:.3, 52:.7,  55:.4,  57:.6,  59:.55,  61:.4, 62:.7, 63:.9 },
  black: { 2:.3, 3:.75,  5:.5,  7:.75, 9:.5,  12:.8,  14:.5, 15:.8,  17:.5,  19:.75, 21:.6,  28:.8,
           30:.35, 31:.7,  37:.8,  39:.5, 40:.8,  42:.4, 43:.75,  45:.25, 46:.5, 47:.75,  49:.5,  51:.5, 52:.8,
           55:.55,  57:.45,  59:.6,  61:.5, 62:.8, 63:.95 },
};
const LAG = { head: 1.5, upper: 1.15, fore: 1.6, torso: 1, hip: 1, legs: 1 };
const LAG_AT = {                                                                          // je Abschnitt (Startbild)
  grey:  { 16: { hip: .8, torso: .85, fore: 1.7 },                                      // Leberhaken: Hüfte dreht zuerst
           24: { hip: .8, torso: .9, upper: 1.2, fore: 1.5 },                           // Aufwärtshaken aus den Beinen
           26: { fore: 1.3 },
           32: { hip: .85, fore: 1.6 },                                                 // Kopfhaken: Unterarm peitscht nach
           44: { torso: .8 },
           50: { torso: .85, legs: .75, upper: 1.3 } },                                 // Tritt: Fuß kommt früh an
  black: { 11: { head: .6, upper: 1.4, fore: 1.8 },                                     // Deckung bricht: Kopf zuckt zuerst
           18: { torso: .8, hip: .7, head: 1.6, fore: 1.8 },                            // Leber: Rumpf klappt zuerst, Kopf hängt nach
           27: { head: .5, torso: .8, hip: 1.6, legs: 1.8, upper: 1.5, fore: 2 },       // Kinn: Kopf zuerst, Hüfte zuletzt
           36: { head: .45, hip: 1.5, legs: 1.6, fore: 2 },                             // Kopf peitscht weg
           53: { torso: .7, hip: .8, head: 1.8, upper: 1.6, fore: 2.2 },                // Brust zuerst, Kopf und Arme hängen nach
           54: { head: 1.4, legs: 1.5, fore: 1.6 },
           56: { head: 1.5, legs: 1.4 },
           58: { head: 1.6, fore: 1.8, legs: 1.4 } },                                   // Aufprall: Kopf und Glieder federn nach
};
function bake(who, P, spacing) {   // spacing: optional eigene Werte (Editor), sonst SPACING
  const lerp = (typeof lerpPose !== 'undefined') ? lerpPose : require('./rig.js').lerpPose;
  const ks = Object.keys(P).map(Number).sort((a, b) => a - b), out = {};
  for (let f = FIRST; f <= LAST; f++) {
    if (P[f]) { out[f] = JSON.parse(JSON.stringify(P[f])); continue; }
    const a = ks.filter(k => k < f).pop(), b = ks.find(k => k > f);
    const sp = Object.assign({}, SPACING[who], spacing || {});
    const t = sp[f] ?? (f - a) / (b - a);
    const Lg = Object.assign({}, LAG, (LAG_AT[who] || {})[a]);
    const at = e => lerp(P[a], P[b], Math.pow(t, e));
    const q = at(1), h = at(Lg.head), u = at(Lg.upper), fo = at(Lg.fore), to = at(Lg.torso), hp = at(Lg.hip), lg = at(Lg.legs);
    const r = v => Math.round(v * 10) / 10, r2 = v => Math.round(v * 100) / 100;
    const arm = k => { const v = [r(u[k][0]), r(fo[k][1])]; const s2 = r2(q[k][2]); if (Math.abs(s2 - 1) > .005) v.push(s2); return v; };
    const leg = l => { const o = { foot: [r(lg[l].foot[0]), r(lg[l].foot[1])], knee: lg[l].knee }; if (Math.abs(lg[l].s - 1) > .005) o.s = r2(lg[l].s); return o; };
    out[f] = { hip: [r(hp.hip[0]), r(hp.hip[1])], torso: r(to.torso), tLen: r2(q.tLen), head: r(h.head),
               vA: arm('vA'), hA: arm('hA'), vB: leg('vB'), hB: leg('hB') };
  }
  return out;
}
const S = { first: FIRST, last: LAST, label: 'Combo 1–64 (Studie 02b)', CHOREO, KEYFRAMES,
            KEYS_GREY: bake('grey', G), KEYS_BLACK: bake('black', B), SPACING, LAG, LAG_AT, bake, POSES_GREY: G, POSES_BLACK: B };
if (typeof window !== 'undefined') (window.SECTIONS = window.SECTIONS || {})['combo'] = S;
if (typeof module !== 'undefined') module.exports = S;
})();
