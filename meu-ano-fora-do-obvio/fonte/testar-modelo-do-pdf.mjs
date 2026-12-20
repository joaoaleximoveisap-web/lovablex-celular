// Simula uma IA lendo o PDF: extrai o modelo HTML do texto do PDF (pdftotext),
// preenche com os dados fictícios e abre num celular simulado.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const texto = execFileSync('pdftotext', ['-layout', 'Meu Ano Fora do Óbvio.pdf', '-'], { encoding: 'utf8' })
  .replace(/\f/g, '\n');
const ini = texto.indexOf('<!DOCTYPE html>'), fim = texto.indexOf('</html>') + 7;
let html = texto.slice(ini, fim).split('\n').map((l) => l.replace(/^ {0,6}/, '')).join('\n');
const dados = readFileSync('exemplo/dados-ficticios.json', 'utf8');
html = html.replace(/(<script id="dados" type="application\/json">)[\s\S]*?(<\/script>)/, `$1\n${dados}\n$2`);
writeFileSync('/tmp/modelo-extraido-do-pdf.html', html);
const b = await chromium.launch();
const p = await (await b.newContext({ ...devices['iPhone 13'] })).newPage();
const erros = []; p.on('pageerror', (e) => erros.push(e.message));
await p.goto('file:///tmp/modelo-extraido-do-pdf.html');
await p.waitForSelector('#revelar', { state: 'visible', timeout: 9000 });
await p.click('#revelar'); await p.waitForTimeout(700);
const n = await p.$$eval('.story', (e) => e.length);
const cor = await p.$eval('.story.ativo', (e) => getComputedStyle(e).backgroundImage);
await b.close();
const ok = n === 10 && !erros.length && cor.includes('gradient');
console.log(ok ? `OK: modelo lido do PDF funciona (${n} stories, sem erros).` : `FALHA: ${n} stories, erros: ${erros}, fundo: ${cor}`);
process.exit(ok ? 0 : 1);
