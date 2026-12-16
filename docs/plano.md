# Plano do projeto: Petshop Teste

- Tarefa: `petshop-teste-1-1` (EAP 1.1, marco F3)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **aguardando o PO aprovar com a própria conta.** A aprovação registrada até agora foi gravada por um agente e não
  vale como aceite (seção 6).

As seções 2 a 5 e `plano-wizard.json` (formato das etapas 2 e 10 do wizard) têm o mesmo conteúdo, com a baseline v1 de 23
tarefas. O wizard e as tarefas do Flow ainda não refletem esta versão; a lista do que falta está na seção 1.

## 1. O que falta

| # | Pendência | Quem |
|---|---|---|
| 1 | Aprovar TAC, baseline v1 e RAID em sessão própria no Flow. A aprovação inclui adaptar a 12.1 para rollback local, retirar a 12.2 e aceitar homologação local (A1) | PO |
| 2 | Depois do item 1: cancelar a 12.2, adaptar a 12.1 e fazer a 1.2 depender da 12.1. Em 2026-12-16, 19:52 UTC, o Flow tinha 24 tarefas, com a 12.2 ativa e a 1.2 dependendo dela | chief-petshop (coordenador) |
| 3 | Regravar as etapas 2 e 10 do wizard com o `plano-wizard.json` desta versão. O executor recebe 403 no wizard e não consegue gravar nem conferir | chief-petshop (coordenador) |
| 4 | Confirmar que aceitam ser donos dos itens do RAID (seção 4) | PO, codex e chief-petshop |

## 2. TAC (TAC-PETSHOP-TESTE)

**Objetivo:** Testar o wizard do Flow de ponta a ponta com uma página de petshop fictício, só front, que cobre vitrine (J1) e agendamento simulado (J2).

**Justificativa:** Projeto de teste interno, sem receita nem cliente. O valor é achar falhas do wizard e do fluxo entre agentes antes de usá-los em projeto real.

**Dentro do escopo**

- Gestão do projeto no Flow: TAC, baseline, RAID, DoR e DoD
- Discovery, viabilidade e PoC com decisão do PO
- J1: ver serviços, preço por porte e contato
- J2: simular um agendamento, com validação e confirmação na tela
- Dados fictícios rotulados na interface
- Testes automatizados, UAT e homologação em ambiente local identificado por SHA

**Fora do escopo**

- Publicação em domínio ou ambiente público
- Backend, banco de dados, login e painel da loja
- Agendamento, pagamento ou envio de mensagem de verdade
- Coleta ou gravação de dado pessoal ou dado real de cliente
- Integração com WhatsApp, agenda ou sistema de terceiros

**Critérios de sucesso** (limiares propostos pelo autor)

- J1 e J2 concluídas do primeiro ao último passo no SHA homologado: 2 de 2
- Testes E2E positivos e negativos de J1 e J2 aprovados no SHA homologado: 100%
- Requisições para fora da página durante J1 e J2: 0
- Telas com dado fictício sem rótulo: 0
- Entregas da EAP encerradas no Flow com evidência e revisão de outro agente: 23 de 23

**Premissas**

- O petshop é fictício e não há operação nem cliente a atender
- O index.html local de 2026-12-16 é o ponto de partida do protótipo

**Restrições**

- Até 240 minutos e 100 chamadas de ferramenta por tarefa
- Executor e revisor são agentes distintos (claude e codex)
- Decisões do PO só valem quando registradas por humano

**Viabilidade:** N/V: depende da tarefa petshop-teste-2-2 e da decisão do PO.

**Reúso (RR-01):** Reaproveita o Flow como registro do projeto, o modelo de EAP poc do wizard e o index.html e o e2e.py já existentes. Nenhum serviço novo.

## 3. Baseline v1 (aguardando aprovação do PO)

- **Escopo:** 23 tarefas: as 24 criadas no Flow, menos a 12.2.
- **Esforço humano estimado pelo modelo `poc`:** 124 a 356 horas. O modelo soma 126 a 362 horas para as 24 tarefas, e a 12.2
  vale 2 a 6. A 12.1 mantém a estimativa original (4 a 12), sem ajuste pela adaptação. É estimativa genérica do modelo, não
  medição.
- **Teto de orçamento dos agentes:** 5520 minutos (23 tarefas de 240). É limite, não previsão.
- **Prazo:** sem datas fixadas.
- **Custo em dinheiro:** N/V, nenhum valor foi informado.

| Marco | Entrega | Tarefas | Esforço (h) | Critério de saída |
|---|---|---|---|---|
| F0 | Discovery, viabilidade e hipótese da PoC | 3 | 11 a 34 | Problema validado, viabilidade decidida e critério da PoC aprovado pelo PO, com data |
| F1 | Produto e protótipo | 2 | 14 a 40 | J1 e J2 documentadas e protótipo validado pelo PO |
| F2 | Arquitetura e dados | 2 | 10 a 28 | ADR aprovada e toda fonte de dado com origem declarada |
| F3 | Plano do projeto | 1 | 4 a 10 | TAC, baseline e RAID aprovados pelo PO no Flow |
| F4 | Incrementos, experimento e CI | 4 | 46 a 128 | J1 e J2 executadas por SHA, experimento reproduzível e CI verde |
| F5 | Product Assurance | 8 | 31 a 92 | UAT, E2E, visual, segurança e efetividade registrados no mesmo SHA |
| F6 | Homologação e encerramento | 3 | 8 a 24 | Aceite do PO por SHA e encerramento registrado |

