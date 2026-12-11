// ---------------------------------------------------------------
// Studie 03 – "Grau gegen Schwarz", 3 Minuten (4320 Bilder, 24 fps, alles auf Einsern)
// Drehbuch. Die Engine (engine.js) posiert jeden Schlag beim Aufruf neu.
// Aufruf: node kampf.js  -> schreibt kampf-daten.js (für die Seite und das Rendern)
// ---------------------------------------------------------------
const E = require('./engine.js');
const fs = require('fs');
const LAST = 4320;
const { cloneOn, shieldBlock, powerUp, teleport, blast, beamClash, airCombo, strike, idle, step, dash, launch, getup, kipup, flyingKick, clash, mark, rr, ri, pick, rnd, K, guard, fx, shake, impact, punch } = E;
const hitIs = (r) => r === 'hit';

// kleine Helfer für das Drehbuch
function combo(atk, list, o = {}) {           // list: [typ, ziel, ergebnis, wucht]
  let last = null;
  for (const [type, where, res = 'hit', pw = 1] of list) last = strike(atk, type, where, res, pw, o);
  return last;
}
function finisher(atk, type, where, dist, height) {
  const r = strike(atk, type, where, 'hit', 3, { hold: 3 });
  const end = launch(E.other(atk), r.c, dist, height);
  E.T = r.c + 4; idle(Math.max(4, end - E.T + 2));   // idle lässt den Liegenden in Ruhe
  return r;
}
function breathe(n) { idle(n, { per: ri(9, 12) }); }
function circle(n) {                          // abtasten: kleine Schritte vor und zurück
  const end = E.T + n;
  while (E.T < end - 8) {
    const who = pick(['grey', 'black']), d = E.gap() > 260 ? ri(18, 30) : E.gap() < 190 ? -ri(14, 24) : pick([-1, 1]) * ri(12, 22);
    step(who, d, ri(6, 9)); idle(ri(3, 8));
  }
  idle(Math.max(1, end - E.T));
}
// freier Schlagabtausch bis Bild 'until': jede Runde neu gewürfelt (wer, was, wie oft, mit welchem Ausgang)
const HEAD = ['jab', 'cross', 'hook', 'upper', 'elbow', 'backfist'], KICKS = ['front', 'round', 'side', 'knee'];
function freePlay(until, o = {}) {
  const bias = o.bias ?? .5, hitP = o.hitP ?? .35, pwMax = o.pwMax ?? 2;
  while (E.T < until - 40) {
    if (E.W.grey.down || E.W.black.down) { idle(10); continue; }
    const atk = rnd() < bias ? 'grey' : 'black', n = ri(1, o.maxLen || 4), list = [];
    let ended = false;
    for (let i = 0; i < n; i++) {
      const r = rnd(); let type, where, res;
      if (r < .55) { type = pick(HEAD); where = 'head'; res = pick(['block', 'block', 'slip', 'parry', type === 'hook' ? 'duck' : 'slip']); }
      else if (r < .7) { type = 'body'; where = 'body'; res = 'block'; }
      else if (r < .93) { type = pick(KICKS); where = type === 'round' ? pick(['head', 'body']) : 'body'; res = type === 'round' && where === 'head' ? pick(['block', 'duck']) : 'block'; }
      else { type = 'sweep'; where = 'legs'; res = 'jump'; }
      if (rnd() < hitP) res = 'hit';
      const pw = res === 'hit' ? ri(1, pwMax) : ri(1, 2);
      if (type === 'sweep' && res === 'hit') {            // gefegt: fällt hin
        const r2 = strike(atk, 'sweep', 'legs', 'hit', 2, { hold: 3 });
        const end = launch(E.other(atk), r2.c, ri(20, 40), ri(16, 26), { tf: ri(6, 8) });
        E.T = r2.c + 4; idle(Math.max(4, end - E.T + ri(4, 10)));
        if (rnd() < .5) kipup(E.other(atk), ri(11, 14)); else getup(E.other(atk), ri(18, 24));
        idle(ri(6, 12)); ended = true; break;
      }
      list.push([type, where, res, pw]);
      if (res === 'hit' && pw >= 2 && rnd() < .5) break;
    }
    if (!ended) combo(atk, list);
    // Konter direkt danach?
    if (!ended && rnd() < .3) combo(E.other(atk), [[pick(HEAD), 'head', rnd() < hitP ? 'hit' : 'block', ri(1, 2)]]);
    idle(ri(4, 12));
    if (rnd() < .25) { circle(ri(18, 34)); }
    if (E.gap() > 260) closeIn(pick(['grey', 'black']), 195);
  }
  idle(Math.max(1, until - E.T));
}
function closeIn(who, to = 200) { while (E.gap() > to + 30) { if (E.gap() > 380) dash(who, E.gap() - to - 40, ri(9, 12)); else step(who, Math.min(45, E.gap() - to), ri(6, 8)); } }

