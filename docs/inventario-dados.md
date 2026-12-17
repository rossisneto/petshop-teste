# Inventário de dados: Petshop Teste

- Tarefa: `petshop-teste-5-1` (EAP 5.1, marco F2, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Versão que o CI confere: [`dados/inventario.json`](../dados/inventario.json)

**Resultado:** a página usa 7 fontes: 4 sintéticas, 1 N/V e 2 reais. As reais vêm do próprio navegador e não são enviadas nem gravadas.
Três rótulos faltavam ou estavam incompletos e foram corrigidos (seção 3).

## 1. Fontes

| ID | Dado | Origem | Fonte | Dono | Autorização de uso |
|---|---|---|---|---|---|
| F1 | Serviços, descrições, portes e preços (BRL) | **Sintética** | Constantes `SERVICOS` e `PORTES` | chief-petshop | A1 |
| F2 | Nome da loja, endereço, telefone, WhatsApp e funcionamento | **Sintética** | Texto fixo da página | chief-petshop | A1 |
| F3 | Grade de horários | **Sintética** | Constante `HORAS` e regras de sábado e domingo | chief-petshop | A1 |
| F4 | Horários ocupados | **Sintética** | Função `ocupados(data)`, sem agenda por trás | chief-petshop | A1 |
| F5 | "Menos de um minuto" para agendar | **N/V** | Texto do topo; hipótese H3 do [discovery](discovery.md), nunca medida | chief-petshop | Sem registro: só aparece rotulado como não medido |
| F6 | Escolhas e nome do pet digitados | **Real** | Formulário; some ao recarregar | Quem preenche | A2 |
| F7 | Data de hoje | **Real** | Relógio e fuso do navegador, dia local e não UTC | Quem usa o navegador | A2 |

**Autorizações**, registradas por `rossi` (PO) em 2026-12-16 no wizard do Flow, versão 68:

- **A1:** viabilidade GO (etapa 4), cuja dimensão Dados diz "Somente dados fictícios rotulados como demonstração".
- **A2:** requisitos RF-3 e RF-4 (etapa 5): usar na tela, "sem enviar nem gravar dados".

**Como conferir:** `GET /api/projects/petshop-teste/wizard`, campos `plan.viability`, `plan.product.requirements` e `stages[]`.

**Sobre o dono:** nenhum registro nomeia dono por fonte. `chief-petshop` é o dono da dimensão Dados na viabilidade, e essa é a base
usada em F1 a F5.

F5, F6 e F7 não constam no wizard, que lista só duas fontes; foram encontradas na leitura da página. F1 a F4 detalham essas duas.

## 2. Onde cada rótulo aparece

| Local | Rótulo | Cobre |
|---|---|---|
| Aviso no topo | "Petshop fictício: nomes, serviços, preços, horários, endereço e telefones são exemplos" | F2 |
| Texto de abertura | "tempo estimado, ainda não medido" | F5 |
| Serviços | "serviços e valores fictícios" | F1 |
| Agendamento, abertura | "serviços, preços e horários fictícios" | F1, F3 |
| Agendamento, horários | "Horários e ocupação simulados: não são a agenda de uma loja real" | F3, F4 |
| Resumo | "Valores fictícios" | F1 |
| Confirmação | "serviço, valor e horário fictícios" | F1, F3 |
| Contato | "Dados de exemplo. fictício" | F2 |

F6 e F7 são reais e não levam rótulo. O formulário já diz que nada é enviado.

## 3. O que mudou na página

O wizard registra `labeled_in_ui: true` para os horários ocupados, mas a página não dizia que a ocupação era inventada.

| Lacuna | Correção |
|---|---|
| Nada indicava que horários e ocupação eram simulados | Rótulo junto aos horários, na abertura do agendamento, no topo e na confirmação |
| "Menos de um minuto" aparecia como fato | Rótulo "tempo estimado, ainda não medido" |
| Preços do formulário só eram rotulados no resumo, e os serviços não eram citados | Rótulos de serviços e preços nas seções |

Mudaram só textos e dois `id` usados na conferência. Regras, preços e cálculos são os mesmos.

**Para o PO:** a versão validada na tarefa 3.2 não tinha esses textos. O TAC já pede "dados fictícios rotulados na interface", mas o PO
ainda não viu esta versão. A conferência dele pode ocorrer na UAT.

## 4. Regras conferidas

| Código | Recusa quando |
|---|---|
| `E-ORIGEM` | Origem ausente ou diferente de `real`, `sintetica` e `nv` |
| `E-FONTE`, `E-DONO` | Campo ausente, vazio ou "a definir" |
| `E-AUTORIZACAO` | Autorização pendente ou incompleta. `nv` só vale para fonte N/V, com motivo |
| `E-ROTULO` | Fonte sintética ou N/V sem rótulo, ou rótulo fora do local declarado |
| `E-COBERTURA` | Constante em maiúsculas ou `ocupados()` na página sem fonte no inventário, ou o contrário |
| `E-PROJETO`, `E-DUPLICADO`, `E-ESTRUTURA` | Outro projeto, item repetido ou forma inválida |

| Verificação | Onde roda | Resultado em 2026-12-16 |
|---|---|---|
| `python3 dados/validar_inventario.py` | CI e máquina do executor | 7 fontes aceitas |
| `python3 -m unittest discover -s dados` | CI e máquina do executor | 12 de 12 testes, com caso negativo para cada código |
| `python3 prototipo/e2e_rotulos.py dados/evidencias`: rótulos visíveis em 360, 768 e 1440 px | Máquina do executor | [42 de 42](../dados/evidencias/resultado-rotulos.json) |
| `e2e.py` e `e2e_jornadas.py`, na página alterada | Máquina do executor | 11 de 11 e 29 de 29 |

**CI ainda sem resultado:** em 2026-12-16 o GitHub não iniciou o job, por pagamento recusado ou limite de gasto da conta. Os resultados
acima são da máquina do executor, onde os mesmos passos do CI passaram em um clone limpo.

Capturas: [360 px](../dados/evidencias/rotulos-360.png) e [1440 px](../dados/evidencias/rotulos-1440.png).

**Limites:** um dado novo escrito direto no texto da página, sem constante, não é detectado pelo CI e depende da revisão. O contraste dos
rótulos não foi medido (tarefa 10.5). Não foi verificado se existe uma "Rua das Patinhas, 123" real.

## 5. Aceite

| Critério | Situação |
|---|---|
| Cada fonte tem origem, fonte, dono e autorização de uso | Atendido (seção 1). Em F5 a autorização é declarada como N/V |
| Dado sintético ou N/V nunca aparece sem rótulo; N/V não vira zero nem exemplo | Atendido nas 5 fontes sintéticas ou N/V (seções 2 e 3). F5 segue como não medido, sem número substituto |
