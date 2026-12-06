// node render3d.js <saida> <fps> [tempos separados por vírgula] [porta]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [out, fpsS, only, port='8765', from='0', to=''] = process.argv.slice(2);
  const fps = +fpsS;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  p.on('console', m => { if (m.type() === 'error') console.log('ERR', m.text()); });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:${port}/index.html?dpr=2`);
  await p.waitForFunction(() => window.__ready === true, null, { timeout: 60000 });
  await p.evaluate(() => document.fonts.ready);
  const total = await p.evaluate(() => window.TOTAL);
  let times = only && only !== '-' ? only.split(',').map(Number) : [...Array(Math.round(total * fps)).keys()].map(i => i / fps);
  const idx0 = +from, idx1 = to ? +to : times.length;
  for (let i = idx0; i < idx1; i++) {
    const t0 = Date.now();
    await p.evaluate(t => window.render(t), times[i]);
    await p.locator('#wrap').screenshot({ path: path.join(out, `f${String(i).padStart(5, '0')}.png`) });
    if (i < idx0 + 2 || i % 50 === 0) console.log('quadro', i, (Date.now() - t0) + 'ms');
  }
  await b.close();
})();
