# Relatório de discovery: Petshop Teste

- Tarefa: `petshop-teste-2-1` (EAP 2.1, marco F0, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **problema validado pelo PO em 2026-12-16, conforme registro do coordenador no Flow (seção 6).**

## 1. Contexto

O Petshop Teste é um projeto fictício, criado para testar o wizard do Flow de ponta a ponta. É uma página com vitrine e
tela de agendamento, só front, sem dado real e sem publicação. Não há clientes nem operação. Nenhum usuário foi
entrevistado para este relatório: a evidência de usuário vem de pesquisas públicas de terceiros.

## 2. Problema proposto

> Tutores que levam o pet para banho e tosa com frequência precisam falar com a loja para saber preço por porte e
> horário livre. Isso custa tempo ao tutor e atendimento à loja.

- **Quem:** tutores de cães e gatos que usam banho e tosa; em segundo plano, quem atende no balcão.
- **Com evidência:** o serviço é recorrente e há interesse em agendar por aplicativo (E1 a E3).
- **Sem evidência (N/V):** quanto tempo se perde, quantos agendamentos se perdem e se a ligação é mesmo o incômodo principal.

## 3. Evidências

| ID | Dado | Fonte | Limites |
|---|---|---|---|
| E1 | 64% dos tutores levam o pet para tomar banho uma ou mais vezes por mês (n = 1001, Brasil) | Pesquisa Quaest encomendada pela Petlove, [Exame/Bússola, 13/09/2024][1] | Encomendada por empresa que vende o serviço; lida na matéria, não no relatório original |
| E2 | 71% consideram prático o agendamento automatizado por aplicativo; 13,7% preferem WhatsApp; 8,7% são indiferentes (n = 242) | [TCC de especialização, UFMG, 2021][2], gráfico 16 e pergunta 16; dados de 2020 | Ver nota |
| E3 | 78,5% contratam banho e 57,9% contratam tosa em pet shop (mesma amostra) | [TCC UFMG][2], seção de serviços contratados | Ver nota |
| E4 | 35% citam "marcação de banho e tosa" entre as funções desejadas, atrás de "cotação de melhor preço" (41%) e "produtos importados" (36%); base de 64 respostas, não 242 | [TCC UFMG][2], lista de funções | Ver nota |

**Nota sobre o TCC.** A amostra é não probabilística (bola de neve, entre parentes, amigos e grupos) e restrita à Região
Metropolitana de Belo Horizonte. A margem de erro de 6% declarada no trabalho não se aplica a esse tipo de amostra.
A coleta é de 2020. As perguntas medem opinião sobre um aplicativo que reúne vários pet shops, não uso real da página de
uma loja. O próprio autor não conclui se o negócio é viável.

[1]: https://exame.com/bussola/a-nova-aposta-da-petlove-comeca-por-banho-com-agendamento-online/
[2]: https://repositorio.ufmg.br/bitstream/1843/37383/1/TCC%20-%20Agenda%20XPet%20App%20-%20Plano%20de%20neg%c3%b3cio%20J%c3%b4natas%20Veloso%20Mendes-Final.pdf

## 4. Hipóteses

| ID | Hipótese | Evidência | Como refutar |
|---|---|---|---|
| **H1 (valor)** | Se o tutor puder escolher serviço, porte e horário numa página, vai preferir isso a ligar ou mandar mensagem | E1, E2, E3: apoio indireto | Teste com 5 tutores: refutada se 3 ou mais disserem que ainda prefeririam ligar ou mandar mensagem |
| H2 (valor) | Mostrar o preço por porte antes do agendamento elimina a consulta de preço | E4: apoio fraco, pois fala em cotação entre lojas | No mesmo teste: refutada se 3 ou mais não acharem o preço sem ajuda |
| H3 (usabilidade) | O tutor conclui o agendamento em menos de um minuto, como promete a página | Nenhuma (N/V) | Cronometrar: refutada se a mediana passar de 60 s |
| H4 (negócio) | O agendamento online reduz o atendimento manual da loja | Nenhuma (N/V) | Exige loja real; fora do alcance deste projeto fictício |

Os cortes de H1 e H2 são proposta do autor, para o PO confirmar. Cinco pessoas servem para achar problemas, não para
estimar percentuais.

**Risco principal:** 13,7% da amostra do TCC prefere WhatsApp. A página mantém telefone e WhatsApp visíveis.

## 5. O que o protótipo atual mostra

O `index.html` local cobre a vitrine com preço por porte (J1) e o agendamento simulado (J2). O `out/resultado.json`
registra 11 de 11 verificações automáticas aprovadas; elas não foram reexecutadas nesta tarefa. Isso comprova que a tela
funciona, não que resolve o problema. Preços, endereço e ocupação são fictícios e não contam como evidência.

## 6. Aceite

| Critério | Situação |
|---|---|
| Pelo menos uma hipótese de valor com evidência de usuário ou dado registrada | Atendido: H1, com E1 a E3 (apoio indireto, de pesquisas de terceiros) |
| Problema validado pelo PO com data | Atendido: validado por Rossi em **2026-12-16**, por registro do coordenador |

**Registro da validação.** Evento `ImpedimentoResolvido` da tarefa no Flow (versão 22, id
`6fa32a9d-e10f-443b-8ccd-6cbcdb614724`, 2026-12-16 18:15 UTC), com o texto:

> Problema do discovery validado por Rossi em 2026-12-16 (decisão do PO no chat com o Chief às 15:16 BRT; registrado pelo
> Chief).

**Limites deste registro:**

- Quem gravou o evento foi o coordenador `chief-petshop` (agente), relatando a decisão do PO. O executor não viu o chat.
- O horário citado (15:16 BRT, 18:16 UTC) é cerca de um minuto posterior ao do evento (18:15 UTC). A data é a mesma.
- A validação cobre o problema da seção 2. O registro não diz nada sobre os cortes de H1 e H2, que seguem como proposta, nem
  sobre a necessidade do teste com 5 tutores, que não foi feito.
- A aprovação formal das etapas do wizard no /app é um ato separado, do PO humano (R-03), e não é declarada aqui.

Os registros anteriores ("Arruma tudo ai" e "decisao po", ambos de 2026-12-16) não diziam se o problema estava validado e
não contam como validação.
