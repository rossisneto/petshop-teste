# Protótipo navegável: Petshop Teste

- Tarefa: `petshop-teste-3-2` (EAP 3.2, marco F1, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Protótipo: [`prototipo/index.html`](../prototipo/index.html), página única, sem dependências, com dados fictícios

## 1. Validação do PO

| Item | Registro |
|---|---|
| Quem validou | `rossi` (pessoa, papel `po`) |
| Data | 2026-12-16 |
| Versão registrada | `index.html @ 5d533407d7a6e03199e5ac544409e5152d570c3f` (cópia em OCI `~/work/petshop-teste`) |
| Jornadas cobertas | J1 e J2 |
| Etapa 7 do wizard | Aprovada pelo mesmo PO, na mesma data |

**Como conferir:** `GET /api/projects/petshop-teste/wizard`, campos `plan.product.prototype` e `stages[]` (item com `n` = 7).
Cópia da versão 68 do wizard em [`prototipo-wizard.json`](prototipo-wizard.json).

**Antes do desenvolvimento:** em 2026-12-16 às 20:35 UTC, as tarefas de desenvolvimento 7.1 (J1) e 7.2 (J2) estavam em `proposta`
no Flow, ou seja, não iniciadas.

### Versão neste repositório

O `index.html` foi copiado de `~/work/petshop-teste`, a cópia citada no registro do PO, sem nenhuma alteração. O arquivo de
origem tem data de modificação 2026-12-16 12:52 UTC.

- sha256: `c77beb49eccf2501a87f98b8fbc00c59009a663eaae0cf523400ae05c5e37d97`

**Mudança posterior:** a tarefa 5.1 alterou textos de rótulo no `index.html`, então o arquivo atual não tem mais esse sha256. A versão
validada está no commit `4098532`. Detalhes em [`inventario-dados.md`](inventario-dados.md), seção 3.

**Limite desta conferência:** o commit `5d53340…` pertence a um repositório do Chief ao qual o executor não tem acesso. A ligação
entre ele e este arquivo vem do texto do registro, não de comparação de conteúdo. Para conferir, quem tem acesso roda
`git show 5d53340:<caminho>/index.html | sha256sum` e compara com o valor acima.

## 2. Cobertura das jornadas essenciais

| Passo | Resultado esperado | Evidência | Situação |
|---|---|---|---|
| J1.1 | Petshop, rótulo de demonstração e vitrine | [captura](../prototipo/evidencias/j1-1-inicio.png) | Coberto |
| J1.2 | Serviço com descrição e preço fictício por porte | [captura](../prototipo/evidencias/j1-2-servicos.png) | Coberto |
| J1.3 | Endereço, telefone, WhatsApp e horário | [captura](../prototipo/evidencias/j1-3-contato.png) | Coberto |
| J2.1 | Agendar abre o agendamento | [captura](../prototipo/evidencias/j2-1-agendar.png) | Coberto, como seção da mesma página (D1) |
| J2.2 | Só datas futuras e horários disponíveis | [captura](../prototipo/evidencias/j2-2-preenchido.png) | Coberto, com as ressalvas D2 e D4 |
| J2.3 | Resumo e confirmação simulada, sem envio | [captura](../prototipo/evidencias/j2-3-confirmacao.png) | Coberto |
| J2.A2 | Campo vazio mostra erro e não avança | [captura](../prototipo/evidencias/j2-a2-erro.png) | Coberto |

## 3. Testes

| Roteiro | O que cobre | Resultado em 2026-12-16 |
|---|---|---|
| `prototipo/e2e.py` (existente, sem alteração) | J1, J2 e parte dos RNF | 11 de 11 |
| `prototipo/e2e_jornadas.py` (novo) | Cada passo, 10 recusas, sábado, horário ocupado, fuso, teclado, 360 a 1440 px e ausência de envio | 29 de 29 |

```bash
python3 prototipo/e2e_jornadas.py prototipo/evidencias
```

Requer Python com Playwright e Chromium. Resultado detalhado em [`resultado.json`](../prototipo/evidencias/resultado.json).

**Não verificado:** contraste AA, leitor de tela, percurso completo só com Tab e conformidade visual com o DNA Nexx. São escopo da
tarefa 10.5. O repositório não tem CI; os testes rodaram só na máquina do executor.

## 4. Pontos para o desenvolvimento

O protótipo não foi corrigido aqui: qualquer mudança criaria uma versão que o PO não validou. D1 a D3 vêm de `jornadas.md` (PR #5);
D4 foi encontrado nesta tarefa. O registro do PO não comenta nenhum dos quatro.

| ID | O que acontece | Sugestão | Tarefa |
|---|---|---|---|
| D1 | O agendamento é uma seção da página, não uma tela separada | Manter | 7.2 |
| D2 | O domingo pode ser escolhido no campo de data, mas é recusado | Manter | 7.2 |
| D3 | Até 720 px não há atalho para Contato; é preciso rolar a página | Incluir atalho no celular | 7.1 |
| D4 | Com a página aberta na virada do dia, o limite de data não se atualiza e a data de hoje é aceita | Recalcular os limites ao validar | 7.2 |

## 5. Aceite

| Critério | Situação |
|---|---|
| Protótipo cobre todas as jornadas essenciais, passo a passo | Atendido: 6 de 6 passos de J1 e J2 (seção 2) |
| PO validou o protótipo antes do desenvolvimento, com data e versão | Atendido pelo registro do wizard (seção 1), com o limite de conferência do commit descrito ali |
