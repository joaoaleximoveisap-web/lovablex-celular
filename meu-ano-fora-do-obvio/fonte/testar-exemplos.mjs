// Abre cada exemplo em dois celulares (iPhone 13 e iPhone SE), revela e confere:
// erros de JavaScript e conteúdo que não cabe na tela. Salva capturas se pedir pasta.
// Uso: node fonte/testar-exemplos.mjs [pasta-de-capturas]
import { createRequire } from 'node:module';
import { readdirSync } from 'node:fs';
import { resolve } from 'node:path';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const pasta = process.argv[2];
const arquivos = readdirSync('exemplo').filter((f) => f.endsWith('.html')).sort();
const b = await chromium.launch(); let falhas = 0;
for (const nomeDev of ['iPhone 13', 'iPhone SE']) {
  for (const f of arquivos) {
    const ctx = await b.newContext({ ...devices[nomeDev], deviceScaleFactor: 1, reducedMotion: 'reduce' });
    const p = await ctx.newPage(); const erros = [];
    p.on('pageerror', (e) => erros.push(e.message));
    await p.goto('file://' + resolve('exemplo', f));
    await p.waitForSelector('#revelar', { state: 'visible' });
    await p.click('#revelar'); await p.waitForTimeout(300);
    const n = await p.$$eval('.story', (e) => e.length); const cortados = [];
    for (let i = 0; i < n; i++) {
      const corte = await p.$eval('.story.ativo', (e) => e.scrollHeight - e.clientHeight);
      if (corte > 2) cortados.push(`${i + 1}(+${corte}px)`);
      if (pasta && nomeDev === 'iPhone 13') await p.screenshot({ path: `${pasta}/${f.replace('.html', '')}-${String(i + 1).padStart(2, '0')}.png` });
      if (i < n - 1) await p.evaluate(() => document.querySelector('.story.ativo .nav .btn:last-child').click());
    }
    // Em telas pequenas (iPhone SE) o story pode rolar; no iPhone 13 tudo precisa caber.
    const pequeno = nomeDev === 'iPhone SE';
    const ok = !erros.length && (pequeno || !cortados.length); if (!ok) falhas++;
    console.log(`${!ok ? 'FALHA' : cortados.length ? 'AVISO' : 'OK   '} ${nomeDev.padEnd(9)} ${f}: ${n} stories${erros.length ? ' · erros: ' + erros : ''}${cortados.length ? (pequeno && ok ? ' · rola: ' : ' · não cabe: ') + cortados.join(', ') : ''}`);
    await ctx.close();
  }
}
await b.close(); process.exit(falhas ? 1 : 0);
