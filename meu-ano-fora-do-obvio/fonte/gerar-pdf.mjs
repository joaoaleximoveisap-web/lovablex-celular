// Gera "Meu Ano Fora do Óbvio.pdf" a partir de prompt-meu-ano-fora-do-obvio.txt.
// Uso (dentro da pasta meu-ano-fora-do-obvio): node fonte/gerar-pdf.mjs
// O PDF sai com texto selecionável e sem JavaScript embutido.
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');

const raiz = join(dirname(fileURLToPath(import.meta.url)), '..');
const prompt = readFileSync(join(raiz, 'prompt-meu-ano-fora-do-obvio.txt'), 'utf8');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const corpo = prompt.split(/\n---\n/).slice(1).join('\n---\n').trim();

// Exemplo ilustrativo (dados fictícios do caso de teste profissional).
const exemplo = [
  ['g1', 'Capa', 'Meu Ano Fora do Óbvio 2026', 'Profissional · fev a nov · feito com as conversas que eu escolhi.', ''],
  ['g2', 'Só você', 'Você virou a pessoa das planilhas', 'Montou uma em abril; em agosto, três colegas pediam ajuda com as deles.', 'FEITO · 03/abr e 19/ago'],
  ['g3', 'Arquétipo', 'A Arquiteta do Caos Organizado', 'Planilha, rotina de entregas e um roteiro de estudos: você organiza o que ninguém organiza.', 'LEITURA · abr, mai, jul'],
  ['g4', 'Superpoder', 'Transformar bagunça em processo', 'Reorganizou a entrega semanal e acabou com o retrabalho de março.', 'FEITO · 11/mai'],
  ['g5', 'Mais forças', 'Aprende rápido. Ensina melhor.', 'Concluiu o curso de dados e virou a referência do time no assunto.', 'FEITO · 28/jun'],
  ['g1', 'A virada', 'De analista a produto', 'Em julho, a decisão: pedir a vaga interna de Produto. Em setembro, aprovada.', 'FEITO · 14/jul e 02/set'],
  ['g3', 'Kriptonita', 'O "sim" antes da agenda', 'Em junho, setembro e outubro: "aceitei e agora não dá tempo". Isso tem conserto.', 'LEITURA · jun, set, out'],
  ['g2', 'Pela metade', 'O portfólio ainda espera', 'Planejado em maio e em outubro, sem sinal de que saiu. Ainda dá tempo.', 'PLANEJADO · mai e out'],
  ['g4', 'Em números', '1 curso · 1 promoção · 3 colegas', 'Só números que aparecem nas conversas. Nada de contar mensagens.', 'FEITO · jun, set, ago'],
  ['g5', 'Próximo ano', 'Manter. Mudar. Começar.', 'Manter os processos. Mudar o "sim" automático. Esta semana: bloquear 2 h para o portfólio.', ''],
];
const cardsExemplo = exemplo.map(([g, nome, titulo, frase, prova], i) => `
  <div class="mini ${g}">
    <div class="b">${exemplo.map((_, j) => `<i class="${j <= i ? 'on' : ''}"></i>`).join('')}</div>
    <small>${i + 1}/10 · ${nome}</small>
    <strong>${titulo}</strong>
    <p>${frase}</p>
    ${prova ? `<div class="prova">${prova}</div>` : '<div class="prova vazio">Retrospectiva 2026</div>'}
  </div>`).join('');

