# Plano do projeto: Petshop Teste

- Tarefa: `petshop-teste-1-1` (EAP 1.1, marco F3)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **RASCUNHO. Falta a aprovação formal do PO nas etapas 2 e 10 do wizard.**
- Atualizado em 2026-12-16 (UTC): o coordenador informou no Flow, às 16:38 UTC, que gravou as etapas 2 e 10. O executor não
  consegue conferir a gravação, porque a leitura do wizard responde 403 para o papel dele.

O conteúdo das seções 2 a 5 está em `plano-wizard.json`, no formato das etapas 2 e 10 do wizard. O JSON
é o texto enviado ao coordenador e não foi alterado; a situação atual de I1 e D1 está só neste arquivo.

## 1. O que o PO precisa decidir

1. Aprovar, ajustar ou recusar o TAC, a baseline e o RAID.
2. ~~Criar o repositório privado `rossisneto/petshop-teste`.~~ Resolvido em 2026-12-16 (I1).
3. Escolher o destino das tarefas 12.1 e 12.2, que pressupõem uso real (I2). **Recomendação:** adaptar a 12.1 para rollback
   local e retirar a 12.2, ligando o encerramento (1.2) à 12.1. A baseline passaria a 23 tarefas.
4. Confirmar que a homologação pode ser feita em ambiente local (A1).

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
- Entregas da EAP encerradas no Flow com evidência e revisão de outro agente: 24 de 24, ou o total da baseline que o PO aprovar

**Premissas**

- O petshop é fictício e não há operação nem cliente a atender
- O index.html local de 2026-12-16 é o ponto de partida do protótipo

**Restrições**

- Até 240 minutos e 100 chamadas de ferramenta por tarefa
- Executor e revisor são agentes distintos (claude e codex)
- Decisões do PO só valem quando registradas por humano

**Viabilidade:** N/V: depende da tarefa petshop-teste-2-2 e da decisão do PO.

**Reúso (RR-01):** Reaproveita o Flow como registro do projeto, o modelo de EAP poc do wizard e o index.html e o e2e.py já existentes. Nenhum serviço novo.

## 3. Baseline v1-proposta

- **Escopo:** 24 tarefas, as mesmas que estão hoje no Flow.
- **Esforço humano estimado pelo modelo `poc`:** 126 a 362 horas. É estimativa genérica do modelo, não medição.
- **Teto de orçamento dos agentes:** 5760 minutos (240 por tarefa). É limite, não previsão.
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
| F6 | Homologação e encerramento | 4 | Aceite do PO por SHA e encerramento registrado |

## 4. RAID

Os donos são propostos. Cada um precisa confirmar.

| ID | Tipo | Descrição | Prob. | Impacto | Resposta | Dono |
|---|---|---|---|---|---|---|
| R1 | Risco | Decisões do PO demoram e param o projeto, porque várias entregas dependem de aprovação humana | alta | alto | Reunir as decisões pendentes num pedido único ao PO e não liberar sucessora antes do registro | PO |
| R2 | Risco | Dado fictício é tomado por real, ou a página passa a coletar dado pessoal | baixa | alto | Manter o rótulo de demonstração e o teste de zero requisição externa em todo SHA | claude (executor) |
| R3 | Risco | Agente registra aprovação no lugar do PO e o teste do wizard perde validade | baixa | alto | Aceitar só decisão gravada em sessão humana; o revisor confere o autor do registro | codex (revisor) |
| R4 | Risco | O protótipo já pronto leva a pular discovery e validação | média | médio | Tratar o index.html como rascunho até o PO validar a tarefa 3.2 | chief-petshop (coordenador) |
| I1 | Problema | **Resolvido em 2026-12-16.** O repositório rossisneto/petshop-teste não era encontrado no GitHub | — | alto | Repositório criado; rascunhos mesclados pelo PR #1 | PO |
| I2 | Problema | As tarefas 12.1 e 12.2 pedem alertas, rollback e 30 dias de uso real, mas o projeto não prevê publicação | — | médio | PO escolhe entre retirar, adaptar ao ambiente local ou incluir publicação no escopo | PO |
| I3 | Problema | Nenhuma tarefa depende da 1.1, então o trabalho pode avançar sem plano aprovado | — | médio | Coordenador decide se a 1.1 vira predecessora das tarefas de F4 | chief-petshop (coordenador) |
| A1 | Premissa | Um ambiente local identificado por SHA serve como ambiente de homologação | — | — | PO confirma ao aprovar o TAC; se recusar, rever escopo e baseline | PO |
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
| TAC com escopo dentro e fora, critérios de sucesso e aprovação do PO registrados | **Pendente:** conteúdo redigido e gravação informada pelo coordenador; falta a aprovação do PO |
| Baseline e RAID com dono para cada risco alto | **Pendente:** todo item de impacto alto tem dono proposto e a gravação foi informada pelo coordenador; falta a aprovação do PO |

A aprovação deve ser feita pelo PO na própria sessão do wizard, nas etapas 2 e 10. Assinatura neste arquivo não substitui
esse registro.

O coordenador registrou no Flow a fala do PO "Arruma tudo ai" (2026-12-16, 13:35 BRT) e o aceite dos rascunhos como base do
teste. No mesmo registro, deixou a aprovação formal das etapas 1, 2 e 10 com o PO humano (R-03). Por isso ela não conta aqui
como aprovação do TAC, nem como resposta aos itens 3 e 4 da seção 1.
