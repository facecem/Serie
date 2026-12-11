// ---------------------------------------------------------------
// Studie 02 – ein einziger Schlag (Plan: studie-02-eigene/plan.md)
// Grau (links, facing +1) schlägt eine hintere Gerade ins Gesicht von Schwarz (rechts, facing -1).
// 24 Bilder auf Einsern. Hier stehen nur Keys (K) und Breakdowns (B); die übrigen Bilder
// zeigen bis zum Ausarbeiten die vorige Pose (Blocking).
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
  12: { hip:[384,304], torso:-62, tLen:0.90, head:-36, vA:[100,-65], hA:[-18,-18,1.04],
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
  12: { hip:[510,306], torso:-97,  tLen:0.88, head:-92,  vA:[125,-140], hA:[92,-125],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  14: { hip:[513,306], torso:-80,  tLen:0.90, head:-46,  vA:[175,-140], hA:[50,-80],
        vB:{foot:[456,369],knee:'f'}, hB:{foot:[574,369],knee:'b'} },
  17: { hip:[526,308], torso:-70,  tLen:0.90, head:-58,  vA:[155,-150], hA:[60,-95],
        vB:{foot:[460,369],knee:'f'}, hB:{foot:[588,369],knee:'b'} },
  20: { hip:[533,310], torso:-80,  tLen:0.88, head:-95,  vA:[138,-112], hA:[88,-125],
        vB:{foot:[470,369],knee:'f'}, hB:{foot:[590,369],knee:'b'} },
  24: { hip:[528,306], torso:-100, tLen:0.88, head:-114, vA:[135,-105], hA:[95,-130],
        vB:{foot:[474,369],knee:'f'}, hB:{foot:[590,369],knee:'b'} },
};
// Blocking: jedes Bild bekommt die Pose des vorigen Keys/Breakdowns
const step = K => { const o = {}; let last; for (let f = 1; f <= 24; f++) { if (K[f]) last = K[f]; o[f] = JSON.parse(JSON.stringify(last)); } return o; };
const S = { first: 1, last: 24, label: 'Schlag 1–24 (Studie 02)', CHOREO, KEYFRAMES, KEYS_GREY: step(G), KEYS_BLACK: step(B), POSES_GREY: G, POSES_BLACK: B };
if (typeof window !== 'undefined') (window.SECTIONS = window.SECTIONS || {})['schlag'] = S;
if (typeof module !== 'undefined') module.exports = S;
})();
