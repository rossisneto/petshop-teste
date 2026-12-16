# Parecer de viabilidade: Petshop Teste

- Tarefa: `petshop-teste-2-2` (EAP 2.2, marco F0, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Recomendação do Flow sobre a avaliação decidida: **GO** (regra VIAB-GO)
- Decisão do PO: **GO**, registrada por `rossi` (pessoa, papel `po`) em **2026-12-16**

As seções 1 e 2 e `viabilidade-wizard.json` reproduzem o wizard do Flow na versão 68, lida em 2026-12-16, 20:19 UTC. As seções
3 a 5 são do executor e não fazem parte do que o PO decidiu.

## 1. Decisão do PO

| Campo | Valor |
|---|---|
| Decisão | **GO** |
| Decidido por | `rossi` (pessoa, papel `po`) |
| Data | 2026-12-16 |
| Justificativa registrada | "aprovacao de viabilidade pelo po" |
| Situação | Vigente; não está desatualizada nem expirada |

A etapa 4 (Viabilidade) também está aprovada por `rossi` (pessoa, `po`), na mesma data, com a nota "aprovado po".

**Como conferir:** `GET /api/projects/petshop-teste/wizard`, campos `viability.decisao` e `stages[]` (item com `n` = 4).

**Por que vale como decisão humana:** no código do Flow (`wizard_api.py`, funções `_viab_decision` e `_require_po_human`), só a
sessão humana do PO grava essa decisão; qualquer outro autor recebe 403. O wizard guarda a data, sem a hora.

## 2. Avaliação nas 7 dimensões

É a avaliação sobre a qual o PO decidiu. Textos copiados do wizard; responsável registrado: `chief-petshop`.

| Dimensão | Classificação | Justificativa | Evidência |
|---|---|---|---|
| Técnica | Alta | Página estática em HTML/CSS/JS, sem backend nem integrações; o time já domina o DNA Nexx, usa lib GSAP | Escopo do TAC: só front, preview local |
| Econômica | Alta | Sem custo novo: sem hospedagem, sem API paga, executado com recursos já existentes | Restrição do PO: sem gasto novo |
| Operacional | Alta | Nada vai para produção; o preview é servido localmente só para a UAT do PO | TAC fora de escopo: publicação |
| Comercial e estratégica | Média | Valor é interno: validar o wizard do Flow ponta a ponta antes de usá-lo em clientes reais | Objetivo do TAC |
| Dados | Alta | Somente dados fictícios rotulados como demonstração; nenhum dado real de cliente é coletado ou gravado | Fora de escopo: dados reais e gravação |
| Capacidade de execução | Alta | Uma página com duas jornadas cabe numa entrega curta de um agente de front | EAP prevista de poucos pacotes |
| Jurídica, segurança e conformidade | Alta | Sem coleta de dados pessoais, sem segredo, sem publicação; o formulário não envia nada | Piso do DNA para protótipo |

Nenhuma dimensão está em N/V e nenhuma tem condição. Por isso a regra do Flow (`wizard/viability.py`, `recomendar`) resulta em GO.

## 3. Diferenças da análise do executor

A versão anterior deste parecer (commit `08e4a9c`) foi escrita sem acesso ao wizard e recomendava GO_CONDICIONADO. **O PO
decidiu GO, sem condições, e é essa decisão que vale.** Não há registro de que o PO tenha considerado aquela versão.

| Dimensão | Executor | Wizard | Motivo da diferença |
|---|---|---|---|
| Econômica | N/V | Alta | O executor não conhecia a restrição "sem gasto novo", registrada no wizard |
| Operacional | Média | Alta | O executor pesou a espera por decisões do PO, que parou as tarefas 1.1 e 2.1 |
| Capacidade de execução | Média | Alta | A tarefa 1.1 estava reprovada; foi encerrada depois, em 2026-12-16 |
| Jurídica, segurança e conformidade | Média | Alta | Nenhuma das duas avaliações teve parecer jurídico |

As outras três classificações coincidem. Uma correção de fato: a justificativa técnica cita a biblioteca GSAP, mas o
`index.html` verificado na seção 5 não a usa. Isso não muda a classificação.

## 4. Pontos a acompanhar

São recomendações do executor, não condições da decisão.

| Antes era | Situação em 2026-12-16 |
|---|---|
| C1, teto de gasto | Resolvido: o wizard registra "sem gasto novo" |
| C2, versionar `index.html` e `e2e.py` | **Aberto.** Os arquivos não estão neste repositório. Recomendo versioná-los até a tarefa 3.2 |
| C3, corrigir o plano (1.1) | Resolvido: tarefa 1.1 encerrada |
| C4, sem publicação e sem dado real | Já é limite do escopo do TAC. Se mudar, a viabilidade precisa ser reavaliada |

## 5. Verificação do protótipo

- Executado em 2026-12-16, 19:50 UTC, com `python3 e2e.py <url local> <pasta>`: **11 de 11** verificações aprovadas.
- Cobre J1, J2, campos obrigatórios vazios, ausência de requisição externa e largura de 390 px.
- A busca no `index.html` não achou `fetch`, `XMLHttpRequest`, `sendBeacon`, cookie, armazenamento local nem URL externa.
- `index.html`: sha256 `c77beb49eccf2501a87f98b8fbc00c59009a663eaae0cf523400ae05c5e37d97`
- `e2e.py`: sha256 `24de23aae43aa45f6de592afbac35226ed7994228595e192706f3ab905c59825`

**Limites:** o teste mostra que a tela funciona, não que resolve o problema do tutor. Não é teste de segurança nem de
acessibilidade.

A verificação é da versão anterior deste parecer. Na revisão deste parecer, em 2026-12-16, os dois arquivos tinham os mesmos sha256; o teste
não foi executado de novo.

## 6. Aceite

| Critério | Situação |
|---|---|
| As 7 dimensões têm classificação, justificativa, evidência ou N/V com motivo | Atendido: seção 2 |
| Decisão GO, GO_CONDICIONADO, POC ou NO_GO registrada por PO humano com data | Atendido: seção 1 (GO, `rossi`, 2026-12-16) |
