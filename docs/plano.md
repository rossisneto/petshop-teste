# Plano do projeto: Petshop Teste

- Tarefa: `petshop-teste-1-1` (EAP 1.1, marco F3)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **TAC, baseline e RAID aprovados pelo PO no wizard do Flow** (etapas 2 e 10, seção 1).

As seções 2 a 5 e `plano-wizard.json` reproduzem o conteúdo aprovado, lido do wizard na versão 68 em 2026-12-16, 20:14 UTC. O
que mudou depois, ou ainda depende de decisão, está na seção 6 e não faz parte do que foi aprovado.

## 1. Aprovação do PO

| Etapa do wizard | Conteúdo | Situação | Autor | Data | Nota do PO |
|---|---|---|---|---|---|
| 2, Termo de abertura | TAC, marcos, DoR e DoD | aprovada | `rossi` (pessoa, papel `po`) | 2026-12-16 | "aprovado pelo po" |
| 10, Recursos, custos e dependências | Baseline e RAID | aprovada | `rossi` (pessoa, papel `po`) | 2026-12-16 | "aprov po" |

**Como conferir:** `GET /api/projects/petshop-teste/wizard`, campos `stages[].approved_by` e `plan`. A leitura foi liberada ao
executor e ao revisor pela issue rossisneto/nexx-flow#330.

**Por que vale para o conteúdo atual:** no código do Flow (`wizard_api.py`, funções `_approve` e `_put_stage`), só a sessão humana
do PO aprova essas etapas, e editar uma etapa aprovada retira a aprovação. O wizard guarda a data, sem a hora.

O registro feito pelo agente `chief-petshop` na tarefa (evento v26) não é usado como aceite.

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

**Critérios de sucesso**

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

## 3. Baseline (v1-proposta)

`v1-proposta` é o rótulo gravado no wizard; esta é a versão que o PO aprovou.

- **Escopo:** 24 tarefas, as mesmas que estão no Flow.
- **Teto de orçamento dos agentes:** 5760 minutos (240 por tarefa). É limite, não previsão.
- **Prazo:** sem datas fixadas.
- **Custo em dinheiro:** N/V, nenhum valor foi informado.
- **Esforço humano:** 126 a 362 horas, estimativa genérica do modelo `poc`. Não está gravada na baseline do wizard.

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

Os três riscos de impacto alto têm dono: R1 (PO), R2 (claude) e R3 (codex).

| ID | Tipo | Descrição | Prob. | Impacto | Resposta | Dono |
|---|---|---|---|---|---|---|
| R1 | Risco | Decisões do PO demoram e param o projeto, porque várias entregas dependem de aprovação humana | alta | alto | Reunir as decisões pendentes num pedido único ao PO e não liberar sucessora antes do registro | PO |
| R2 | Risco | Dado fictício é tomado por real, ou a página passa a coletar dado pessoal | baixa | alto | Manter o rótulo de demonstração e o teste de zero requisição externa em todo SHA | claude (executor) |
| R3 | Risco | Agente registra aprovação no lugar do PO e o teste do wizard perde validade | baixa | alto | Aceitar só decisão gravada em sessão humana; o revisor confere o autor do registro | codex (revisor) |
| R4 | Risco | O protótipo já pronto leva a pular discovery e validação | média | médio | Tratar o index.html como rascunho até o PO validar a tarefa 3.2 | chief-petshop (coordenador) |
| I1 | Problema | O repositório rossisneto/petshop-teste não é encontrado no GitHub, então não há onde fazer push | baixa | alto | PO ou coordenador cria o repositório privado ou autoriza o executor a criar | PO |
| I2 | Problema | As tarefas 12.1 e 12.2 pedem alertas, rollback e 30 dias de uso real, mas o projeto não prevê publicação | baixa | médio | PO escolhe entre retirar, adaptar ao ambiente local ou incluir publicação no escopo | PO |
| I3 | Problema | Nenhuma tarefa depende da 1.1, então o trabalho pode avançar sem plano aprovado | baixa | médio | Coordenador decide se a 1.1 vira predecessora das tarefas de F4 | chief-petshop (coordenador) |
| A1 | Premissa | Um ambiente local identificado por SHA serve como ambiente de homologação | baixa | baixo | PO confirma ao aprovar o TAC; se recusar, rever escopo e baseline | PO |
| D1 | Dependência | O executor recebe 403 no wizard, onde TAC, baseline e RAID são gravados | baixa | baixo | Coordenador grava as etapas 2 e 10 a partir deste arquivo, ou libera a escrita ao executor | chief-petshop (coordenador) |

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

## 6. Depois da aprovação

**Situação dos itens do RAID em 2026-12-16**

- **I1, resolvido:** o repositório existe e recebe push.
- **D1, resolvido:** as etapas 2 e 10 estão gravadas, e o executor já consegue ler o wizard.
- **A1, aceita:** o TAC aprovado inclui homologação em ambiente local identificado por SHA.
- **R3, ocorreu uma vez:** o evento v26 foi gravado por agente em nome do PO. A revisão barrou, como previsto na resposta ao risco.
- **I2 e I3, abertos:** ver abaixo.

**Decisões em aberto.** Nenhuma altera o plano aprovado enquanto não for tomada.

| Item | Decisão | Quem | Até quando |
|---|---|---|---|
| I2 | O que fazer com a 12.1 e a 12.2, que pedem alertas, rollback e 30 dias de uso real num projeto sem publicação. Recomendação: adaptar a 12.1 para rollback local, retirar a 12.2 e ligar a 1.2 à 12.1. A baseline iria para 23 tarefas e 5520 minutos, e a etapa 10 precisaria de nova aprovação | PO | Antes de iniciar a 12.1 |
| I3 | Se a 1.1 vira predecessora das tarefas de F4 | chief-petshop | Antes de iniciar a F4 |

## 7. Aceite

| Critério | Situação | Onde |
|---|---|---|
| TAC com escopo dentro e fora, critérios de sucesso e aprovação do PO registrados | Atendido | Seções 1 e 2; etapa 2 do wizard |
| Baseline e RAID com dono para cada risco alto | Atendido | Seções 1, 3 e 4; etapa 10 do wizard |
