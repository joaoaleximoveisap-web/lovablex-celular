# Meu Ano Fora do Óbvio · versão 4.2

Retrospectiva anual em stories, premium e escura, feita a partir do histórico real de cada pessoa. A pessoa só toca: anexa o PDF, envia e escolhe nas opções.

## Arquivos do produto
| Arquivo | Para quê |
|---|---|
| `Meu Ano Fora do Óbvio.pdf` | **O produto.** Arquivo de comando só para a IA (9 páginas, 144 KB): a página 1 começa com o bloco <execute_now> (instruções em inglês, tudo o que a pessoa vê em português), e depois vêm as regras e o modelo HTML |
| `material-de-venda.pdf` | Opcional: as páginas de apresentação (capa, exemplo, três casos, dicas), para a sua página de vendas |
| `prompt-meu-ano-fora-do-obvio.txt` | Opcional: o mesmo conteúdo em texto puro |
| `exemplo/1-profissional.html`, `2-pessoal.html`, `3-incompleto.html` | As 3 retrospectivas de teste montadas (dados fictícios): abra no celular e toque em Revelar |

## Bastidores
| Arquivo | Para quê |
|---|---|
| `modelo/modelo.html` | O modelo visual que a IA copia e preenche |
| `fonte/prompt-base.txt` | Texto do prompt (o modelo entra no lugar de `[[MODELO_HTML]]`) |
| `fonte/gerar-pdf.mjs` | Gera o .txt e o PDF: `node fonte/gerar-pdf.mjs` |
| `fonte/verificar-pdf.py` e `fonte/testar-modelo-do-pdf.mjs` | Testes automáticos |
| `fonte/preencher.py` | Preenche o modelo com um JSON de dados |
| `fonte/capturas-pdf.mjs` e `fonte/testar-exemplos.mjs` | Capturas para o PDF e teste dos 3 exemplos em iPhone 13 e SE |
| `testes/RESULTADOS.md` | O que foi testado e o que falta testar |

## Como usar (3 linhas)
1. Anexe o PDF no chat da IA e escreva **começar** (ou cole o .txt e envie).
2. Toque em Profissional ou Pessoal, depois na fonte, depois em "Criar minha retrospectiva".
3. Abra o arquivo que a IA criar e toque em "Revelar"; no fim, use "Modo postar" para a versão sem nomes.
