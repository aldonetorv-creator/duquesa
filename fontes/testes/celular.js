// Abertura e site no iPhone 15 Pro e num Android de 360 px: capturas da abertura, do topo e da página inteira; acusa rolagem lateral e erros.
// Uso: na raiz do repositório, sirva public/ (python3 -m http.server 8080 -d public) e rode
//   node fontes/testes/celular.js
// Outro endereço: BASE=https://duquesa.aldonetorv.workers.dev/ node fontes/testes/celular.js
const { chromium, devices } = require('playwright');
const out = process.argv[2] || 'fontes/testes/saida';
require('fs').mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  for (const [tag, dev] of [['iphone', devices['iPhone 15 Pro']], ['android', { ...devices['Pixel 7'], viewport: { width: 360, height: 780 } }]]) {
    const ctx = await b.newContext({ ...dev }); const p = await ctx.newPage();
    const errs = []; p.on('pageerror', e => errs.push(String(e)));
    const t0 = Date.now();
    await p.goto(process.env.BASE || 'http://127.0.0.1:8080/', { waitUntil: 'domcontentloaded' });
    for (const t of [1500, 4800, 6400]) { await p.waitForTimeout(Math.max(0, t - (Date.now() - t0))); await p.screenshot({ path: `${out}/${tag}-intro-${t}.png` }); }
    await p.waitForTimeout(2600);
    await p.screenshot({ path: `${out}/${tag}-hero.png` });
    await p.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager'); for (let y = 0; y < document.body.scrollHeight; y += 300) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)) } scrollTo(0, 0); });
    await p.waitForTimeout(1500);
    await p.evaluate(() => { document.documentElement.classList.add('shot'); document.querySelectorAll('.rv,.rvi').forEach(e => e.classList.add('in')) });
    await p.waitForTimeout(400);
    await p.screenshot({ path: `${out}/${tag}-full.png`, fullPage: true });
    console.log(tag, 'overflow', await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 'errors', JSON.stringify(errs));
    await ctx.close();
  }
  await b.close();
})();
