// Films laboratorio.html frame by frame in headless Chromium, to PNGs.
//   node rodar.cjs <outdir> <frames> <simSecondsPerFrame> <width> [warmupFrames] [preset name]
// simSecondsPerFrame is the «Speed of everything» slider / 30 for the speed the page shows at 30 fps.
const { chromium } = require('playwright');
const fs = require('fs');
// the settings to film: a preset's name from laboratorio.html
const PRESET = process.argv[7] || 'Ricardo 15 Dec';
(async () => {
  const [out, n, dt, width, warm] = [process.argv[2], +process.argv[3], +process.argv[4], +process.argv[5], +(process.argv[6] || 90)];
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1300, height: 900 } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + require('path').join(__dirname, 'laboratorio.html'));
  await p.evaluate(([name, w]) => { document.getElementById('pause').click(); window.__lab.apply(PRESETS[name]); window.__lab.P.detail = w; resize(); buildLut(); reseed(); }, [PRESET, width]);
  await p.evaluate(([k, d]) => window.__lab.step(k, d), [warm, dt]);
  const t0 = Date.now();
  for (let f = 0; f < n; f++) {
    const url = await p.evaluate(d => { window.__lab.step(1, d); return document.getElementById('cv').toDataURL('image/png'); }, dt);
    fs.writeFileSync(`${out}/f${String(f).padStart(4, '0')}.png`, Buffer.from(url.split(',')[1], 'base64'));
  }
  console.log(n, 'frames', ((Date.now() - t0) / n).toFixed(0), 'ms each');
  await b.close();
})();
