// Gera os quadros do vídeo: node render.js <pasta-saida> [fps] [so-estes-tempos]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2];
  const fps = +(process.argv[3] || 30);
  const only = process.argv[4] ? process.argv[4].split(',').map(Number) : null;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await page.goto('file://' + path.join(__dirname, 'cena.html') + '?t=0');
  await page.evaluate(() => document.fonts.ready);
  const times = only || [...Array(32 * fps).keys()].map(i => i / fps);
  for (let i = 0; i < times.length; i++) {
    await page.evaluate(t => window.render(t), times[i]);
    await page.locator('#stage').screenshot({ path: path.join(out, `f${String(i).padStart(5, '0')}.png`) });
  }
  await browser.close();
})();
