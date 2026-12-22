// Grava a abertura como aparece num celular (390x844 em 2x) e gera saida/abertura-celular.mp4 com ffmpeg.
// Uso: na raiz do repositório, sirva public/ (python3 -m http.server 8080 -d public) e rode
//   node fontes/testes/gravar-celular.js
// Outro endereço: BASE=https://duquesa.aldonetorv.workers.dev/ node fontes/testes/gravar-celular.js
const { chromium } = require('playwright');
const fs = require('fs');
const { execFileSync } = require('child_process');
const DIR = 'fontes/testes/saida/quadros'; fs.mkdirSync(DIR, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required','--force-device-scale-factor=2'] });
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p);
  const frames = [];
  cdp.on('Page.screencastFrame', async f => {
    frames.push({ t: f.metadata.timestamp, d: f.data });
    cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
  });
  await p.goto('about:blank');
  await p.evaluate(() => document.body.style.background = '#020c05');
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 780, maxHeight: 1688, everyNthFrame: 1 });
  await p.goto(process.env.BASE || 'http://127.0.0.1:8080/', { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(10500);
  await cdp.send('Page.stopScreencast');
  await b.close();
  let list = '';
  frames.forEach((f, i) => {
    const n = `${DIR}/f${String(i).padStart(4, '0')}.jpg`; fs.writeFileSync(n, Buffer.from(f.d, 'base64'));
    const dur = i + 1 < frames.length ? frames[i + 1].t - f.t : 0.04;
    list += `file '${n.split('/').pop()}'\nduration ${dur.toFixed(4)}\n`;
  });
  fs.writeFileSync(`${DIR}/list.txt`, list);
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `${DIR}/list.txt`, '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-movflags', '+faststart', '-an', 'fontes/testes/saida/abertura-celular.mp4']);
  console.log('frames', frames.length, 'span', (frames.at(-1).t - frames[0].t).toFixed(2));
})();
