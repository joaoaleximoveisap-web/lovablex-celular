// Gera o produto final a partir das fontes:
//   fonte/prompt-base.txt + modelo/modelo.html  ->  prompt-meu-ano-fora-do-obvio.txt
//   + fonte/imagens/*.jpg (capturas reais do modelo) ->  Meu Ano Fora do Óbvio.pdf
// Uso (dentro da pasta meu-ano-fora-do-obvio): node fonte/gerar-pdf.mjs
// O PDF sai com texto selecionável e sem JavaScript embutido.
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');

const raiz = join(dirname(fileURLToPath(import.meta.url)), '..');
const ler = (p) => readFileSync(join(raiz, p), 'utf8');
const modelo = ler('modelo/modelo.html').trim();
const prompt = ler('fonte/prompt-base.txt').replace('[[MODELO_HTML]]', modelo);
writeFileSync(join(raiz, 'prompt-meu-ano-fora-do-obvio.txt'), prompt);

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// Palavras com hífen não podem quebrar no fim da linha: na extração de texto o hífen some.
const semQuebra = (h) => h.replace(/[^\s<>]*\w-\w[^\s<>]*/g, (m) => m.length <= 40 ? `<span class="nb">${m}</span>` : m);
const img = (n) => 'data:image/jpeg;base64,' +
  readFileSync(join(raiz, 'fonte/imagens', `${n.includes('-') ? n : 'pdf-' + n}.jpg`)).toString('base64');

// O corpo do prompt é dividido: instruções (texto corrido) e modelo (código).
const corpo = prompt.split(/\n---\n/).slice(1).join('\n---\n').trim();
const [instrucoes, resto] = corpo.split('[[INICIO_MODELO]]').length > 1
  ? corpo.split('[[INICIO_MODELO]]') : [corpo.slice(0, corpo.indexOf(modelo)), corpo.slice(corpo.indexOf(modelo))];
const codigo = resto.slice(0, resto.indexOf(modelo) + modelo.length);
const fim = resto.slice(resto.indexOf(modelo) + modelo.length);

const tel = (n, legenda) => `<figure class="tel"><img src="${img(n)}"><figcaption>${legenda}</figcaption></figure>`;

