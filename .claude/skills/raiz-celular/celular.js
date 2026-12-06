/* Abre o RAIZ num celular simulado (Playwright), passa pelas telas principais, tira foto de cada uma
   e lista erros do console. Sem servidor: os arquivos saem direto do repositório.
   Uso: node .claude/skills/raiz-celular/celular.js <pasta-das-fotos> [língua=en] [rotas extras…]
   ex.: node .claude/skills/raiz-celular/celular.js /tmp/fotos es '#/l/es/d'
   Modelos do tradutor (opcional): RAIZ_MODELOS=<pasta> para o diário traduzir de verdade. */
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');

const ROOT = path.resolve(__dirname, '..', '..', '..');
const [OUT = 'fotos-raiz', L = 'en', ...extras] = process.argv.slice(2);
const MODELOS = process.env.RAIZ_MODELOS;
const rotas = ['#/', `#/l/${L}`, `#/l/${L}/h`, `#/l/${L}/s/1`, `#/l/${L}/s/2`, `#/l/${L}/d`, ...extras];
const tipos = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png', '.wasm': 'application/wasm' };

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const resultado = [];
  for (const [aparelho, tema] of [['Pixel 7', 'light'], ['iPhone 13 Mini', 'dark']]) {
    const ctx = await b.newContext({ ...devices[aparelho], colorScheme: tema, serviceWorkers: 'block' });
    await ctx.route('https://raiz.test/**', r => {
      let u = decodeURIComponent(new URL(r.request().url()).pathname); if (u.endsWith('/')) u += 'index.html';
      const f = MODELOS && u.startsWith('/linguas/models/') ? path.join(MODELOS, u.slice(16)) : path.join(ROOT, u);
      if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404 });
      r.fulfill({ body: fs.readFileSync(f), contentType: tipos[path.extname(f)] || 'application/octet-stream' });
    });
    await ctx.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
    const p = await ctx.newPage();
    const erros = [];
    p.on('pageerror', e => erros.push(`[${aparelho}] ${e.message}`));
    p.on('console', m => { if (m.type() === 'error' && !/fonts|Failed to load resource/.test(m.text())) erros.push(`[${aparelho}] ${m.text()}`); });
    await p.goto('https://raiz.test/linguas/');
    for (const rota of rotas) {
      await p.evaluate(h => { location.hash = h; }, rota);
      await p.waitForTimeout(700);
      // aviso "Atualizado ✓" ou comemoração por cima: fecha para a foto mostrar a tela
      const largura = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
      const nome = `${aparelho.replace(/\W+/g, '-')}_${rota.replace(/\W+/g, '_') || 'inicio'}.png`;
      await p.screenshot({ path: path.join(OUT, nome), fullPage: true });
      resultado.push({ aparelho, tema, rota, foto: path.join(OUT, nome), rolagem_lateral: largura });
    }
    resultado.push(...erros.map(e => ({ erro: e })));
    await ctx.close();
  }
  await b.close();
  const fotos = resultado.filter(r => r.foto), erros = resultado.filter(r => r.erro);
  for (const r of fotos) console.log(`${r.rolagem_lateral ? '⚠ rolagem lateral ' : '✓ '}${r.aparelho} (${r.tema}) ${r.rota} → ${r.foto}`);
  console.log(erros.length ? `\n${erros.length} erro(s) no console:\n` + erros.map(e => '  ' + e.erro).join('\n') : '\nsem erros no console');
  process.exit(erros.length ? 1 : 0);
})();