const html = `<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Meu Ano Fora do Óbvio</title>
<style>
  @page { size: A4; margin: 0; }
  @page prompt { size: A4; margin: 15mm 17mm 16mm; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', 'DejaVu Sans', sans-serif; color: #15121f; }
  .pagina { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; }
  .disp { font-family: 'Inter Display', 'Inter', sans-serif; font-weight: 900; letter-spacing: -.02em; }
  .num-pag { position: absolute; bottom: 9mm; right: 14mm; font-size: 8pt; color: #9a93b0; }

  /* CAPA */
  .capa { background: radial-gradient(circle at 15% 10%, #ff3d7f 0, transparent 45%),
                      radial-gradient(circle at 90% 30%, #7b3dff 0, transparent 50%),
                      radial-gradient(circle at 30% 95%, #ffb020 0, transparent 45%), #120a24;
          color: #fff; padding: 20mm; display: flex; flex-direction: column; }
  .barras { display: flex; gap: 2mm; margin-bottom: 14mm; }
  .barras span { flex: 1; height: 1.2mm; border-radius: 1mm; background: rgba(255,255,255,.35); }
  .barras span:first-child { background: #fff; }
  .selo { font-size: 10pt; letter-spacing: .25em; text-transform: uppercase; opacity: .85; }
  .titulo { font-size: 60pt; line-height: .95; margin: 6mm 0; }
  .titulo em { font-style: normal; color: #ffe066; }
  .sub { font-size: 15pt; line-height: 1.4; max-width: 150mm; opacity: .94; }
  .chips { display: flex; gap: 2.5mm; flex-wrap: wrap; margin-top: 8mm; }
  .chips span { font-size: 9.5pt; border: .3mm solid rgba(255,255,255,.5); border-radius: 10mm; padding: 1.5mm 4mm; }
  .acao { margin-top: auto; background: #fff; color: #15121f; border-radius: 8mm; padding: 10mm 11mm; box-shadow: 0 4mm 12mm rgba(0,0,0,.35); }
  .acao .passo { display: flex; gap: 5mm; align-items: flex-start; margin-bottom: 6mm; }
  .acao .passo:last-of-type { margin-bottom: 0; }
  .acao .n { flex: none; width: 11mm; height: 11mm; border-radius: 50%; background: #7b3dff; color: #fff; font-weight: 800; font-size: 15pt; display: flex; align-items: center; justify-content: center; }
  .acao p { font-size: 15pt; line-height: 1.35; padding-top: 1.5mm; }
  .frase { display: inline-block; margin-top: 2mm; font-weight: 800; font-size: 19pt; background: #ffe066; padding: 1mm 3mm; border-radius: 2mm; }
  .rodape-capa { margin-top: 6mm; font-size: 9.5pt; opacity: .85; line-height: 1.5; }

  /* PÁGINAS CLARAS */
  .clara { background: #faf7ff; padding: 18mm 18mm 16mm; }
  .kicker { font-size: 9pt; letter-spacing: .22em; text-transform: uppercase; color: #7b3dff; font-weight: 700; margin-bottom: 2mm; }
  h2 { font-size: 26pt; margin-bottom: 4mm; }
  .lead { font-size: 12pt; line-height: 1.5; color: #3b3550; margin-bottom: 8mm; max-width: 160mm; }
  .passos3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5mm; margin-bottom: 9mm; }
  .p3 { background: #fff; border-radius: 5mm; padding: 6mm; border: .3mm solid #e6e0f5; }
  .p3 .n { font-size: 26pt; color: #7b3dff; line-height: 1; margin-bottom: 3mm; }
  .p3 h3 { font-size: 12pt; margin-bottom: 2mm; } .p3 p { font-size: 9.5pt; line-height: 1.45; color: #3b3550; }
  .grade { display: grid; grid-template-columns: 1fr 1fr; gap: 4.5mm; }
  .card { background: #fff; border: .3mm solid #e6e0f5; border-radius: 4mm; padding: 5mm 6mm; }
  .card h3 { font-size: 11.5pt; margin-bottom: 2mm; }
  .card p, .card li { font-size: 9.5pt; line-height: 1.45; color: #3b3550; }
  .card ul { padding-left: 4.5mm; } .card li { margin-bottom: .8mm; }
  .tag { display: inline-block; font-size: 8pt; font-weight: 800; letter-spacing: .06em; border-radius: 2mm; padding: .6mm 2mm; margin-right: 1mm; color: #fff; }
  .t-f { background: #00a37a; } .t-p { background: #e08a00; } .t-l { background: #7b3dff; }

  /* EXEMPLO: 10 MINI STORIES */
  .escura { background: #120a24; color: #fff; padding: 15mm 15mm 12mm; }
  .escura .kicker { color: #ffe066; } .escura .lead { color: #d8d2ea; margin-bottom: 7mm; }
  .minis { display: grid; grid-template-columns: repeat(5, 1fr); gap: 3.5mm; }
  .mini { height: 90mm; border-radius: 4mm; padding: 4.5mm 3.8mm; display: flex; flex-direction: column; color: #fff; }
  .mini .b { display: flex; gap: .6mm; margin-bottom: 4mm; } .mini .b i { flex: 1; height: .6mm; background: rgba(255,255,255,.35); border-radius: 1mm; } .mini .b i.on { background: #fff; }
  .mini small { font-size: 6.3pt; letter-spacing: .14em; text-transform: uppercase; opacity: .9; }
  .mini strong { font-family: 'Inter Display','Inter',sans-serif; font-weight: 900; font-size: 13pt; line-height: 1.05; margin: 2.5mm 0; letter-spacing: -.01em; }
  .mini p { font-size: 7.6pt; line-height: 1.38; }
  .mini .prova { margin-top: auto; font-size: 6.4pt; font-weight: 700; background: rgba(0,0,0,.3); border-radius: 1.5mm; padding: 1.6mm 2mm; letter-spacing: .02em; }
  .mini .prova.vazio { background: rgba(255,255,255,.18); }
  .g1 { background: linear-gradient(160deg,#ff3d7f,#7b3dff); } .g2 { background: linear-gradient(160deg,#00b39f,#1e3cff); }
  .g3 { background: linear-gradient(160deg,#ff8a00,#e5266a); } .g4 { background: linear-gradient(160deg,#7b3dff,#1e3cff); }
  .g5 { background: linear-gradient(160deg,#e5266a,#ff8a00); }
  .nota-ex { font-size: 8.5pt; color: #b7b0cc; margin-top: 5mm; line-height: 1.5; }
  .bonus { display: grid; grid-template-columns: repeat(3,1fr); gap: 3.5mm; margin-top: 6mm; }
  .bonus div { background: rgba(255,255,255,.08); border-radius: 3mm; padding: 4mm; font-size: 8.5pt; line-height: 1.45; color: #e9e4f7; }
  .bonus b { display: block; color: #ffe066; font-size: 8pt; letter-spacing: .15em; text-transform: uppercase; margin-bottom: 1.5mm; }

  /* PROMPT */
  .fluxo { page: prompt; }
  .prompt-topo { display: flex; justify-content: space-between; align-items: baseline; border-bottom: .5mm solid #7b3dff; padding-bottom: 3mm; margin-bottom: 5mm; }
  .prompt-topo b { font-size: 13pt; } .prompt-topo span { font-size: 9pt; color: #6a6480; }
  .texto { white-space: pre-wrap; font-size: 9.3pt; line-height: 1.48; color: #1d1a29; }
  .licenca { margin-top: 8mm; padding-top: 3mm; border-top: .3mm solid #e6e0f5; font-size: 8pt; color: #6a6480; }
</style></head>
<body>

<!-- 1 · CAPA -->
<section class="pagina capa">
  <div class="barras">${'<span></span>'.repeat(10)}</div>
  <div class="selo">Retrospectiva 2026 · em stories</div>
  <h1 class="titulo disp">Meu Ano<br><em>Fora do Óbvio</em></h1>
  <p class="sub">Seus pontos fortes, sua kriptonita, suas viradas e o seu próximo passo, contados em 10 stories feitos a partir das conversas que <b>você</b> escolher. Cada pessoa recebe uma retrospectiva diferente.</p>
  <div class="chips"><span>Funciona em qualquer IA</span><span>Stories, feed e LinkedIn</span><span>Nada inventado</span><span>Privado por padrão</span></div>
  <div class="acao">
    <div class="passo"><div class="n">1</div><p>Anexe este PDF à sua IA, qualquer uma.</p></div>
    <div class="passo"><div class="n">2</div><p>Escreva:<br><span class="frase">Começar minha retrospectiva.</span></p></div>
  </div>
  <p class="rodape-capa">A sua IA não lê PDF? Copie o texto a partir da página 5 (ele é selecionável) ou use o arquivo .txt que acompanha este PDF, cole no chat e escreva a mesma frase.<br>Para a IA: as instruções estão na seção "Instruções para a IA", a partir da página 5.</p>
</section>

<!-- 2 · COMO FUNCIONA -->
<section class="pagina clara">
  <div class="kicker">Como funciona</div>
  <h2 class="disp">Três minutos de conversa. Um ano inteiro em stories.</h2>
  <p class="lead">Você não precisa saber escrever prompt nem instalar nada. A IA conduz tudo no chat, com uma pergunta por vez, e só começa quando você pedir.</p>
  <div class="passos3">
    <div class="p3"><div class="n disp">01</div><h3>Escolha o caminho</h3><p>A primeira pergunta é sempre: <b>Profissional ou Pessoal?</b> Um de cada vez, sem misturar trabalho e vida pessoal.</p></div>
    <div class="p3"><div class="n disp">02</div><h3>Escolha as conversas</h3><p>Use o histórico da IA (se ela tiver acesso), cole trechos, envie uma exportação ou responda o <b>Modo Entrevista</b>, com 7 perguntas.</p></div>
    <div class="p3"><div class="n disp">03</div><h3>Receba seus stories</h3><p>A IA confirma o período e entrega 10 stories com prova de onde cada ponto veio, além de uma versão para postar.</p></div>
  </div>
  <div class="grade">
    <div class="card"><h3>O que você recebe</h3><ul>
      <li>10 stories: Só você, Arquétipo do ano, Superpoder, Kriptonita, A virada, Próximo ano e mais</li>
      <li>Bônus: Palavra do ano, Frase do ano (sua, citada de verdade) e Linha do tempo</li>
      <li>Versão para postar sem dados sensíveis, com legenda pronta</li>
      <li>Versão LinkedIn para o caminho Profissional</li></ul></div>
    <div class="card"><h3>Cada ponto tem um selo</h3>
      <p><span class="tag t-f">FEITO</span> aconteceu de verdade, segundo as conversas.</p>
      <p style="margin-top:1.5mm"><span class="tag t-p">PLANEJADO</span> ficou na intenção, sem confirmação.</p>
      <p style="margin-top:1.5mm"><span class="tag t-l">LEITURA</span> é uma interpretação da IA, com base explicada.</p>
      <p style="margin-top:2mm">Sem prova, sem card. A IA não inventa datas, números nem sentimentos.</p></div>
    <div class="card"><h3>Visual que se adapta à sua IA</h3><ul>
      <li>Gera imagens? Ela cria as artes em 9:16 ou 4:5.</li>
      <li>Gera página ou código? Ela cria um app de stories offline, com botões de avançar e voltar.</li>
      <li>Só escreve texto? Você recebe os cards prontos e um guia de cores para montar no seu app de design.</li></ul></div>
    <div class="card"><h3>Você no controle</h3><ul>
      <li>Nenhuma senha, nenhum cadastro</li>
      <li>Nada é publicado nem enviado a outros serviços</li>
      <li>Meses sem dados aparecem como "sem dados", nunca como fracasso</li>
      <li>Quantidade de mensagens nunca vira medida de esforço</li></ul></div>
  </div>
  <div class="num-pag">2</div>
</section>

<!-- 3 · EXEMPLO -->
<section class="pagina escura">
  <div class="kicker">Exemplo completo</div>
  <h2 class="disp">Assim fica uma retrospectiva de verdade</h2>
  <p class="lead">Caminho Profissional de uma pessoa fictícia, com conversas de fevereiro a novembro. Repare na prova no rodapé de cada card.</p>
  <div class="minis">${cardsExemplo}</div>
  <div class="bonus">
    <div><b>Palavra do ano</b>Estrutura: do caos de março à vaga de Produto em setembro.</div>
    <div><b>Frase do ano</b>"Se eu documentar uma vez, nunca mais explico de novo." (conversa de 11/mai)</div>
    <div><b>Legenda pronta</b>Meu ano em 10 stories: menos caos, mais processo e uma virada que eu não esperava. #retrospectiva2026 #meuanoforadoobvio</div>
  </div>
  <p class="nota-ex">Exemplo ilustrativo com dados fictícios. A sua retrospectiva sai só das suas conversas, com as suas datas e as suas palavras.</p>
  <div class="num-pag">3</div>
</section>

<!-- 4 · DICAS, COMANDOS, FAQ -->
<section class="pagina clara">
  <div class="kicker">Para tirar o máximo</div>
  <h2 class="disp">Dicas, comandos e dúvidas</h2>
  <div class="grade" style="margin-top:6mm">
    <div class="card"><h3>Para um resultado incrível</h3><ul>
      <li>Escolha conversas de meses diferentes; quanto mais o ano estiver coberto, melhor.</li>
      <li>Mantenha as datas ao colar trechos.</li>
      <li>Inclua conversas de decisões, planos e desabafos de trabalho (ou de vida), não só perguntas rápidas.</li>
      <li>Antes de colar, apague o que não quer mostrar: nomes de terceiros, valores, dados de saúde.</li></ul></div>
    <div class="card"><h3>Comandos depois da entrega</h3><ul>
      <li><b>Refazer story 4</b>: reescreve um card</li>
      <li><b>Mais ousado</b> / <b>Mais leve</b>: muda o tom, não os fatos</li>
      <li><b>Versão feed</b>: carrossel 4:5</li>
      <li><b>Versão LinkedIn</b>: texto profissional</li>
      <li><b>Trocar arquétipo</b>: 3 alternativas</li>
      <li><b>Mostrar provas</b>: a evidência de cada card</li>
      <li><b>Fazer o outro caminho</b>: Pessoal ou Profissional</li></ul></div>
    <div class="card"><h3>Perguntas frequentes</h3>
      <p><b>Minha IA não vê meu histórico. E agora?</b><br>Ela vai dizer isso e pedir trechos ou uma exportação. Ou use o Modo Entrevista: 7 perguntas e pronto.</p>
      <p style="margin-top:2mm"><b>Só uso IA há poucos meses.</b><br>Sem problema: a retrospectiva diz quais meses cobre e não trata os outros como vazios.</p>
      <p style="margin-top:2mm"><b>A IA começou sem eu pedir ou inventou algo.</b><br>Escreva: "Siga as instruções do PDF desde o início." ou "Mostrar provas".</p></div>
    <div class="card"><h3>Privacidade em primeiro lugar</h3>
      <p>As instruções proíbem a IA de pedir senha, de fingir que vê o que não vê, de enviar suas conversas a outros serviços e de publicar qualquer coisa.</p>
      <p style="margin-top:2mm">A versão para postar troca nomes, valores, contatos e temas sensíveis por termos genéricos. Você decide o que vai para as redes.</p>
      <p style="margin-top:2mm">Lembre-se: o que você cola no chat segue a política de privacidade da IA que você usa.</p></div>
  </div>
  <div class="num-pag">4</div>
</section>

<!-- 5+ · PROMPT -->
<section class="fluxo">
  <div class="prompt-topo"><b>Prompt completo · Meu Ano Fora do Óbvio 2.0</b><span>Texto selecionável · também em .txt</span></div>
  <div class="texto">${esc(corpo)}</div>
  <div class="licenca">Meu Ano Fora do Óbvio · versão 2.0 · Licença de uso pessoal: use à vontade para criar as suas retrospectivas. Não revenda nem redistribua este arquivo sem autorização.</div>
</section>

</body></html>`;

writeFileSync(join(raiz, 'fonte', 'pdf.html'), html);
const browser = await chromium.launch();
const page = await browser.newPage();
await page.setContent(html, { waitUntil: 'load' });
await page.pdf({ path: join(raiz, 'Meu Ano Fora do Óbvio.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true });
await browser.close();
console.log('PDF gerado.');
