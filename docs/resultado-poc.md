# Relatório de resultado da PoC para decisão: Petshop Teste

- Tarefa: `petshop-teste-6-3` (EAP 6.3, marco F5, TAC-PETSHOP-TESTE)
- Data: 2026-12-17 (UTC)
- Autor: agente `claude` (executor)
- **Recomendação: GO**, com as limitações da seção 4. **Quem decide é o PO**; este relatório não registra decisão.

## 1. Critério aprovado (6.1) e regra de recomendação

Critério de [hipotese-poc.md](hipotese-poc.md), aprovado pelo PO em 2026-12-17 11:14:55 UTC (commit `f2ce66f`):
as cinco métricas atingem o limiar **no mesmo SHA**. A seção 3 daquele documento define a recomendação:
M1–M5 atingidas → GO; M1 e M2 atingidas com falha em M3/M4/M5 → POC adicional; falha em M1 ou M2 → NO_GO.

## 2. Resultado contra o limiar

Duas medições, ambas com árvore limpa, mesmo `index.html` (SHA-256 `c77beb49…5e37d97`) e **dados sintéticos**
(`dados_sinteticos: true`; relógio simulado 2026-12-16T15:00:00Z, fuso do navegador America/Sao_Paulo):

| Medição | SHA medido | Executada em (UTC) | Arquivo |
|---|---|---|---|
| A: oficial da 6.2 | `0d9f1ef4237c961558eaa6c4ced4f05948550cae` | 2026-12-17T14:46:49Z | [resultados/0d9f1ef….json](../experimento/resultados/0d9f1ef4237c961558eaa6c4ced4f05948550cae.json) |
| B: reprodução nesta tarefa, `main` após merge do PR #12 | `cb71879005fa39ca11b188ee5b0138573f289671` | 2026-12-17T23:58:30Z | [resultados/cb71879….json](../experimento/resultados/cb71879005fa39ca11b188ee5b0138573f289671.json) |

| ID | Métrica | Limiar | A (0d9f1ef) | B (cb71879) | Situação |
|---|---|---|---|---|---|
| M1 | Execuções de cenário aprovadas (11 × 3 larguras × 3 repetições) | 99 de 99 | 99/99 | 99/99 | Atingida |
| M2 | Requisições para fora da página | 0 | 0 | 0 | Atingida |
| M3 | Jornadas só com teclado em 1440 px | 2 de 2 | 2/2 | 2/2 | Atingida |
| M4 | Textos abaixo de contraste AA nas 3 larguras | 0 | 0 (controle negativo reprovado) | 0 (controle negativo reprovado) | Atingida |
| M5 | Telas com dado fictício sem rótulo | 0 | 0 | 0 | Atingida |

- **Mesmo SHA:** sim, nas duas medições as cinco métricas foram atingidas juntas; `todas_atingidas: true`, `erros_js: []`, saída 0.
- **Timebox:** 6.2 iniciada em 2026-12-17T14:42:21Z (evento `TarefaIniciada`); prazo de 48 h vai até 2026-12-19T14:42:21Z.
  A medição A ocorreu 4 min 28 s após o início, dentro do prazo. Nenhuma falha foi apagada por repetição.
- **Reprodutibilidade:** a diferença entre `0d9f1ef` e `cb71879` é só o workflow de CI (runner próprio) e o JSON do
  resultado; protótipo e script são idênticos. A medição B confirma que o comando único reproduz o resultado a partir do SHA.
- **Revisão:** a entrega da 6.2 foi aprovada pelo revisor `codex` sem achados (sha `624d314`, CI verde no runner próprio).

**Aplicando a regra da seção 1: M1–M5 atingidas → recomendação GO.**

## 3. O que o GO significa

GO aqui quer dizer: a solução técnica do ADR-1 (página estática única, sem backend) **funciona** para J1 e J2 dentro dos
limites medidos, e o projeto pode seguir para as fases seguintes do plano com ela. Não quer dizer que o produto tem valor
para tutores (ver 4.1).

## 4. Limitações declaradas

1. **Não mede valor.** As hipóteses de valor H1 e H2 e o tempo de agendamento H3 do discovery exigem pessoas reais e
   ficaram fora da PoC por desenho (hipotese-poc.md, seção 5). O teste com 5 tutores sugerido no discovery continua em aberto.
2. **Dados sintéticos.** Petshop, preços, endereço, telefones, nome de pet e ocupação de horários são fictícios. Nenhum
   dado real foi usado, e o resultado não diz nada sobre conteúdo real de um petshop.
3. **Um navegador.** Só Chromium (Playwright 1.x) em Linux. Safari/iOS e Firefox não foram medidos; larguras de celular
   foram simuladas por viewport, não em aparelho físico.
4. **Relógio fixo.** Uma única data/hora simulada (2026-12-16T15:00:00Z, America/Sao_Paulo). Virada de dia, horário de
   verão e outros fusos não foram exercitados pelas métricas.
5. **M3 com um atalho.** No J2 por teclado a data é preenchida via API no campo nativo que está com foco de teclado
   (experimento/README.md). A navegação até o campo e o restante da jornada foram só teclado, mas a digitação no seletor
   nativo de data não foi exercitada.
6. **M4 é automático.** Contraste calculado contra o fundo opaco efetivo; não substitui auditoria de acessibilidade
   manual nem leitor de tela, que não estavam no critério.
7. **"Contato" em até 720 px.** O link do menu fica oculto nessas larguras; J1.A1 chega ao contato rolando a página.
   Passou em M1, mas é um ponto de usabilidade a observar no teste com tutores.
8. **Sem envio de dados.** A página não envia o agendamento a lugar nenhum (é parte da hipótese). Um produto real precisará
   de um canal (ex.: WhatsApp/telefone) que esta PoC não validou.

## 5. Opções para o PO

| Opção | Quando escolher | Consequência |
|---|---|---|
| **GO (recomendada)** | Aceita as limitações da seção 4 como riscos das fases seguintes | Segue o plano com a solução do ADR-1 |
| POC adicional | Quer, antes de seguir, cobrir algum item da seção 4 (ex.: Safari/iOS, teste com 5 tutores) | Novo timebox e critério a aprovar, como na 6.1 |
| NO_GO | Entende que a solução não serve apesar das métricas | Volta à decisão de arquitetura |

## 6. Aceite

| Critério | Situação |
|---|---|
| Resultado comparado ao limiar do critério de sucesso, com limitações declaradas | Atendido: seção 2 (M1–M5 contra o limiar, em dois SHAs) e seção 4 |
| Recomendação GO, POC adicional ou NO_GO entregue ao PO, que decide | Recomendação **GO** entregue (seções 2 e 5). **A decisão é do PO** e depende de ato dele no Nexx.Flow; não foi registrada por agente |
