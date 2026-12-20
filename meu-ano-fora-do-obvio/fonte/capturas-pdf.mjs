// Gera as capturas do exemplo profissional usadas no PDF (fonte/imagens/pdf-XX.jpg).
// Uso: node fonte/capturas-pdf.mjs
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch();
const p = await (await b.newContext({ ...devices['iPhone 13'], reducedMotion: 'reduce' })).newPage();
await p.goto('file://' + resolve('exemplo/1-profissional.html'));
await p.waitForSelector('#revelar', { state: 'visible' });
await p.evaluate(() => { document.getElementById('pct').textContent = '68%';
  document.getElementById('barra').style.width = '68%';
  document.getElementById('frase').textContent = 'Reconstruindo sua passagem pela Horizonte Verde…';
  document.getElementById('revelar').style.display = 'none'; });
await p.screenshot({ path: 'fonte/imagens/pdf-00.png' });
await p.evaluate(() => document.getElementById('revelar').click());
await p.waitForTimeout(400);
const n = await p.$$eval('.story', (e) => e.length);
for (let i = 1; i <= n; i++) {
  await p.screenshot({ path: `fonte/imagens/pdf-${String(i).padStart(2, '0')}.png` });
  if (i < n) await p.evaluate(() => document.querySelector('.story.ativo .nav .btn:last-child').click());
}
// Capturas extras dos outros dois casos (página "Três pessoas, três retrospectivas").
for (const [arq, pref, quais] of [['2-pessoal', 'pes', [1, 3, 4, 8]], ['3-incompleto', 'inc', [1, 4, 6]]]) {
  const q = await (await b.newContext({ ...devices['iPhone 13'], reducedMotion: 'reduce' })).newPage();
  await q.goto('file://' + resolve(`exemplo/${arq}.html`));
  await q.waitForSelector('#revelar', { state: 'visible' });
  await q.evaluate(() => document.getElementById('revelar').click()); await q.waitForTimeout(300);
  const total = await q.$$eval('.story', (e) => e.length);
  for (let i = 1; i <= total; i++) {
    if (quais.includes(i)) await q.screenshot({ path: `fonte/imagens/${pref}-${String(i).padStart(2, '0')}.png` });
    if (i < total) await q.evaluate(() => document.querySelector('.story.ativo .nav .btn:last-child').click());
  }
}
await b.close();
execFileSync('python3', ['-c', `
import glob, os
from PIL import Image
for f in glob.glob('fonte/imagens/*.png'):
    Image.open(f).convert('RGB').save(f[:-4] + '.jpg', quality=84); os.remove(f)`]);
console.log('Capturas geradas.');
