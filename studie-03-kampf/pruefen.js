// Prüft ALLE Bilder von kampf-daten.js automatisch: Zahlen gültig, nichts unter dem Boden,
// niemand außerhalb des Kamerabilds, Figuren nicht ineinander/vertauscht, keine Sprünge zwischen Bildern.
// Aufruf: node pruefen.js
global.window = {}; require('./kampf-daten.js');
const R = require('../studie-01-erste-schlaege/rig.js');
const K = window.KAMPF, N = K.LAST;
const P = { grey: [], black: [] };
for (let f = 1; f <= N; f++) { P.grey[f] = R.solvePose(K.GREY[f - 1], 1); P.black[f] = R.solvePose(K.BLACK[f - 1], -1); }
// Kamera wie in kampf.html
const CAM = []; { let cx = 0, z = 1, cy = 0;
  for (let f = 1; f <= N; f++) { const g = K.GREY[f - 1], b = K.BLACK[f - 1];
    const mx = (g.hip[0] + b.hip[0]) / 2, d = Math.abs(b.hip[0] - g.hip[0]), hy = Math.min(g.hip[1], b.hip[1]);
    let tz = Math.max(.72, Math.min(1.18, 1.16 - (d - 160) / 520)); if (hy < 290) tz = Math.min(tz, Math.max(.7, 1.12 - (290 - hy) / 300)); tz += (K.PUNCH[f] || 0);
    const ty = Math.min(0, (hy - 290) * .75);
    if (f === 1) { cx = mx; z = tz; cy = ty; }
    cx += (mx - cx) * .12; z += (tz - z) * ((K.PUNCH[f] || 0) > 0 ? .5 : .06); cy += (ty - cy) * .16; CAM[f] = { cx, z, cy }; } }
const scr = (p, c) => [427 + (p[0] - c.cx) * c.z, 372 - 372 * c.z - c.cy * c.z + p[1] * c.z];
const PTS = ['head', 'neck', 'hip', 'e1', 'e2', 'h1', 'h2', 'k1', 'k2', 'f1', 'f2'];
const bad = { nan: [], unterBoden: [], ausserBild: [], vertauscht: [], ineinander: [], sprung: [] }, schnell = [];
for (let f = 1; f <= N; f++) {
  for (const w of ['grey', 'black']) {
    const p = P[w][f];
    for (const k of PTS) {
      if (!p[k] || !isFinite(p[k][0]) || !isFinite(p[k][1])) { bad.nan.push(f + w + k); continue; }
      if (p[k][1] > 372 + 3) bad.unterBoden.push(`${f} ${w} ${k} ${p[k][1].toFixed(0)}`);
      const s = scr(p[k], CAM[f]); if (s[0] < -10 || s[0] > 864 || s[1] < -10) bad.ausserBild.push(`${f} ${w} ${k}`);
    }
    if (f > 1) { const q = P[w][f - 1]; const d = Math.hypot(p.hip[0] - q.hip[0], p.hip[1] - q.hip[1]);
      const tele = K.FX.some(e => e.type === 'ghost' && e.who === w && e.src === f - 1);
      if (!tele && d > 90) bad.sprung.push(`${f} ${w} ${d.toFixed(0)}`); else if (!tele && d > 55) schnell.push(`${f} ${w} ${d.toFixed(0)}`); }
  }
  const g = P.grey[f], b = P.black[f];
  if (g.hip[0] > b.hip[0]) bad.vertauscht.push(f);
  // Rümpfe zu nah (Mitte des Rumpfs)
  const mg = [(g.hip[0] + g.neck[0]) / 2, (g.hip[1] + g.neck[1]) / 2], mb = [(b.hip[0] + b.neck[0]) / 2, (b.hip[1] + b.neck[1]) / 2];
  if (Math.hypot(mg[0] - mb[0], mg[1] - mb[1]) < 34) bad.ineinander.push(f);
}
const runs = a => { const r = []; for (const f of a) { const l = r[r.length - 1]; if (l && f === l[1] + 1) l[1] = f; else r.push([f, f]); } return r.map(x => x[0] === x[1] ? '' + x[0] : x[0] + '–' + x[1]); };
console.log('Bilder geprüft:', N);
for (const [k, v] of Object.entries(bad)) {
  const out = (k === 'vertauscht' || k === 'ineinander') ? runs(v) : v;
  console.log(`${k}: ${v.length}${v.length ? '  → ' + out.slice(0, 30).join(', ') : ''}`);
}
console.log('schnell (55–90 px/Bild, gewollt: Sprint, Aufschlag; mit Wischer):', schnell.join(', ') || '–');
process.exitCode = Object.values(bad).some(v => v.length) ? 1 : 0;
