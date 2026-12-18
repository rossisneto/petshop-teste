# Origem dos dados exibidos por tela

- Tarefa: `petshop-teste-10-4` (EAP 10.4, marco F5)
- Data: 2026-12-18 (UTC). Autor: agente `claude` (executor)
- **SHA verificado:** `364b306ed1d5508f2303ed8901a5b050ed727add`, com `index.html` de sha256 `05a62d0e5b97832c389a8d92c6874b0685c363b2527de4d689b609ae6ff27efd`
- Evidência: [`resultado-origem.json`](../prototipo/evidencias/origem-10-4/resultado-origem.json), **56 de 56**

**Resultado:** nenhuma tela das jornadas J1 e J2 usa dado real de petshop. Todo dado de negócio é sintético e tem rótulo
visível. Os únicos dados reais são o que a pessoa digita e o relógio do navegador. Nenhum dos dois é enviado nem gravado.
O único valor desconhecido (tempo para agendar) aparece como **N/V**.

## 1. Autorizações (registradas pelo PO `rossi` em 2026-12-16, wizard v68)

- **A1:** viabilidade GO: "Somente dados fictícios rotulados como demonstração".
- **A2:** RF-3 e RF-4: dados do formulário usados na tela, "sem enviar nem gravar dados".

O PO não autorizou nenhum dado real de petshop (preço, endereço, agenda). Por isso nenhum aparece.

## 2. Origem por tela

| Tela | Dado exibido | Origem | Autorização | Rótulo visível |
|---|---|---|---|---|
| Aviso global (todas) | Aviso de demonstração | — | A1 | "Demonstração. Petshop fictício: nomes, serviços, preços, horários, endereço e telefones são exemplos. Nenhum dado é enviado ou gravado." |
| Início (J1.1) | Nome e chamada do petshop | Sintética (texto fixo) | A1 | Aviso global |
| Início (J1.1) | Tempo para agendar | **N/V** (hipótese H3, nunca medida) | — | "Tempo para agendar: N/V não medido" |
| Serviços (J1.2) | Serviços, descrições, portes e preços (BRL) | Sintética (`SERVICOS`, `PORTES`) | A1 | "serviços e valores fictícios" |
| Agendamento (J2.1/J2.2) | Opções de serviço e porte, preço "a partir de" | Sintética | A1 | "serviços, preços e horários fictícios" |
| Agendamento (J2.2) | Grade de horários e ocupação | Sintética (`HORAS`, `ocupados()`) | A1 | "Horários e ocupação simulados: não são a agenda de uma loja real." |
| Agendamento (J2.2) | Nome do pet, escolhas, data | **Real** (digitado, só na memória da página) | A2 | Não precisa de rótulo de simulação: o formulário avisa que nada é enviado |
| Agendamento (J2.2) | Janela de datas (amanhã a +60 dias) | **Real** (relógio e fuso do navegador, dia local) | A2 | — |
| Resumo (J2.2) | Escolhas e total | Real (escolhas) + sintética (total) | A1, A2 | "Valores fictícios" |
| Confirmação (J2.3) | Resumo do pedido | Real (escolhas) + sintética (serviço, valor, horário) | A1, A2 | "Agendamento simulado", "serviço, valor e horário fictícios; nenhum dado foi enviado ou gravado" |
| Contato (J1.3) | Endereço, telefone, WhatsApp, horário | Sintética (texto fixo) | A1 | "Dados de exemplo. fictício" |

## 3. Valor desconhecido e falha fechada

| Situação | O que a tela mostra | Verificado |
|---|---|---|
| "Menos de um minuto" (H3 não medida) | Substituído por "Tempo para agendar: N/V não medido" | Sim, e o texto antigo é proibido no teste |
| Total sem serviço ou porte escolhido | "—" (ainda não há escolha), nunca R$ 0,00 | Sim |
| Placeholder "Ex.: Paçoca" | Só placeholder: o campo abre vazio e o resumo mostra "—" | Sim |
| Catálogo `null`, preço zero ou preço ausente | Alerta "Serviços indisponíveis", nenhum preço, confirmar desabilitado; envio forçado não confirma | Sim, 3 casos negativos |
| Qualquer tela | Sem "R$ 0,00", "NaN", "null", "undefined", "Invalid Date" | Sim, em 360 e 1440 px |

## 4. O que mudou na página

Os rótulos do inventário (tarefa 5.1, branch `docs/5-1-inventario-dados`, sem merge no `main`) foram reaplicados sobre o
`main` atual, e "em menos de um minuto" virou N/V. Mudaram só textos e dois `id`. Regras e preços continuam iguais.

## 5. Verificação

| Comando | Resultado no SHA acima |
|---|---|
| `python3 prototipo/e2e_origem.py prototipo/evidencias/origem-10-4` | 56 de 56 |
| `python3 prototipo/e2e_j1.py` / `e2e_j2.py` / `e2e_jornadas.py` | 18/18, 31/31, 29/29 |
| `python3 contracts/validar.py`, `paridade_prototipo.py` | 49/49, sem falha |

**Limites:**
- O E2E roda na máquina do executor. O CI só valida contratos (tarefa 9.1).
- O PO ainda não viu esta versão dos rótulos, e falta a UAT humana.
- O `inventario.json` e o validador da 5.1 continuam fora do `main`. Esta tarefa não fez merge deles.
