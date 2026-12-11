// Bilder rendern: node render.js <von> <bis> <ordner> [schritt]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [from, to, dir, stepS] = process.argv.slice(2); const step = +(stepS || 1);
  fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 700 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, 'kampf.html'));
  for (let f = +from; f <= +to; f += step) {
    const url = await p.evaluate(f => { renderFrame(f); return document.getElementById('cv').toDataURL('image/png'); }, f);
    fs.writeFileSync(path.join(dir, `f${String(f).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
  }
  if (errs.length) console.log('Fehler', errs.slice(0, 5));
  await b.close();
})();