// ===================== AKT 1: Abtasten (0–25 s) =====================
mark('Akt 1 – Abtasten');
breathe(40);
step('grey', 30, 10); idle(6); step('black', 26, 10); idle(10);
circle(60);
closeIn('grey', 185);
combo('grey', [['jab', 'head', 'block', 1]]); idle(5);
combo('black', [['jab', 'head', 'slip', 1]]); idle(4);
combo('grey', [['jab', 'head', 'block', 1], ['cross', 'head', 'block', 2]]); idle(8);
circle(40);
combo('black', [['jab', 'head', 'block', 1], ['jab', 'head', 'hit', 1]]); idle(10);
step('grey', -20, 7); breathe(20);
combo('grey', [['front', 'body', 'block', 1]]); idle(6);
combo('black', [['hook', 'head', 'duck', 1]]);
combo('grey', [['body', 'body', 'hit', 1], ['upper', 'head', 'block', 2]]); idle(10);
circle(50);
combo('black', [['jab', 'head', 'parry', 1], ['cross', 'head', 'block', 2]]); idle(4);
combo('grey', [['jab', 'head', 'hit', 1], ['cross', 'head', 'hit', 2]]); idle(14);
step('black', -25, 8); breathe(26);
circle(40);
combo('black', [['round', 'body', 'block', 2]]); idle(6);
combo('grey', [['jab', 'head', 'slip', 1], ['hook', 'head', 'duck', 1]]);
combo('black', [['body', 'body', 'hit', 2]]); idle(16);
freePlay(720, { bias: .5, hitP: .22, pwMax: 1, maxLen: 3 });

// ===================== AKT 2: Schwarz drückt (25–60 s) =====================
mark('Akt 2 – Schwarz drückt');
breathe(22);
combo('black', [['jab', 'head', 'block', 1], ['jab', 'head', 'block', 1], ['cross', 'head', 'hit', 2]]); idle(8);
combo('grey', [['cross', 'head', 'slip', 1]]);
combo('black', [['hook', 'head', 'hit', 2], ['body', 'body', 'hit', 2]]); idle(10);
step('grey', -30, 8); breathe(18);
combo('grey', [['round', 'head', 'duck', 2]]);
combo('black', [['upper', 'head', 'hit', 2]]); idle(12);
combo('black', [['front', 'body', 'hit', 2]]); idle(14);
breathe(16);
combo('grey', [['jab', 'head', 'block', 1], ['jab', 'head', 'block', 1], ['body', 'body', 'blockLow', 1]].map(x => x[2] === 'blockLow' ? [x[0], x[1], 'block', x[3]] : x)); idle(6);
combo('black', [['elbow', 'head', 'hit', 2], ['knee', 'body', 'hit', 2]]); idle(10);
combo('grey', [['hook', 'head', 'parry', 1]]);
combo('black', [['cross', 'head', 'hit', 2], ['hook', 'head', 'block', 2]]); idle(8);
K('grey', 1, guard({ c: 4, j: -2 })); K('black', 1, guard({ c: 1, j: 2 }));   // Startpose: ab Bild 1 bewegt sich alles
circle(36);
combo('grey', [['sweep', 'legs', 'jump', 2]]);
combo('black', [['round', 'head', 'block', 2]]); idle(8);
combo('black', [['jab', 'head', 'hit', 1], ['cross', 'head', 'hit', 2], ['body', 'body', 'hit', 2]]);
finisher('black', 'side', 'body', 190, 60);
mark('Grau liegt');
breathe(30);
getup('grey', 26); breathe(24);
step('grey', 20, 8); breathe(14);
closeIn('black', 200);
combo('black', [['jab', 'head', 'block', 1], ['cross', 'head', 'slip', 2]]);
combo('grey', [['body', 'body', 'hit', 2], ['hook', 'head', 'hit', 2]]); idle(16);
freePlay(1560, { bias: .35, hitP: .35, pwMax: 2 });