const html = `<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Meu Ano Fora do Óbvio</title>
<style>
  @page { size: A4; margin: 0; }
  @page prompt { size: A4; margin: 15mm 16mm 16mm; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', 'DejaVu Sans', sans-serif; color: #ecebe7; }
  .pagina { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always;
            background: radial-gradient(circle at 50% -5%, rgba(201,169,110,.13), transparent 50%), #0e0e11; }
  .ouro { color: #c9a96e; }
  .kicker { font-size: 8.5pt; letter-spacing: .32em; text-transform: uppercase; color: #c9a96e; font-weight: 600; }
  .linha { height: .3mm; background: rgba(255,255,255,.1); }
  .num-pag { position: absolute; bottom: 10mm; right: 16mm; font-size: 8pt; color: #6d6b66; letter-spacing: .2em; }

  /* CAPA */
  .capa { padding: 24mm 22mm 20mm; display: flex; flex-direction: column; }
  .barras { display: flex; gap: 1.6mm; margin-bottom: 18mm; }
  .barras span { flex: 1; height: .5mm; background: rgba(255,255,255,.16); }
  .barras span:first-child { background: #c9a96e; }
  .titulo { font-size: 62pt; line-height: .94; font-weight: 800; letter-spacing: -.035em; margin: 8mm 0 8mm; color: #f5f4f0; }
  .titulo em { font-style: normal; color: #c9a96e; display: block; }
  .sub { font-size: 14pt; line-height: 1.5; max-width: 150mm; color: #cfcdc6; font-weight: 300; }
  .sub b { font-weight: 600; color: #f5f4f0; }
  .selos { display: flex; gap: 6mm; margin-top: 10mm; font-size: 9pt; letter-spacing: .14em; text-transform: uppercase; color: #a9a7a0; }
  .selos span::before { content: ""; display: inline-block; width: 1.6mm; height: 1.6mm; border-radius: 50%; background: #c9a96e; margin-right: 2.5mm; vertical-align: middle; }
  .acao { margin-top: auto; border-radius: 6mm; padding: 11mm 12mm; background: rgba(255,255,255,.035);
          box-shadow: inset 0 0 0 .3mm rgba(201,169,110,.5); }
  .acao .kicker { margin-bottom: 6mm; }
  .passo { display: flex; gap: 6mm; align-items: baseline; margin-bottom: 5mm; }
  .passo:last-child { margin-bottom: 0; }
  .passo .n { flex: none; width: 9mm; font-size: 22pt; font-weight: 200; color: #c9a96e; }
  .passo p { font-size: 16pt; line-height: 1.35; font-weight: 500; color: #f5f4f0; }
  .passo p small { display: block; font-size: 11pt; color: #a9a7a0; font-weight: 400; margin-top: 1mm; }
  .ia-topo { font-size: 8.3pt; line-height: 1.45; color: #cfcdc6; padding: 3mm 4mm; margin: -8mm 0 10mm;
             border: .3mm dashed rgba(201,169,110,.7); border-radius: 2.5mm; background: rgba(201,169,110,.06); }
  .ia-topo b { color: #c9a96e; letter-spacing: .04em; }
  .rodape-capa { margin-top: 7mm; font-size: 9pt; color: #8d8b85; line-height: 1.55; }
  .para-ia { margin-top: 6mm; font-size: 9pt; line-height: 1.5; color: #cfcdc6; padding: 3.5mm 4.5mm; border-radius: 3mm;
             border: .3mm dashed rgba(201,169,110,.6); }
  .para-ia b { color: #c9a96e; }
  .pessoas { display: grid; gap: 6mm; }
  .pessoa { display: grid; grid-template-columns: 1fr 29mm 29mm 29mm; gap: 4mm; align-items: center;
            padding-top: 5mm; border-top: .3mm solid rgba(201,169,110,.35); }
  .pessoa img { width: 100%; border-radius: 2.5mm; display: block; box-shadow: 0 0 0 .3mm rgba(255,255,255,.12); }
  .pessoa h3 { font-size: 13pt; font-weight: 600; color: #f5f4f0; margin-bottom: 2mm; }
  .pessoa p { font-size: 9.5pt; line-height: 1.55; color: #bebcb5; }
  .trio { display: grid; grid-template-columns: repeat(3, 1fr); gap: 7mm; }
  .trio h3 { font-size: 11.5pt; font-weight: 600; color: #f5f4f0; margin: 3mm 0 1mm; }
  .trio p { font-size: 9pt; line-height: 1.5; color: #bebcb5; }
  .duas { display: grid; grid-template-columns: 1fr 1fr; gap: 2.5mm; }
  .duas img { width: 100%; border-radius: 2.5mm; display: block; box-shadow: 0 0 0 .3mm rgba(255,255,255,.1); }

  /* PÁGINAS INTERNAS */
  .interna { padding: 20mm 20mm 18mm; }
  h2 { font-size: 27pt; font-weight: 700; letter-spacing: -.03em; line-height: 1.08; margin: 4mm 0 5mm; color: #f5f4f0; }
  .lead { font-size: 12pt; line-height: 1.6; color: #bebcb5; max-width: 160mm; margin-bottom: 9mm; font-weight: 300; }
  .tres { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6mm; margin-bottom: 10mm; }
  .tres div { padding-top: 5mm; border-top: .4mm solid #c9a96e; }
  .tres .n { font-size: 26pt; font-weight: 200; color: #c9a96e; line-height: 1; margin-bottom: 3mm; }
  .tres h3 { font-size: 12pt; font-weight: 600; margin-bottom: 2mm; color: #f5f4f0; }
  .tres p { font-size: 9.5pt; line-height: 1.55; color: #bebcb5; }
  .grade { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm 10mm; }
  .bloco h3 { font-size: 11pt; font-weight: 600; color: #f5f4f0; margin-bottom: 2.5mm; padding-bottom: 2.5mm; border-bottom: .3mm solid rgba(255,255,255,.1); }
  .bloco p, .bloco li { font-size: 9.5pt; line-height: 1.6; color: #bebcb5; }
  .bloco ul { list-style: none; } .bloco li { padding-left: 4mm; position: relative; margin-bottom: 1mm; }
  .bloco li::before { content: ""; position: absolute; left: 0; top: 2.2mm; width: 1.3mm; height: 1.3mm; border-radius: 50%; background: #c9a96e; }
  .bloco b { color: #e9e7e1; font-weight: 600; }
  .chip { display: inline-block; font-size: 7.5pt; letter-spacing: .2em; padding: .8mm 2.4mm; border-radius: 9mm; box-shadow: inset 0 0 0 .25mm currentColor; margin-right: 1.5mm; }
  .c-f { color: #9cc2a7; } .c-p { color: #d9b778; } .c-l { color: #aab3c9; }

  /* EXEMPLO */
  .telas { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5mm 5mm; }
  .tel img { width: 100%; border-radius: 3.5mm; display: block; box-shadow: 0 0 0 .3mm rgba(255,255,255,.1); }
  .tel figcaption { font-size: 7.5pt; color: #8d8b85; margin-top: 1.8mm; letter-spacing: .06em; }
  .nota { font-size: 8.5pt; color: #8d8b85; margin-top: 6mm; line-height: 1.55; }

  /* ARQUIVO DE COMANDO */
  .nb { white-space: nowrap; }
  .fluxo .texto:first-child::first-line { font-weight: 800; font-size: 12pt; }
  .fluxo { page: prompt; color: #1d1c1a; }
  .fluxo-topo { display: flex; justify-content: space-between; align-items: baseline; border-bottom: .4mm solid #c9a96e; padding-bottom: 3mm; margin-bottom: 5mm; }
  .fluxo-topo b { font-size: 12.5pt; } .fluxo-topo span { font-size: 8.5pt; color: #77746c; }
  .texto { white-space: pre-wrap; font-size: 9.2pt; line-height: 1.5; }
  .codigo { white-space: pre; font-family: 'DejaVu Sans Mono', monospace; font-size: 7.1pt; line-height: 1.38;
            background: #f5f3ee; border-radius: 2mm; padding: 4mm; margin: 2mm 0; color: #24221e; }
  .licenca { margin-top: 7mm; padding-top: 3mm; border-top: .3mm solid #e3dfd5; font-size: 8pt; color: #77746c; }
</style></head>
<body>

<section class="pagina capa">
  <div class="barras">${'<span></span>'.repeat(10)}</div>
  <div class="kicker">Retrospectiva 2026 · em stories</div>
  <h1 class="titulo">Meu Ano<em>Fora do Óbvio</em></h1>
  <p class="sub">A história do seu ano contada em 12 stories: <b>onde você esteve, a sua linha do tempo, o que construiu, a sua virada, suas forças e travas e o próximo passo</b>. Tudo tirado das suas próprias conversas, com nomes, datas e provas.</p>
  <div class="selos"><span>Qualquer IA</span><span>Só tocar</span><span>Nada inventado</span><span>Privado</span></div>
  <div class="acao">
    <div class="kicker">Como começar</div>
    <div class="passo"><div class="n">1</div><p>Anexe este PDF no chat da sua IA.</p></div>
    <div class="passo"><div class="n">2</div><p>Escreva <b style="color:#c9a96e">começar</b> e envie.<small>É a única palavra que você digita. Daí em diante, é só tocar nas opções.</small></p></div>
  </div>
  <p class="rodape-capa">Se a IA ainda perguntar o que fazer com o arquivo, responda: <b style="color:#c9a96e">começar</b>.<br>A sua IA não aceita PDF? Use o arquivo .txt: copie, cole no chat e envie.</p>
</section>

<section class="pagina interna">
  <div class="kicker">Como funciona</div>
  <h2>Três toques. Um ano inteiro em stories.</h2>
  <p class="lead">A IA conduz tudo com opções na tela. Ela lê o seu histórico (ou o que você escolher), monta um dossiê do seu ano e revela a retrospectiva com uma animação, como os grandes aplicativos fazem no fim do ano.</p>
  <div class="tres">
    <div><div class="n">01</div><h3>Escolha o caminho</h3><p>Profissional ou Pessoal. Um de cada vez, sem misturar trabalho e vida pessoal.</p></div>
    <div><div class="n">02</div><h3>Escolha a fonte</h3><p>Todo o histórico que a IA enxerga, um projeto específico, conversas coladas ou o Modo Entrevista.</p></div>
    <div><div class="n">03</div><h3>Toque em revelar</h3><p>A IA cria um arquivo com carregamento animado, linha do tempo, gráfico e os seus 12 stories em tela cheia.</p></div>
  </div>
  <div class="grade">
    <div class="bloco"><h3>Profundidade de verdade</h3><ul>
      <li>Empresas, cargos, equipes, produtos e projetos com os nomes que aparecem nas conversas</li>
      <li>As ideias que você propôs e se viraram realidade</li>
      <li>Cada card cita pelo menos dois fatos concretos</li>
      <li>Frases genéricas, do tipo "foi um ano de crescimento", são proibidas</li></ul></div>
    <div class="bloco"><h3>Cada ponto com prova</h3>
      <p><span class="chip c-f">FEITO</span> aconteceu, segundo as conversas</p>
      <p style="margin-top:1.5mm"><span class="chip c-p">PLANEJADO</span> ficou na intenção</p>
      <p style="margin-top:1.5mm"><span class="chip c-l">LEITURA</span> interpretação da IA, com a base explicada</p>
      <p style="margin-top:2mm">Cada card mostra a data e a conversa de origem. Sem prova, sem card.</p></div>
    <div class="bloco"><h3>Os 12 stories</h3><ul>
      <li>Capa com o seu arquétipo do ano · Capítulos do ano</li><li>Só você · Linha do tempo animada</li>
      <li>Superpoder · O que você construiu · A virada</li><li>Gráfico de temas mês a mês · Forças e travas</li>
      <li>Ficou pela metade · Em números · Próximo ano</li></ul></div>
    <div class="bloco"><h3>Privado por padrão</h3><ul>
      <li>Sem senha, sem cadastro, sem envio a outros serviços</li>
      <li>O botão "Modo postar" troca nomes de empresas e pessoas por termos genéricos</li>
      <li>O arquivo funciona offline, no celular ou no computador</li></ul></div>
  </div>
  <div class="num-pag">02</div>
</section>

<section class="pagina interna">
  <div class="kicker">Exemplo real do arquivo gerado</div>
  <h2>Assim fica a sua retrospectiva</h2>
  <p class="lead" style="margin-bottom:7mm">Capturas do arquivo que a IA entrega, preenchido com o caso de uma pessoa fictícia: gerente comercial que montou equipe, criou processos e lançou um produto próprio.</p>
  <div class="telas">
    ${tel('00', 'Carregamento animado')}${tel('01', 'Capa e arquétipo')}${tel('02', 'Capítulos do ano')}${tel('04', 'Linha do tempo')}
    ${tel('08', 'Temas do ano')}${tel('09', 'Forças e travas')}${tel('11', 'Em números')}${tel('12', 'Próximo ano')}
  </div>
  <p class="nota">Exemplo ilustrativo com dados fictícios. A sua retrospectiva sai só das suas conversas, com as suas empresas, os seus projetos, as suas datas e as suas palavras.</p>
  <div class="num-pag">03</div>
</section>

<section class="pagina interna">
  <div class="kicker">Para qualquer pessoa</div>
  <h2>Três pessoas, três retrospectivas</h2>
  <p class="lead" style="margin-bottom:6mm">O mesmo arquivo, enviado por pessoas diferentes, vira histórias diferentes, porque o material é de cada uma. Funciona para o lado profissional, para a vida pessoal e até para quem tem pouco histórico.</p>
  <div class="pessoas">
    <div class="pessoa"><div><h3>Rafa · Profissional</h3><p>Gerente comercial que montou equipe, criou processos e lançou um app próprio. 12 stories, de fevereiro a dezembro.</p></div>
      <img src="${img('pdf-02')}"><img src="${img('pdf-04')}"><img src="${img('pdf-08')}"></div>
    <div class="pessoa"><div><h3>Bia · Pessoal</h3><p>Do 1 km aos 5 km em 100 dias, as pazes com a irmã e uma casa nova. 12 stories, de janeiro a novembro.</p></div>
      <img src="${img('pes-03')}"><img src="${img('pes-04')}"><img src="${img('pes-08')}"></div>
    <div class="pessoa"><div><h3>Caio · Pouco material</h3><p>Só três conversas, de setembro e outubro. Versão curta e honesta: os outros meses aparecem como "sem dados".</p></div>
      <img src="${img('inc-01')}"><img src="${img('inc-04')}"><img src="${img('inc-06')}"></div>
  </div>
  <p class="nota" style="margin-top:5mm">Pessoas e dados fictícios, usados só como exemplo.</p>
  <div class="num-pag">04</div>
</section>

<section class="pagina interna">
  <div class="kicker">Para tirar o máximo</div>
  <h2>Dicas e dúvidas</h2>
  <div class="grade" style="margin-top:8mm">
    <div class="bloco"><h3>Para um resultado mais profundo</h3><ul>
      <li>Use a IA onde você mais conversou durante o ano: é lá que está a sua história.</li>
      <li>Se ela oferecer, escolha "Todo o histórico que eu consigo ver".</li>
      <li>Se for colar conversas, escolha as de meses diferentes e mantenha as datas.</li>
      <li>Conversas sobre decisões, planos e problemas rendem mais que perguntas rápidas.</li></ul></div>
    <div class="bloco"><h3>Depois de pronta, só tocar</h3><ul>
      <li><b>Versão para postar</b>: sem nomes, pronta para as redes</li>
      <li><b>Fazer o outro caminho</b>: Pessoal ou Profissional</li>
      <li><b>Aprofundar um story</b>: mais detalhes e provas</li>
      <li><b>Gerar imagens</b>: as artes, se a IA gerar imagem</li>
      <li><b>Versão LinkedIn</b>: texto do ano profissional</li></ul></div>
    <div class="bloco"><h3>Perguntas frequentes</h3>
      <p><b>Funciona em qualquer IA?</b> Sim. Nas que leem PDF e criam arquivos, você recebe o app de stories. Nas outras, recebe os stories como cards no próprio chat.</p>
      <p style="margin-top:2mm"><b>Funciona no celular e na versão gratuita?</b> Sim, desde que a IA aceite anexar arquivo. Se não aceitar, use o arquivo .txt: copie e cole no chat.</p>
      <p style="margin-top:2mm"><b>Uso pouco IA ou ela não vê meu histórico.</b> Escolha o Modo Entrevista: 6 perguntas de tocar.</p>
      <p style="margin-top:2mm"><b>Minha IA não cria arquivos.</b> Você recebe os 12 stories como cards no próprio chat, com tabela e gráfico em texto.</p>
      <p style="margin-top:2mm"><b>Algo saiu genérico ou errado.</b> Toque em "Aprofundar um story" ou peça para mostrar as provas.</p></div>
    <div class="bloco"><h3>Privacidade</h3>
      <p>As instruções proíbem a IA de pedir senha, de fingir que vê o que não vê, de enviar suas conversas a outros serviços e de publicar qualquer coisa.</p>
      <p style="margin-top:2mm">O que você envia no chat segue a política de privacidade da IA que você usa.</p></div>
  </div>
  <p class="nota" style="position:absolute;bottom:16mm;left:20mm;right:40mm">Meu Ano Fora do Óbvio · versão 4.2 · Licença de uso pessoal: use à vontade para criar as suas retrospectivas. Não revenda nem redistribua este arquivo sem autorização.</p>
  <div class="num-pag">05</div>
</section>

<section class="fluxo">
  <div class="texto">${semQuebra(esc(instrucoes.trimEnd()))}</div>
  <div class="codigo">${esc(codigo.trim())}</div>
  <div class="texto">${semQuebra(esc(fim.trim()))}</div>
</section>
</body></html>`;


const browser = await chromium.launch();
const page = await browser.newPage();
// 1) O produto: só o arquivo de comando, para a IA ler e executar.
const htmlIA = html.replace(/<body>[\s\S]*?<section class="fluxo">/, '<body>\n<section class="fluxo">');
await page.setContent(htmlIA, { waitUntil: 'load' });
await page.pdf({ path: join(raiz, 'Meu Ano Fora do Óbvio.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
// 2) Opcional: as páginas de apresentação, para a página de vendas.
const htmlVenda = html.replace(/<section class="fluxo">[\s\S]*?<\/section>/, '');
await page.setContent(htmlVenda, { waitUntil: 'load' });
await page.pdf({ path: join(raiz, 'material-de-venda.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
await browser.close();
console.log('TXT e PDF gerados.');