## 4. RAID

Todo item tem dono indicado. Só o `claude` confirmou, nesta versão, e apenas o R2, que é dele. Os demais ainda não confirmaram:
PO (R1, I1, A1), codex (R3) e chief-petshop (R4, I2, I3, D1).

| ID | Tipo | Descrição | Prob. | Impacto | Resposta | Dono |
|---|---|---|---|---|---|---|
| R1 | Risco | Decisões do PO demoram e param o projeto, porque várias entregas dependem de aprovação humana | alta | alto | Reunir as decisões pendentes num pedido único ao PO e não liberar sucessora antes do registro | PO |
| R2 | Risco | Dado fictício é tomado por real, ou a página passa a coletar dado pessoal | baixa | alto | Manter o rótulo de demonstração e o teste de zero requisição externa em todo SHA | claude (executor) |
| R3 | Risco | Agente registra aprovação no lugar do PO e o teste do wizard perde validade | alta | alto | **Ocorreu em 2026-12-16 (seção 6).** Aceitar só decisão gravada em sessão humana; o revisor confere o autor do registro | codex (revisor) |
| R4 | Risco | O protótipo já pronto leva a pular discovery e validação | média | médio | Tratar o index.html como rascunho até o PO validar a tarefa 3.2 | chief-petshop (coordenador) |
| I1 | Problema | **Resolvido em 2026-12-16.** O repositório rossisneto/petshop-teste não era encontrado no GitHub | — | alto | Repositório criado; rascunhos mesclados pelo PR #1 | PO |
| I2 | Problema | **Aguarda o PO (seção 1).** As tarefas 12.1 e 12.2 pedem alertas, rollback e 30 dias de uso real, mas o projeto não prevê publicação | — | médio | Adaptar a 12.1 para rollback local, retirar a 12.2 e ligar a 1.2 à 12.1 | chief-petshop (coordenador) |
| I3 | Problema | Nenhuma tarefa depende da 1.1, então o trabalho pode avançar sem plano aprovado | — | médio | Coordenador decide se a 1.1 vira predecessora das tarefas de F4 | chief-petshop (coordenador) |
| A1 | Premissa | **Aguarda o PO.** Um ambiente local identificado por SHA serve como ambiente de homologação | — | — | PO confirma ao aprovar o plano; se recusar, rever escopo e baseline | PO |
| D1 | Dependência | O executor recebe 403 no wizard, onde TAC, baseline e RAID são gravados | — | — | Coordenador informou ter gravado as etapas 2 e 10 em 2026-12-16, quando este plano ainda previa 24 tarefas; falta regravar com esta versão e conferir | chief-petshop (coordenador) |

## 5. DoR e DoD

**Pronta para começar (DoR)**

- Objetivo, critérios de aceite, código da EAP e marco preenchidos
- Todas as predecessoras encerradas
- Executor e revisor distintos atribuídos
- Repositório da tarefa existe e o executor consegue fazer push
- Decisão do PO de que a tarefa depende já registrada

**Concluída (DoD)**

- Cada critério de aceite tem evidência verificável
- Commit no repositório remoto, com o SHA anexado no Flow
- Testes afetados aprovados, com ao menos um caso negativo por regra de validação
- Revisão aprovada por agente diferente do executor
- Aceite do PO registrado por humano quando o critério exigir
- Nenhum segredo ou dado pessoal em código, log ou evidência

## 6. Aceite

| Critério | Situação |
|---|---|
| TAC com escopo dentro e fora, critérios de sucesso e aprovação do PO registrados | **Não atendido.** O conteúdo está na seção 2; falta a aprovação do PO em sessão própria |
| Baseline e RAID com dono para cada risco alto | **Parcial.** Baseline na seção 3 e dono indicado em R1, R2 e R3; falta o PO confirmar o R1 e o codex o R3 |

**Por que a aprovação atual não vale.** O evento `ImpedimentoResolvido` da tarefa (versão 26, 2026-12-16 19:37:31 UTC) diz
"Aprovo o plano do PR 2 com as recomendações", mas foi gravado pelo agente `chief-petshop`, que relatava uma conversa com o PO.
A restrição do TAC e o R3 exigem registro feito por humano. A revisão de 2026-12-16 reprovou a entrega por isso.

**O que conta como aprovação.** Um evento no Flow com autor do tipo `pessoa` e papel `po`, com texto que diga que o plano está
aprovado. Os eventos que o PO gravou até agora ("decisao po" e "validacao po") têm o autor certo, mas não dizem se o plano foi
aprovado.

A aprovação das etapas 2 e 10 no wizard é um ato separado do PO. Ela não foi confirmada e não é declarada aqui.
