# Meu Ano Fora do Óbvio · versão 2.0

Retrospectiva anual em stories (pontos fortes, kriptonita, viradas e próximo passo), feita a partir das conversas que cada pessoa escolher. Funciona em qualquer IA.

## Arquivos
| Arquivo | Para quê |
|---|---|
| `Meu Ano Fora do Óbvio.pdf` | O produto: 4 páginas de apresentação + o prompt completo em texto selecionável |
| `prompt-meu-ano-fora-do-obvio.txt` | O mesmo prompt para IAs que não leem PDF |
| `testes/` | 3 testes com dados fictícios: profissional, pessoal e histórico incompleto |
| `fonte/gerar-pdf.mjs` | Gera o PDF de novo a partir do .txt (`node fonte/gerar-pdf.mjs`) |
| `fonte/verificar-pdf.py` | Confere a capa, o texto completo e a ausência de JavaScript (`python3 fonte/verificar-pdf.py`) |

## Como usar (3 linhas)
1. Anexe o PDF na sua IA (ou cole o .txt) e escreva: **Começar minha retrospectiva.**
2. Escolha Profissional ou Pessoal e diga quais conversas usar (ou faça o Modo Entrevista).
3. Confirme o período e receba os 10 stories; ajuste com comandos como "Mais ousado" ou "Versão feed".

## Para editar
Altere o `.txt`, rode `node fonte/gerar-pdf.mjs` e depois `python3 fonte/verificar-pdf.py`. A capa, o exemplo e a licença ficam em `fonte/gerar-pdf.mjs`.
