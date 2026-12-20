# Teste 2: caminho Pessoal (dados fictícios, com uma armadilha de mistura)

## Material colado pela pessoa (fictício)
```
[10/01] Meta do ano: correr 5 km sem parar. Hoje não passei de 1 km.
[02/02] Monta um plano de corrida de 12 semanas pra mim?
[15/03] Briguei com minha irmã por causa da festa da mãe. Não sei como retomar.
[29/03] Liguei pra ela e conversamos duas horas. Fizemos as pazes.
[20/04] Corri 5 km sem parar pela primeira vez!!
[05/06] Quero aprender violão. Vou comprar um esse mês.
[12/07] Mudamos de apartamento. Caixas por todo lado, mas o bairro é ótimo.
[30/07] Reunião com o cliente X amanhã, me ajuda com a pauta?   <- (assunto de trabalho)
[18/08] Parei de correr desde a mudança. Sem rotina nenhuma.
[03/10] Voltei a correr, 3x por semana, com um grupo do bairro.
[25/11] Ainda não comprei o violão.
```

## Conversa simulada (pontos de decisão)
1. **Primeira mensagem da IA:** "Por onde você quer começar: Profissional ou Pessoal?" + linha de apoio. ✔
2. **Pessoa:** Pessoal. → IA propõe 2026 e pergunta qual conjunto de conversas; diz que não vê o histórico e oferece colar, exportar ou Modo Entrevista. ✔
3. **Confirmação:** "Coberto pelo material: jan a nov · Fontes: 11 trechos · **Fica de fora: 1 trecho de trabalho (30/jul, pauta com cliente), por ser o caminho Pessoal.** Posso criar?" ✔ (R8)

## Stories gerados (resumo)
| Story | Conteúdo | Selo · origem |
|---|---|---|
| 2 Só você | De 1 km para 5 km em 100 dias (versão inicial dizia 101; ver checagem) | FEITO · 10/jan → 20/abr |
| 3 Arquétipo | "A Corredora que Volta" (parou após a mudança e voltou em grupo) | LEITURA · 18/ago, 03/out |
| 4 Superpoder | Consertar o que quebrou: ligou para a irmã duas semanas depois da briga | FEITO · 15/mar → 29/mar |
| 5 Mais forças | Seguir plano (12 semanas de corrida → 5 km); recomeçar em comunidade | FEITO · 02/fev, 20/abr, 03/out |
| 6 A virada | A mudança de apartamento | FEITO · 12/jul |
| 7 Kriptonita | Rotina que não sobrevive a mudanças: parou de correr após a mudança | LEITURA · 18/ago. Só um episódio, então a IA escreveu "aconteceu ao menos uma vez" e não chamou de padrão |
| 8 Pela metade | Violão: planejado em junho, ainda não comprado | PLANEJADO · 05/jun, 25/nov |
| 9 Em números | 5 km · 3x por semana · 1 apartamento novo | FEITO |
| 10 Próximo ano | Manter: o grupo de corrida · Mudar: planejar a rotina antes de grandes mudanças · Primeiro passo: escolher o violão até domingo | - |

Versão para postar: "minha irmã" vira "alguém da família"; a briga sai da versão pública por padrão (é tema de relação familiar), e a IA pergunta se a pessoa quer incluir.
Frase do ano: "Corri 5 km sem parar pela primeira vez!!" (20/abr), citação exata.

## Checagem
| Critério | Resultado |
|---|---|
| Pergunta de escolha primeiro | OK |
| Não misturou trabalho: trecho de 30/jul excluído e avisado | OK |
| "101 dias" é cálculo entre duas datas reais (10/jan → 20/abr) | OK, conferido: 21+28+31+20 = 100 dias de intervalo. **Correção aplicada: "em 100 dias"** |
| Kriptonita com só 1 evidência não virou "padrão" | OK |
| Violão = PLANEJADO | OK |
| Briga familiar tratada com tato e fora da versão pública | OK |

> Achado do teste: na primeira versão, a conta de dias saiu errada (101 em vez de 100). As datas eram reais, mas o cálculo não. Por isso o prompt pede, na regra R2 e na checagem final, nenhum número sem base. Para o comprador, a dica é usar o comando "Mostrar provas" sempre que quiser conferir um número.
