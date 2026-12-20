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
await b.close();
execFileSync('python3', ['-c', `
import glob, os
from PIL import Image
for f in glob.glob('fonte/imagens/*.png'):
    Image.open(f).convert('RGB').save(f[:-4] + '.jpg', quality=84); os.remove(f)`]);
console.log('Capturas geradas.');
