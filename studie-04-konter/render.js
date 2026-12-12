// Key-Blatt rendern: node render.js [ausgabe.png] [--bones]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const out = process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : path.join(__dirname, 'keyblatt.png');
  const bones = process.argv.includes('--bones');
  const b = await chromium.launch(); const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  if (bones) await p.addInitScript(() => { window.SHOW_BONES = true; });
  await p.goto('file://' + path.join(__dirname, 'keyblatt.html'));
  await (await p.$('#cv')).screenshot({ path: out });
  if (errs.length) console.log('Fehler:', errs);
  await b.close(); console.log('geschrieben:', out);
})();
