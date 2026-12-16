# Plano do projeto: Petshop Teste

- Tarefa: `petshop-teste-1-1` (EAP 1.1, marco F3)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **plano aprovado pelo PO em 2026-12-16, conforme registro do coordenador no Flow (seção 6).**
- O coordenador informou no Flow, às 16:38 UTC, que gravou as etapas 2 e 10 do wizard. O executor não consegue conferir a
  gravação, porque a leitura do wizard responde 403 para o papel dele.

O conteúdo das seções 2 a 5 está em `plano-wizard.json`, no formato das etapas 2 e 10 do wizard. O JSON
é o texto enviado ao coordenador antes da aprovação e não foi alterado. Depois da aprovação, este arquivo difere dele em:
versão e total da baseline (23 tarefas), teto dos agentes, marco F6, critério de sucesso das entregas e situação de I1, I2,
A1 e D1.

## 1. O que o PO decidiu

Decisões de 2026-12-16, com a origem descrita na seção 6:

1. TAC, baseline e RAID aprovados.
2. Tarefa 12.1 adaptada para rollback em ambiente local; tarefa 12.2 retirada, com o encerramento (1.2) ligado à 12.1 (I2).
3. Homologação em ambiente local aceita (A1).

**Falta aplicar no Flow (coordenador):** em 2026-12-16, 19:45 UTC, o Flow ainda tinha 24 tarefas, com a 12.2 ativa e a 1.2
dependendo dela. Este arquivo registra a decisão, mas não altera as tarefas.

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

## 3. Baseline v1 (aprovada)

- **Escopo:** 23 tarefas: as 24 criadas no Flow, menos a 12.2.
- **Esforço humano estimado pelo modelo `poc`:** 126 a 362 horas para as 24 tarefas originais, não recalculado sem a
  12.2. É estimativa genérica do modelo, não medição.
- **Teto de orçamento dos agentes:** 5520 minutos (23 tarefas de 240). É limite, não previsão.
- **Prazo:** sem datas fixadas.
- **Custo em dinheiro:** N/V, nenhum valor foi informado.

| Marco | Entrega | Tarefas | Critério de saída |
|---|---|---|---|
| F0 | Discovery, viabilidade e hipótese da PoC | 3 | Problema validado, viabilidade decidida e critério da PoC aprovado pelo PO, com data |
| F1 | Produto e protótipo | 2 | J1 e J2 documentadas e protótipo validado pelo PO |
| F2 | Arquitetura e dados | 2 | ADR aprovada e toda fonte de dado com origem declarada |
| F3 | Plano do projeto | 1 | TAC, baseline e RAID aprovados pelo PO no Flow |
| F4 | Incrementos, experimento e CI | 4 | J1 e J2 executadas por SHA, experimento reproduzível e CI verde |
| F5 | Product Assurance | 8 | UAT, E2E, visual, segurança e efetividade registrados no mesmo SHA |
| F6 | Homologação e encerramento | 3 | Aceite do PO por SHA e encerramento registrado |

## 4. RAID

Os donos são propostos. Cada um precisa confirmar.

| ID | Tipo | Descrição | Prob. | Impacto | Resposta | Dono |
|---|---|---|---|---|---|---|
| R1 | Risco | Decisões do PO demoram e param o projeto, porque várias entregas dependem de aprovação humana | alta | alto | Reunir as decisões pendentes num pedido único ao PO e não liberar sucessora antes do registro | PO |
| R2 | Risco | Dado fictício é tomado por real, ou a página passa a coletar dado pessoal | baixa | alto | Manter o rótulo de demonstração e o teste de zero requisição externa em todo SHA | claude (executor) |
| R3 | Risco | Agente registra aprovação no lugar do PO e o teste do wizard perde validade | baixa | alto | Aceitar só decisão gravada em sessão humana; o revisor confere o autor do registro | codex (revisor) |
| R4 | Risco | O protótipo já pronto leva a pular discovery e validação | média | médio | Tratar o index.html como rascunho até o PO validar a tarefa 3.2 | chief-petshop (coordenador) |
| I1 | Problema | **Resolvido em 2026-12-16.** O repositório rossisneto/petshop-teste não era encontrado no GitHub | — | alto | Repositório criado; rascunhos mesclados pelo PR #1 | PO |
| I2 | Problema | **Decidido em 2026-12-16, falta aplicar no Flow.** As tarefas 12.1 e 12.2 pedem alertas, rollback e 30 dias de uso real, mas o projeto não prevê publicação | — | médio | Adaptar a 12.1 para rollback local, retirar a 12.2 e ligar a 1.2 à 12.1 | chief-petshop (coordenador) |
| I3 | Problema | Nenhuma tarefa depende da 1.1, então o trabalho pode avançar sem plano aprovado | — | médio | Coordenador decide se a 1.1 vira predecessora das tarefas de F4 | chief-petshop (coordenador) |
| A1 | Premissa | **Confirmada em 2026-12-16.** Um ambiente local identificado por SHA serve como ambiente de homologação | — | — | Aceita pelo PO junto com o plano | PO |
| D1 | Dependência | O executor recebe 403 no wizard, onde TAC, baseline e RAID são gravados | — | — | Gravação das etapas 2 e 10 informada pelo coordenador em 2026-12-16; falta conferência por quem lê o wizard | chief-petshop (coordenador) |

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
| TAC com escopo dentro e fora, critérios de sucesso e aprovação do PO registrados | Atendido por registro do coordenador: conteúdo na seção 2, aprovação no evento abaixo |
| Baseline e RAID com dono para cada risco alto | Atendido: seções 3 e 4; R1, R2 e R3 (impacto alto) e I1 têm dono |

**Registro da aprovação.** Evento `ImpedimentoResolvido` da tarefa no Flow (versão 26, 2026-12-16 19:37:31 UTC), com o texto:

> Aprovo o plano do PR 2 com as recomendações. (Decisão do PO Rossi no chat com o Chief em 2026-12-16 às 15:18 BRT;
> registrado pelo Chief.)

O pedido respondido (versão 23) dizia que a aprovação vale para TAC, baseline e RAID, adapta a 12.1, retira a 12.2 e aceita a
homologação local.

**Limites deste registro, para o revisor avaliar:**

- Quem gravou o evento foi o coordenador `chief-petshop`, um agente, relatando a decisão do PO. O executor não viu o chat.
- O R3 e a restrição "Decisões do PO só valem quando registradas por humano" pedem registro em sessão humana. Este não é.
  Se o revisor exigir esse registro, falta o PO confirmar a aprovação com a própria conta.
- A aprovação formal das etapas 2 e 10 no wizard é um ato separado, do PO humano, e não é declarada aqui.

Os textos anteriores ("Arruma tudo ai", "decisao po" e "validacao po") não diziam se o plano estava aprovado e não contam como
aprovação.