// ===================== AKT 3: Grau dreht das Spiel (60–95 s) =====================
mark('Akt 3 – Grau dreht das Spiel');
step('grey', -30, 9); breathe(8);
powerUp('grey', 46);
mark('Grau lädt auf');
breathe(10);
teleport('grey', E.W.black.x - 165); idle(3);
combo('grey', [['jab', 'head', 'hit', 1], ['jab', 'head', 'hit', 1], ['cross', 'head', 'block', 2]]); idle(6);
combo('black', [['round', 'head', 'duck', 2]]);
combo('grey', [['upper', 'head', 'hit', 2], ['hook', 'head', 'hit', 2]]); idle(12);
combo('black', [['front', 'body', 'parry', 1]]);
combo('grey', [['body', 'body', 'hit', 2], ['elbow', 'head', 'hit', 2]]); idle(10);
breathe(14);
combo('black', [['sweep', 'legs', 'jump', 2]]);
combo('grey', [['round', 'head', 'hit', 3]]); idle(18);
breathe(20);
combo('black', [['jab', 'head', 'block', 1], ['hook', 'head', 'duck', 2]]);
combo('grey', [['knee', 'body', 'hit', 2], ['upper', 'head', 'hit', 2]]);
finisher('grey', 'side', 'body', 200, 70);
mark('Schwarz liegt');
breathe(26);
kipup('black', 12); breathe(8);
powerUp('black', 40);
mark('Schwarz lädt auf');
breathe(6);
teleport('black', E.W.grey.x + 230); idle(3);
dash('black', 120, 10);
closeIn('black', 200);
clash(16);
mark('Clash 1');
breathe(28);
freePlay(2400, { bias: .6, hitP: .38, pwMax: 2 });

// ===================== AKT 4: Luft und Tempo (95–130 s) =====================
mark('Akt 4 – Luft und Tempo');
closeIn('grey', 230);
flyingKick('grey', 'head', 'hit', 2); idle(14);
combo('black', [['cross', 'head', 'slip', 1], ['hook', 'head', 'block', 2]]); idle(4);
combo('grey', [['jab', 'head', 'hit', 1], ['backfist', 'head', 'hit', 2]]); idle(12);
step('black', -60, 9); breathe(8);
blast('black', 'block');
mark('Energiekugel');
breathe(10);
teleport('grey', E.W.black.x - 160); idle(2);
combo('grey', [['jab', 'head', 'hit', 1], ['body', 'body', 'hit', 2]]); idle(2);
airCombo('grey');
mark('Luft-Kombo');
breathe(30);
kipup('black', 13); breathe(12);
circle(24);
step('black', -40, 8); breathe(10);
flyingKick('black', 'body', 'hit', 2); idle(12);
combo('black', [['jab', 'head', 'hit', 1], ['cross', 'head', 'hit', 2], ['hook', 'head', 'hit', 2], ['body', 'body', 'hit', 2]]); idle(6);
combo('grey', [['upper', 'head', 'block', 2]]);
combo('black', [['knee', 'body', 'hit', 2]]);
finisher('black', 'backfist', 'head', 220, 80);
mark('Grau liegt wieder');
breathe(44);
getup('grey', 30); breathe(30);
circle(40);
closeIn('grey', 200);
combo('grey', [['jab', 'head', 'parry', 1], ['jab', 'head', 'block', 1]]);
combo('black', [['round', 'body', 'block', 2], ['cross', 'head', 'slip', 2]]);
combo('grey', [['hook', 'head', 'hit', 2], ['body', 'body', 'hit', 2], ['upper', 'head', 'hit', 3]]); idle(18);
breathe(20);
freePlay(3300, { bias: .5, hitP: .42, pwMax: 2, maxLen: 5 });

