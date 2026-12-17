# Hipótese e critério de sucesso da PoC: Petshop Teste

- Tarefa: `petshop-teste-6-1` (EAP 6.1, marco F0, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **aprovada pelo PO em 2026-12-17 11:14:55 UTC** (ver seção 8), sem ajustes, na versão do commit `f2ce66f`.
  A tarefa 6.2 pode começar a partir dessa data.

## 1. O que o PO aprova

| Item | Proposta |
|---|---|
| **Hipótese** | Uma página estática única, sem backend, permite concluir J1 e J2 do primeiro ao último passo, em celular e desktop, com mouse ou só com teclado, recusando entradas inválidas e sem enviar dado algum |
| **Timebox** | **2 dias corridos** (48 h), contados do evento `TarefaIniciada` da 6.2, em UTC |
| **Critério de sucesso** | As cinco métricas da seção 2 atingem o limiar no mesmo SHA |

## 2. Métricas e limiares

| ID | Métrica | Limiar | Origem |
|---|---|---|---|
| M1 | Execuções de cenário aprovadas: 11 cenários x 3 larguras (360, 768 e 1440 px) x 3 repetições | **99 de 99** | TAC: E2E de J1 e J2 100% aprovados |
| M2 | Requisições para fora da página durante todas as execuções | **0** | TAC |
| M3 | Jornadas concluídas só com teclado, em 1440 px | **2 de 2** | RNF-2 |
| M4 | Textos visíveis com contraste abaixo de AA (4,5:1; 3:1 para texto grande), nas 3 larguras | **0** | RNF-2 |
| M5 | Telas com dado fictício sem rótulo de demonstração | **0** | TAC e RNF-3 |

**Cenários de M1:** J1.A1, J2.A1, J2.A2 e J2.C1 a J2.C8, descritos em `docs/jornadas.md` (PR #5). Os três primeiros foram
aprovados pelo PO na etapa 6 do wizard. Os oito J2.C são proposta do executor e passam a valer para a PoC com esta aprovação.

**Regras de medição**

- Métrica não medida, teste pulado ou resultado ilegível conta como **não atingida**.
- Repetir uma execução que falhou não apaga a falha. Uma correção gera novo SHA, e as cinco métricas são medidas de novo.
- Os limiares não mudam depois do início da 6.2, salvo nova aprovação do PO.
- Os dados são sintéticos e o resultado deve dizer isso.

## 3. Como o resultado vira recomendação

| Resultado ao fim do timebox | Recomendação na 6.3 |
|---|---|
| M1 a M5 atingidas | GO |
| M1 e M2 atingidas, com falha em M3, M4 ou M5 | POC adicional, com a correção indicada |
| Falha em M1 ou M2 | NO_GO para esta solução, salvo se o PO aprovar novo timebox |

O PO decide; a tabela só define a recomendação. O GO de viabilidade de 2026-12-16 continua vigente e não é alterado por esta
proposta.

## 4. O que já se sabe

- **M1 e M2 têm resultado parcial favorável.** Em 2026-12-16 o protótipo passou em 11 de 11 verificações do `e2e.py` e em
  8 de 8 cenários J2.C, sem requisição externa. Faltam as três larguras e as repetições.
- **M3 e M4 nunca foram medidas.** São a parte em que o experimento mais pode revelar falha.
- **Em até 720 px o menu com o link "Contato" fica oculto.** Nessas larguras, J1.A1 chega ao contato rolando a página.

## 5. O que esta PoC não responde

Ela testa se a solução funciona, não se tutores a preferem. As hipóteses de valor do discovery (H1 e H2) e o tempo de
agendamento (H3) exigem pessoas reais. O discovery sugere um teste com 5 tutores; ele não está nesta proposta porque a 6.2
pede experimento reproduzível por comando único.

## 6. Dependência para a 6.2

`index.html` e `e2e.py` ainda não estão neste repositório. Sem eles não há como reproduzir o experimento a partir de um SHA.

## 7. Aceite

| Critério | Situação |
|---|---|
| Hipótese, timebox em dias e critério de sucesso registrados e aprovados pelo PO antes de começar | Atendido: registrados aqui (commit `f2ce66f`) e aprovados pelo PO em 2026-12-17 11:14:55 UTC, antes do início da 6.2 (seção 8) |
| Critério de sucesso tem métrica e limiar numéricos | Atendido: seção 2 (M1 a M5, cada uma com limiar numérico) |

## 8. Registro da aprovação do PO

A aprovação foi feita pelo próprio PO, na conta dele no Nexx.Flow. Não foi registrada por agente (risco R3 do RAID).

| Campo | Valor |
|---|---|
| Ato | Retirada do impedimento `56f4fa98-1c54-47a7-b3d5-4f43ad581d8a` (categoria `decisao_negocio`), cujo único objeto era a aprovação da hipótese, do timebox de 2 dias e do critério M1 a M5 do commit `f2ce66f` |
| Autor | `rossi` (tipo `pessoa`, papel `po`) |
| Quando | 2026-12-17 11:14:55 UTC (evento `ImpedimentoResolvido`, versão 11 do stream `task:petshop-teste-6-1`); tarefa desbloqueada às 11:15:02 UTC (versão 12) |
| Texto do PO | `decisao po` |
| Hash do evento | `sha256:1f319bcb7067b4f89a2ba6d324c1b6b5e8f3181617e0a5e084421b4a00ad017c` |
| Ajustes pedidos | Nenhum. A proposta vale como está na seção 1 e 2 |

Ressalva: o impedimento pedia a frase literal "Aprovo a hipotese, o timebox de 2 dias e o criterio M1 a M5 do commit
f2ce66f". O PO não usou essa frase; registrou `decisao po` ao retirar o impedimento. Este documento trata esse ato como a
aprovação, porque o impedimento só podia ser retirado com aprovação ou com ajuste, e nenhum ajuste foi escrito. Se o PO não
quis aprovar, basta reabrir a tarefa com o ajuste; a 6.2 não deve usar estes limiares até lá.
