// Video rendern: node video.js [blocking|einser]
// schreibt <modus>.mp4 (24 fps) und <modus>-langsam.mp4 (6 fps)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const { execFileSync } = require('child_process');
(async () => {
  const mode = process.argv[2] || 'blocking';
  const dir = fs.mkdtempSync('/tmp/konter-'); const b = await chromium.launch(); const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, 'animation.html'));
  await p.evaluate(m => { MODE = m; }, mode);
  for (let f = 1; f <= 144; f++) {
    const url = await p.evaluate(f => { renderFrame(f); return document.getElementById('cv').toDataURL('image/png'); }, f);
    fs.writeFileSync(path.join(dir, `f${String(f).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
  }
  await b.close();
  if (errs.length) { console.log('Fehler:', errs); process.exit(1); }
  for (const [fps, name] of [[24, `${mode}.mp4`], [6, `${mode}-langsam.mp4`]])
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(dir, 'f%04d.png'),
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', path.join(__dirname, name)]);
  console.log('Bilder in', dir, '– Videos:', `${mode}.mp4`, `${mode}-langsam.mp4`);
})();
