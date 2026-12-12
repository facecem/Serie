// Prüft alle 144 Einser automatisch: node pruefen.js
const { solvePose } = require('./rig.js'); const E = require('./einser.js'); const S = require('./posen.js');
const W = 854, H = 480, G = S.GROUND, PTS = ['hip', 'neck', 'head', 'e1', 'h1', 'e2', 'h2', 'k1', 'f1', 'k2', 'f2'];
const pts = (who, f) => solvePose(E.poseAt(who, f), who === 'grey' ? 1 : -1);
const probleme = []; const p = (f, t) => probleme.push(`Bild ${f}: ${t}`);
let prev = {}; const wisch = [];
for (let f = E.FIRST; f <= E.LAST; f++) for (const who of ['grey', 'black']) {
  const q = pts(who, f);
  for (const k of PTS) {
    const [x, y] = q[k];
    if (!isFinite(x) || !isFinite(y)) p(f, `${who} ${k} ungültig`);
    if (y > G + 1.5) p(f, `${who} ${k} unter dem Boden (${y.toFixed(1)})`);
    if (x < 20 || x > W - 20 || y < 20) p(f, `${who} ${k} außerhalb des Bilds`);
  }
  if (q.head[1] + 22 > G + 6) p(f, `${who} Kopf steckt im Boden`);
  // Sprünge: kein Gelenk darf in einem Bild weiter als 70 px springen; Knie dürfen nicht umklappen
  if (prev[who]) for (const k of PTS) {
    const d = Math.hypot(q[k][0] - prev[who][k][0], q[k][1] - prev[who][k][1]);
    const lim = (k === 'h1' || k === 'h2') ? 90 : 70;   // Hände dürfen schneller sein: dort kommt ein Wisch hin
    if (d > lim) p(f, `${who} ${k} springt ${d.toFixed(0)} px`);
    else if (d > 60 && (k === 'h1' || k === 'h2' || k === 'f1' || k === 'f2')) wisch.push(`${f} ${who} ${k}`);
    if (k === 'k1' || k === 'k2') {   // relativ zur Hüfte: fliegt der ganze Körper, ist ein schnelles Knie normal
      const r = Math.hypot(q[k][0] - q.hip[0] - (prev[who][k][0] - prev[who].hip[0]), q[k][1] - q.hip[1] - (prev[who][k][1] - prev[who].hip[1]));
      if (r > 25) p(f, `${who} Knie ${k} springt ${r.toFixed(0)} px gegenüber der Hüfte (klappt um?)`);
    }
  }
  prev[who] = q;
}
// Figuren nicht vertauscht und Köpfe nicht ineinander
for (let f = E.FIRST; f <= E.LAST; f++) {
  const g = pts('grey', f), b = pts('black', f);
  if (g.hip[0] >= b.hip[0]) p(f, 'Grau steht rechts von Schwarz');
  const dh = Math.hypot(g.head[0] - b.head[0], g.head[1] - b.head[1]);
  if (dh < 36) p(f, `Köpfe ineinander (${dh.toFixed(0)} px)`);
}
// Kontakte: Faust am Ziel (Abstand Hand zum Ziel)
const dist = (a, c) => Math.hypot(a[0] - c[0], a[1] - c[1]);
const kontakt = [
  [21, 'Jab auf Deckung', () => dist(pts('black', 21).h1, pts('grey', 21).h1)],
  [48, 'Leberhaken', () => { const b = pts('black', 48); const T = [b.hip[0] + (b.neck[0] - b.hip[0]) * .4, b.hip[1] + (b.neck[1] - b.hip[1]) * .4]; return dist(pts('grey', 48).h1, T); }],
  [74, 'Aufwärtshaken', () => { const b = pts('black', 74); return dist(pts('grey', 74).h2, [b.head[0] + 6, b.head[1] + 20]); }],
];
for (const [f, name, fn] of kontakt) { const d = fn(); console.log(`Kontakt ${name} (Bild ${f}): ${d.toFixed(1)} px`); if (d > 30) p(f, `${name} verfehlt das Ziel (${d.toFixed(0)} px)`); }
console.log('Kandidaten für Wisch-Bilder:', wisch.join(', ') || 'keine');
console.log(probleme.length ? probleme.join('\n') : 'Alle 144 Bilder in Ordnung.');
process.exit(probleme.length ? 1 : 0);
