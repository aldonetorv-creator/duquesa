// Linha do tempo da abertura no desktop (capturas em 0,6 s a 9,5 s), depois "Rever a abertura" e "Pular introdução".
// Uso: na raiz do repositório, sirva public/ (python3 -m http.server 8080 -d public) e rode
//   node fontes/testes/abertura-desktop.js
// Outro endereço: BASE=https://duquesa.aldonetorv.workers.dev/ node fontes/testes/abertura-desktop.js
const { chromium } = require('playwright');
const out = process.argv[2] || 'fontes/testes/saida', W = +(process.argv[3] || 1440), H = +(process.argv[4] || 900);
require('fs').mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ viewport: { width: W, height: H } }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  const t0 = Date.now();
  await p.goto(process.env.BASE || 'http://127.0.0.1:8080/', { waitUntil: 'domcontentloaded' });
  for (const t of [600, 2500, 4600, 6200, 7600, 9500]) {
    await p.waitForTimeout(Math.max(0, t - (Date.now() - t0)));
    await p.screenshot({ path: `${out}/it-${W}-${t}.jpg`, type: 'jpeg', quality: 75 });
    console.log(t, await p.evaluate(() => [document.documentElement.className, document.querySelector('.intro').className, document.querySelector('.i-v').currentTime.toFixed(2), document.querySelector('#site').classList.contains('on')].join(' | ')));
  }
  // replay then skip
  await p.evaluate(() => scrollTo(0, document.body.scrollHeight)); await p.waitForTimeout(500);
  await p.click('[data-replay]'); await p.waitForTimeout(1200);
  const a = await p.evaluate(() => [document.documentElement.className, scrollY]);
  await p.click('.i-skip'); await p.waitForTimeout(1600);
  console.log('replay', a, 'after skip', await p.evaluate(() => [document.documentElement.className, document.querySelector('#site').inert]));
  console.log('errors', JSON.stringify(errs));
  await b.close();
})();
