# Parecer de viabilidade: Petshop Teste

- Tarefa: `petshop-teste-2-2` (EAP 2.2, marco F0, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Recomendação: **GO_CONDICIONADO**
- Decisão do PO: **PENDENTE** (seção 5). Recomendação não é decisão.

O mesmo conteúdo está em `viabilidade-wizard.json`, no formato da etapa 4 do wizard, com status `rascunho`.

## 1. Avaliação

| Dimensão | Classificação | Justificativa | Evidência |
|---|---|---|---|
| Técnica | Alta | Página única em HTML e JavaScript, sem backend nem integração. O protótipo já executa J1 e J2 nos casos verificados. | Seção 4 |
| Econômica | **N/V** | Motivo: nenhum custo, teto em dinheiro ou retorno esperado foi informado. Há só limites de esforço: 5520 minutos de agentes e 126 a 362 horas humanas estimadas pelo modelo. | [Plano][p], seção 3 |
| Operacional | Média | Sem loja, cliente ou publicação, não há operação a sustentar. O ponto fraco é a espera por decisões do PO, que já parou as tarefas 1.1 e 2.1. | [Plano][p], seções 2 e 4 (R1); eventos de impedimento das duas tarefas no Flow |
| Comercial e estratégica | Média | O valor é interno: testar o wizard do Flow. O valor para tutores tem só apoio indireto de pesquisas de terceiros, e o ganho para a loja não foi verificado. | [Discovery][d], seções 3 e 4; [plano][p], seção 2 |
| Dados | Alta | Todos os dados são fictícios e rotulados na tela. Nada é gravado, e o teste não registrou requisição externa. | Seção 4 |
| Capacidade de execução | Média | Há executor e revisor distintos, e a tarefa 2.1 foi concluída e aprovada. A tarefa 1.1 foi reprovada em 2026-12-16 e o plano ainda precisa de correção. | Flow: 2.1 encerrada; 1.1 reprovada (evento v31) |
| Jurídica, segurança e conformidade | Média | O protótipo não coleta, envia nem guarda dado pessoal e não será publicado. É leitura técnica do executor; não houve parecer jurídico. | Seção 4; [plano][p], seção 2 (fora do escopo) |

O plano citado é a versão reprovada na revisão. Os achados tratam da aprovação do PO e do registro no Flow. Se a correção
mudar escopo ou orçamento, este parecer precisa ser revisto.

[p]: https://github.com/rossisneto/petshop-teste/blob/7dbf0c99dc563aed92a7e1abbf38a0c964a1e9e6/docs/plano.md
[d]: https://github.com/rossisneto/petshop-teste/blob/4717d616c4b84fd164178257ad6969d88ce56e27/docs/discovery.md

## 2. Recomendação

**GO_CONDICIONADO.** Nenhuma dimensão é inviável e nenhuma das críticas (técnica, dados e jurídica) está em N/V. A
econômica está em N/V e, pela regra do Flow (`wizard/viability.py`, `recomendar`), só permite seguir com condição, dono e prazo.

| # | Condição | Dono proposto | Prazo proposto |
|---|---|---|---|
| C1 | Informar um teto de gasto ou declarar que não haverá gasto além da estrutura existente | PO | 2026-12-23 |
| C2 | Versionar `index.html` e `e2e.py` no repositório; hoje existem só na VPS, então nenhum SHA reproduz o resultado | claude (executor) | 2026-12-23 |
| C3 | Corrigir o plano (1.1) e obter a aprovação da revisão antes de iniciar as tarefas do marco F4 | chief-petshop (coordenador) | 2026-12-23 |
| C4 | Manter sem publicação e sem dado real; se isso mudar, refazer este parecer antes | PO | 2026-12-23 para confirmar; vale durante todo o projeto |

Donos e prazos são proposta do autor e dependem de confirmação.

## 3. O que cada decisão significa

| Decisão | Efeito |
|---|---|
| GO | Segue sem condições. Contraria a regra do Flow enquanto a econômica estiver em N/V |
| **GO_CONDICIONADO** (recomendada) | Segue para a tarefa 6.1, com C1 a C4 |
| POC | Autoriza só o experimento (6.1 a 6.3) e exige nova decisão depois dele. Hipótese, prazo e critério de sucesso teriam de ser definidos |
| NO_GO | Encerra o projeto |

GO_CONDICIONADO não dispensa o experimento: ele já está na EAP (6.1 a 6.3), e a 6.3 traz nova decisão do PO.

## 4. Verificação do protótipo

- Executado em 2026-12-16, 19:50 UTC, com `python3 e2e.py <url local> <pasta>`: **11 de 11** verificações aprovadas.
- Cobre J1, J2, campos obrigatórios vazios, ausência de requisição externa e largura de 390 px.
- A busca no `index.html` não achou `fetch`, `XMLHttpRequest`, `sendBeacon`, cookie, armazenamento local nem URL externa.
- `index.html`: sha256 `c77beb49eccf2501a87f98b8fbc00c59009a663eaae0cf523400ae05c5e37d97`
- `e2e.py`: sha256 `24de23aae43aa45f6de592afbac35226ed7994228595e192706f3ab905c59825`

**Limites:** o teste mostra que a tela funciona, não que resolve o problema do tutor. Não é teste de segurança nem de
acessibilidade.

## 5. Decisão do PO

| Campo | Valor |
|---|---|
| Decisão | PENDENTE |
| Decidido por | PENDENTE |
| Data | PENDENTE |
| Justificativa (mínimo de 20 caracteres) | PENDENTE |

O registro precisa ser feito pelo PO **com a própria conta**, no wizard (etapa 4) ou no desbloqueio da tarefa no Flow. Em
2026-12-16, a revisão da tarefa 1.1 recusou uma aprovação do PO gravada por agente.

## 6. Aceite

| Critério | Situação |
|---|---|
| As 7 dimensões têm classificação, justificativa, evidência ou N/V com motivo | Atendido: seção 1 (6 classificadas, 1 N/V com motivo) |
| Decisão registrada por PO humano com data | **Pendente**: seção 5 |