// ===================== AKT 5: Finale (130–170 s) =====================
mark('Akt 5 – Finale');
// schneller Schlagabtausch, beide blocken alles
for (let i = 0; i < 6; i++) {
  const a = i % 2 ? 'black' : 'grey';
  combo(a, [[pick(['jab', 'cross', 'hook']), 'head', pick(['block', 'block', 'slip', 'parry']), 2], [pick(['body', 'hook', 'cross']), pick(['head', 'body']), 'block', 2]]);
}
idle(6);
clash(22);
mark('Clash 2');
breathe(20);
blast('grey', 'deflect'); breathe(8);
blast('black', 'deflect'); breathe(10);
step('grey', -60, 10, { keep: 1 }); step('black', -60, 10); breathe(6);
beamClash(100, 'grey');
mark('Strahlen-Duell');
breathe(40);
getup('black', 30); breathe(16);
powerUp('black', 30); breathe(8);
closeIn('black', 200);
// Klon-Zange: Schwarz greift gleichzeitig von vorn und (als Klon) von hinten an, Grau hält mit dem Kraftfeld dagegen
{ cloneOn('black', 40); idle(6);
  combo('black', [['body', 'body', 'hit', 2]]); idle(4);
  shieldBlock('black', 'hook', 'head');
  mark('Klon und Kraftfeld'); breathe(14); }
freePlay(3900, { bias: .5, hitP: .45, pwMax: 3, maxLen: 5 });
closeIn('grey', 195);
step('grey', 24, 10); step('black', 24, 10); breathe(18);
combo('black', [['jab', 'head', 'slip', 2], ['cross', 'head', 'duck', 2]]);
// Grau zerlegt Schwarz: Jab, Jab, Leber, Aufwärtshaken, Kopfhaken, Drehtritt
combo('grey', [['jab', 'head', 'hit', 1], ['jab', 'head', 'hit', 2], ['body', 'body', 'hit', 2]]); idle(3);
combo('grey', [['upper', 'head', 'hit', 3]]); idle(2);
combo('grey', [['hook', 'head', 'hit', 3]]); idle(10);
finisher('grey', 'side', 'body', 240, 90);
mark('Schwarz geht zu Boden');

// ===================== ENDE =====================
breathe(40);
// Schwarz versucht aufzustehen und bricht wieder zusammen
{
  const F = E.W.black; E.cut('black', E.T);
  const sit = { hip: [0, 352], torso: -150, tLen: .85, head: -120, vA: [150, 160], hA: [120, 150], vB: { foot: [60, 369], knee: 'f', s: .85 }, hB: { foot: [40, 369], knee: 'f', s: .8 } };
  K('black', E.T + 20, sit, { ease: 'io' });
  K('black', E.T + 34, Object.assign(E.clone(sit), { torso: -140, head: -110 }), { ease: 'io' });
  K('black', E.T + 42, E.lying(), { ease: 'in' });
  fx(E.T + 42, 'cloud', { x: F.x, y: 369, r: 22, n: 8, dur: 12 });
}
breathe(60);
// Grau lässt die Deckung fallen und geht
{
  E.cut('grey', E.T);
  const relax = guard({ c: -2 }); relax.torso = -88; relax.head = -80; relax.vA = [85, 95]; relax.hA = [100, 105];
  K('grey', E.T + 16, relax, { ease: 'io' });
  E.T += 30;
  const g = E.W.grey;
  const FADE0 = E.T + 54;
  for (let i = 1; E.T + i * 9 <= LAST + 9; i++) {           // geht weiter, bis abgeblendet ist
    const P = E.clone(relax); P.hip[0] = 0; P.hip[1] = 304 + (i % 2) * 3; P.vB.foot = i % 2 ? [-10, 369] : [30, 369]; P.hB.foot = i % 2 ? [-40, 369] : [-70, 369];
    K('grey', E.T + i * 9, P, { ease: 'io', x: g.x - 24 });
  }
  E.T = LAST;
  var FADE = Math.min(FADE0, LAST - 48);
}
mark('Ende');

console.error('Bilder gebraucht:', E.T, 'von', LAST);
const B = E.bake(LAST);
const data = { LAST, FPS: 24, GREY: B.grey, BLACK: B.black, FX: E.FX, SHAKE: E.SHAKE, IMPACT: E.IMPACT, PUNCH: E.PUNCH,
  NOSMEAR: { grey: [...E.NOSMEAR.grey], black: [...E.NOSMEAR.black] }, MARKS: E.MARKS, FADE };
fs.writeFileSync(__dirname + '/kampf-daten.js', 'window.KAMPF = ' + JSON.stringify(data) + ';\n');
console.error('Keys grau', E.W.grey.keys.length, 'schwarz', E.W.black.keys.length, 'FX', E.FX.length);
