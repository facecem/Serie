// ---------------------------------------------------------------
// Studie 04 – Konter: Keys (K) und Breakdowns (B)
// Winkel absolut: -90 = oben, 0 = rechts, 180 = links. vA/vB = vorn (zum Gegner), hA/hB = hinten.
// Schwarz wird GESPIEGELT notiert (schaut nach rechts, x' = W - x) und mit M() zurückgespiegelt.
// So gelten für beide Figuren dieselben Winkel: 0 = zum Gegner.
// Kontakte zielen per Arm-IK auf die echte Stelle des Gegners im selben Bild.
// ---------------------------------------------------------------
(function () {
const R = typeof module !== 'undefined' ? require('./rig.js') : window;
const { solvePose } = R;
const W = 854, GROUND = 369;
const D = Math.PI / 180;
const L = (x, y, knee, s) => { const o = { foot: [x, y], knee }; if (s) o.s = s; return o; };

// Spiegeln: gespiegelt notierte Pose von Schwarz -> echte Pose
const mw = a => { let r = 180 - a; while (r > 180) r -= 360; while (r < -180) r += 360; return r; };
function M(P) {
  return { hip: [W - P.hip[0], P.hip[1]], torso: mw(P.torso), tLen: P.tLen, head: mw(P.head),
    vA: [mw(P.vA[0]), mw(P.vA[1]), P.vA[2] || 1], hA: [mw(P.hA[0]), mw(P.hA[1]), P.hA[2] || 1],
    vB: { ...P.vB, foot: [W - P.vB.foot[0], P.vB.foot[1]] }, hB: { ...P.hB, foot: [W - P.hB.foot[0], P.hB.foot[1]] } };
}
const ptsG = P => solvePose(P, 1);
const ptsB = Pm => solvePose(M(Pm), -1);          // echte Punkte von Schwarz
const mirP = p => [W - p[0], p[1]];

// Arm-IK: Hand an Ziel T, Schulter = Hals. elbow 'down' | 'up'. Dehnung höchstens maxS.
function armIK(neck, T, elbow = 'down', maxS = 1.15) {
  const dx = T[0] - neck[0], dy = T[1] - neck[1], d = Math.hypot(dx, dy);
  const s = Math.min(maxS, Math.max(1, d / 60.5));
  const u = 34 * s, f = 27 * s, dd = Math.min(d, u + f - 0.01);
  const a = Math.acos(Math.max(-1, Math.min(1, (u * u + dd * dd - f * f) / (2 * u * dd))));
  const base = Math.atan2(dy, dx);
  const cand = [base + a, base - a].map(ang => {
    const e = [neck[0] + Math.cos(ang) * u, neck[1] + Math.sin(ang) * u];
    return { ang, e, fore: Math.atan2(neck[1] + dy - e[1], neck[0] + dx - e[0]) };
  });
  const c = (elbow === 'down') === (cand[0].e[1] > cand[1].e[1]) ? cand[0] : cand[1];
  return [c.ang / D, c.fore / D, s];
}
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];

// Grundpose Deckung (nach rechts schauend), x = Hüfte
const guard = (x, y = 306, o = {}) => Object.assign(
  { hip: [x, y], torso: -78, tLen: .85, head: -61, vA: [45, -75], hA: [85, -50], vB: L(x + 54, GROUND, 'f'), hB: L(x - 67, GROUND, 'b') }, o);

const G = {}, Bm = {};   // Grau echt, Schwarz gespiegelt

// --- 1–16: Abtasten, Schwarz kommt rein ---------------------------------
G[1]  = guard(360);
Bm[1] = guard(294, 306, { vB: L(348, GROUND, 'f'), hB: L(227, GROUND, 'b') });          // echt Hüfte 560
G[8]  = guard(360, 309, { torso: -76, head: -58 });                                     // Wippen
Bm[8] = guard(318, 304, { torso: -76, vB: L(372, 354, 'f'), hB: L(240, GROUND, 'b') }); // Schritt: vorderer Fuß in der Luft
G[16] = guard(360, 306);
Bm[16] = guard(364, 308, { torso: -77, vB: L(416, GROUND, 'f'), hB: L(300, GROUND, 'b') }); // echt Hüfte 490

// --- 17–28: Jab von Schwarz, Grau blockt -----------------------------------
G[18] = guard(360, 306);
Bm[18] = guard(360, 309, { torso: -82, head: -66, vA: [62, -58], vB: L(416, GROUND, 'f'), hB: L(300, GROUND, 'b') }); // Ausholen: Hand sinkt, Gewicht zurück
G[21] = guard(355, 307, { torso: -86, head: -74, vA: [72, -98], hA: [96, -74] });        // Ruck: Deckung ins Gesicht
Bm[21] = guard(372, 305, { torso: -66, tLen: .88, head: -52, hA: [80, -62], vB: L(418, GROUND, 'f'), hB: L(300, GROUND, 'b') });
{ const g = ptsG(G[21]), nb = ptsB(Bm[21]).neck;                                          // Faust auf die vordere Deckungshand von Grau
  const T = [g.h1[0] + 12, g.h1[1] - 2];
  Bm[21].vA = armIK(mirP(nb), mirP(T), 'down'); }
G[26] = guard(358, 306);
Bm[26] = guard(364, 307, { vB: L(416, GROUND, 'f'), hB: L(300, GROUND, 'b') });

// --- 29–44: hintere Gerade von Schwarz ins Leere, Grau taucht ab -----------
G[30] = guard(360, 307, { torso: -80, head: -64 });
Bm[30] = guard(356, 310, { torso: -100, head: -80, vA: [40, -85], hA: [155, -20], vB: L(416, GROUND, 'f'), hB: L(300, GROUND, 'b') }); // weit ausgeholt
G[33] = guard(354, 318, { torso: -66, head: -44, vA: [55, -70], hA: [80, -40], vB: L(406, GROUND, 'f'), hB: L(272, GROUND, 'b') }); // liest es, sinkt schon
Bm[33] = guard(364, 308, { torso: -82, head: -66, vA: [55, -90], hA: [90, -10], vB: L(416, GROUND, 'f'), hB: L(300, GROUND, 'b') }); // Hüfte dreht vor, Arm noch hinten
G[35] = guard(340, 342, { torso: -60, head: -40, vA: [62, -58], hA: [95, -30], vB: L(398, GROUND, 'f'), hB: L(256, GROUND, 'b') }); // abgetaucht, unter der Faust
Bm[35] = guard(370, 308, { torso: -66, tLen: .9, head: -48, vA: [95, -110], vB: L(418, GROUND, 'f'), hB: L(300, GROUND, 'b') });
{ const nb = ptsB(Bm[35]).neck; const T = [378, 240];                                    // dahin, wo der Kopf von Grau eben war
  Bm[35].hA = armIK(mirP(nb), mirP(T), 'down', 1.18); }
G[39] = guard(330, 348, { torso: -66, head: -52, vA: [75, -40], hA: [92, -30], vB: L(392, GROUND, 'f'), hB: L(246, GROUND, 'b') }); // geladen in der Hocke
Bm[39] = guard(372, 312, { torso: -60, tLen: .9, head: -44, vA: [100, -80], hA: [-14, -18, 1.05], vB: L(404, GROUND, 'f'), hB: L(302, 366, 'b') }); // überstreckt, Arm noch vorn, kippt vor

// --- 45–60: Grau kontert mit dem Haken zum Körper ---------------------------
G[45] = guard(358, 336, { torso: -60, head: -36, vA: [100, 20], hA: [60, -60], vB: L(420, 360, 'f'), hB: L(276, GROUND, 'b') }); // Schritt rein, Hüfte dreht, Arm noch tief
Bm[45] = guard(372, 312, { torso: -66, tLen: .9, head: -50, vA: [100, -70], hA: [40, 70, 1.05], vB: L(404, GROUND, 'f'), hB: L(302, GROUND, 'f') }); // will sich fangen
G[48] = guard(378, 328, { torso: -58, tLen: .85, head: -20, hA: [60, -62], vB: L(430, GROUND, 'f'), hB: L(296, GROUND, 'b') });
Bm[48] = guard(372, 312, { torso: -76, tLen: .9, head: -62, vA: [-130, -80], hA: [60, 80], vB: L(404, GROUND, 'f'), hB: L(302, GROUND, 'f') }); // Arm reißt zum Ausbalancieren hoch
{ const g = ptsG(G[48]), b = ptsB(Bm[48]); const T = lerp(b.hip, b.neck, 0.4);          // Leber: unterer Rumpf von Schwarz
  G[48].vA = armIK(g.neck, [T[0] - 14, T[1]], 'down', 1.2); }
G[56] = guard(378, 330, { torso: -70, tLen: .86, head: -70, vA: [55, 12, 1.05], hA: [60, -62], vB: L(430, GROUND, 'f'), hB: L(296, GROUND, 'b') }); // drückt nach, Arm bleibt tief
Bm[56] = guard(330, 322, { torso: -50, tLen: .86, head: 20, vA: [110, 60], hA: [80, 120], vB: L(386, GROUND, 'f'), hB: L(276, GROUND, 'f') }); // klappt ein, Kopf vor, Knie vor

// --- 61–72: Pause ------------------------------------------------------------
G[62] = guard(386, 336, { torso: -70, head: -50, vA: [40, -80], hA: [130, 60], vB: L(436, GROUND, 'f'), hB: L(304, GROUND, 'b') }); // lädt, hintere Hand tief
Bm[62] = guard(322, 318, { torso: -62, tLen: .86, head: -28, vA: [80, 20], hA: [100, 40], vB: L(376, GROUND, 'f'), hB: L(262, GROUND, 'f') }); // halber Schritt zurück, Deckung tief
G[70] = guard(420, 326, { torso: -72, head: -60, vA: [40, -80], hA: [100, 30], vB: L(470, GROUND, 'f'), hB: L(340, 366, 'b') }); // Schritt rein, noch tief
Bm[70] = guard(322, 318, { torso: -64, tLen: .86, head: -30, vA: [80, 25], hA: [100, 40], vB: L(376, GROUND, 'f'), hB: L(262, GROUND, 'f') });

// --- 73–96: Finisher Aufwärtshaken -------------------------------------------
G[74] = guard(446, 320, { torso: -76, tLen: .9, head: -118, vA: [60, -90], vB: L(488, GROUND, 'f'), hB: L(372, 362, 'b') }); // ganz nah, von unten
Bm[74] = guard(316, 314, { torso: -68, tLen: .88, head: -50, vA: [80, 10], hA: [100, 30], vB: L(370, GROUND, 'f'), hB: L(262, GROUND, 'f') });
{ const g = ptsG(G[74]), b = ptsB(Bm[74]); const T = [b.head[0] - 6, b.head[1] + 20];      // Kinn
  G[74].hA = armIK(g.neck, T, 'down', 1.15); }
G[84] = guard(452, 296, { torso: -86, tLen: .94, head: -76, vA: [70, -80], hA: [-74, -88, 1.08], vB: L(490, GROUND, 'f'), hB: L(386, 358, 'b') }); // Arm schießt durch, auf dem Ballen
Bm[84] = guard(312, 288, { torso: -118, tLen: .94, head: -165, vA: [-125, -150], hA: [175, 150], vB: L(364, 363, 'b'), hB: L(266, 366, 'f') }); // auf den Zehen, Rücken biegt sich, Arme fliegen
G[90] = guard(436, 304, { torso: -80, head: -62, vA: [50, -80], hA: [30, -70], vB: L(486, GROUND, 'f'), hB: L(372, GROUND, 'b') });
Bm[90] = guard(256, 232, { torso: -165, tLen: .92, head: -178, vA: [-30, -10], hA: [20, 30], vB: L(328, 258, 'f'), hB: L(320, 280, 'f') }); // fliegt im Bogen, Beine hängen nach
// --- 97–144: Aufprall, Ausklang -----------------------------------------------
G[96] = guard(416, 306);
Bm[96] = guard(224, 346, { torso: 176, tLen: .92, head: 178, vA: [-120, -150], hA: [-160, 170], vB: L(302, 318, 'f'), hB: L(296, 340, 'f') }); // schlägt auf, Beine noch oben
G[104] = guard(402, 308, { torso: -79 });
Bm[104] = guard(206, 348, { torso: 178, tLen: .92, head: 180, vA: [20, 10], hA: [-160, -175], vB: L(288, 352, 'f'), hB: L(286, 362, 'f') }); // rutscht
G[120] = guard(400, 306);
Bm[120] = guard(198, 350, { torso: 179, tLen: .92, head: 180, vA: [12, 4], hA: [-150, -172], vB: L(282, 362, 'f'), hB: L(280, 354, 'f') });
G[132] = guard(400, 300, { torso: -84, head: -76, vA: [80, 40], hA: [92, 60], vB: L(440, GROUND, 'f'), hB: L(346, GROUND, 'b') });          // Deckung sinkt
Bm[132] = guard(198, 350, { torso: 179, tLen: .92, head: 180, vA: [-100, -80], hA: [-150, -172], vB: L(282, 362, 'f'), hB: L(280, 354, 'f') }) // Arm zuckt hoch
G[144] = guard(400, 287, { torso: -88, head: -84, vA: [92, 88], hA: [86, 84], vB: L(420, GROUND, 'f'), hB: L(382, GROUND, 'b') }); // steht ruhig
Bm[144] = guard(198, 350, { torso: 179, tLen: .92, head: 180, vA: [12, 4], hA: [-150, -172], vB: L(282, 362, 'f'), hB: L(280, 354, 'f') });

const B = {}; for (const k in Bm) B[k] = M(Bm[k]);

const KEYFRAMES = { 1: 'K', 8: 'B', 16: 'K', 18: 'B', 21: 'K', 26: 'K', 30: 'K', 33: 'B', 35: 'K', 39: 'K',
  45: 'B', 48: 'K', 56: 'K', 62: 'K', 70: 'B', 74: 'K', 84: 'K', 90: 'B', 96: 'K', 104: 'B', 120: 'K', 132: 'B', 144: 'K' };
const BEATS = [
  { f: [1, 16], text: 'Abtasten' }, { f: [17, 28], text: 'Jab / Block' }, { f: [29, 44], text: 'Gerade ins Leere' },
  { f: [45, 60], text: 'Konter zum Körper' }, { f: [61, 72], text: 'Pause' }, { f: [73, 96], text: 'Aufwärtshaken' },
  { f: [97, 120], text: 'Aufprall' }, { f: [121, 144], text: 'Ausklang' } ];
const NOTES = {
  1: 'beide in Deckung', 8: 'Schwarz macht den Schritt rein', 16: 'Abstand stimmt',
  18: 'Schwarz holt kurz aus', 21: 'Jab trifft die Deckung, Ruck bei Grau', 26: 'zurück in Deckung',
  30: 'Schwarz holt weit aus', 33: 'Hüfte vor, Grau sinkt schon', 35: 'Gerade trifft Luft, Grau ist unten',
  39: 'Schwarz überstreckt, Grau geladen', 45: 'Hüfte führt, Arm noch tief', 48: 'Haken in die Leber',
  56: 'Schwarz klappt ein, Grau drückt nach', 62: 'Pause: Schwarz taumelt, Grau lädt', 70: 'Grau steigt aus der Hocke',
  74: 'Aufwärtshaken am Kinn', 84: 'Schwarz auf den Zehen, Arm schießt durch', 90: 'Schwarz fliegt im Bogen',
  96: 'Aufprall auf dem Rücken', 104: 'rutscht', 120: 'liegt', 132: 'Arm zuckt, Deckung sinkt', 144: 'Grau steht ruhig' };

// Wer liegt vorn? Der Angreifer, damit Faust und Arm sichtbar sind.
const TOP = f => (f >= 39 && f <= 100) ? 'grey' : 'black';
const S = { W, GROUND, G, B, KEYFRAMES, BEATS, NOTES, TOP, armIK, M };
if (typeof window !== 'undefined') window.KONTER = S;
if (typeof module !== 'undefined') module.exports = S;
})();
