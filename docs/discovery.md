# Relatório de discovery: Petshop Teste

- Tarefa: `petshop-teste-2-1` (EAP 2.1, marco F0, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **RASCUNHO. Problema ainda não validado pelo PO (seção 6).**
- Atualizado em 2026-12-16 (UTC): rascunho aceito como base do teste e mesclado pelo PR #1; falta a validação formal do PO.
- Revisto em 2026-12-16, 18h (UTC): o PO retirou o impedimento, mas o registro não diz o que ele decidiu sobre o problema (seção 6).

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
| Pelo menos uma hipótese de valor com evidência de usuário ou dado registrada | Atendido no rascunho: H1, com E1 a E3 |
| Problema validado pelo PO com data | **Pendente:** falta a decisão explícita do PO, por um dos três meios abaixo |

O coordenador registrou no Flow a fala do PO "Arruma tudo ai" (2026-12-16, 13:35 BRT, 16:35 UTC) e o aceite dos rascunhos
como base do teste. No mesmo registro, deixou a aprovação formal das etapas 1, 2 e 10 com o PO humano (R-03). Por isso nem
essa fala nem o merge do PR #1 contam aqui como validação do problema.

Depois, o próprio PO (`rossi`) desbloqueou a tarefa (16:48 UTC), retirou o impedimento com o texto "decisao po" (16:58 UTC)
e a reatribuiu ao executor (17:35 UTC). O texto não diz se o problema foi validado, ajustado ou recusado, e o desfecho
gravado foi "retirado". Por isso também não conta aqui como validação.

Basta **um** destes meios, sempre pelo PO:

1. Desbloquear a tarefa no Flow com o texto: `Problema do discovery validado por Rossi em AAAA-MM-DD` (ou `validado com
   ajustes: ...`, ou `recusado: ...`). O Flow guarda autor e data.
2. Aprovar a etapa 1 do wizard no /app e citar a data no desbloqueio, porque o executor não tem acesso de leitura ao wizard.
3. Preencher o registro abaixo no PR #3.

Registro a ser preenchido pelo PO, não por agente:

- Problema da seção 2: ( ) validado ( ) validado com ajustes ( ) recusado
- Evidência de terceiros basta para este projeto fictício? ( ) sim ( ) não, fazer o teste com 5 tutores
- Nome do PO:
- Data (UTC):
- Ajustes:
