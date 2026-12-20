# Agenda, fatia 1 do backend (issue #23)

Protótipo com dados fictícios, sem publicação comercial. Reaproveita o modelo de nexx-studio#8 (`cbbd2b3`, RR-01):
N unidades internas por serviço, `EXCLUDE` em `[início, fim)` UTC, reserva e evento na mesma transação.

| Rota | O que faz |
|---|---|
| `GET /disponibilidade?loja&servico&data` | horários com vagas no dia (data no fuso da loja; horários em UTC) |
| `POST /reservas` + `Idempotency-Key` | cria reserva; mesma chave+corpo devolve a mesma; outro corpo = 409 |
| `DELETE /reservas/{id}` | cancela, libera a vaga, evento `booking.cancelled.v1`; idempotente |
| `POST /reservas/{id}/remarcar` `{"inicio"}` | atômica; sem vaga = 409 e original intacta; mesmo horário = nada muda |
| `GET /painel/reservas?loja&data` | reservas ativas da loja no dia, mesmo `id` do celular |
| `GET /?loja=ID` | protótipo do celular (`prototipo/index.html`) em **modo conectado**: horários da API e reserva gravada |
| `GET /painel?loja=ID&data=AAAA-MM-DD` | painel da loja (`agenda/painel.html`): lista as reservas do dia com o código |

Almoço e pausa individual são `bloqueio` por unidade (funcionário): afetam só aquela unidade.

Rodar os testes (banco DESCARTÁVEL; o teste recria o schema `public`):

    AGENDA_TEST_DSN="host=/tmp port=5432 dbname=postgres user=postgres" python3 -m unittest -v agenda/test_agenda.py

Subir a API: `AGENDA_DSN=... python3 agenda/api.py 8023`.

Ponta a ponta no navegador (Playwright, Chromium):

    AGENDA_TEST_DSN=... AGENDA_E2E_EVID=/tmp/evid python3 -m unittest -v agenda/test_e2e_celular_painel.py

O teste abre `/?loja=centro` num celular (360×740, toque, fuso America/Sao_Paulo), escolhe serviço, porte, pet, nome,
data e horário livre, confirma (POST `/reservas` com `Idempotency-Key`), lê o código da reserva, confere a linha no banco,
repete o toque (mesma reserva, nada duplicado), abre `/painel?loja=centro&data=...` num desktop, acha a linha com o mesmo
código, **recarrega** e confere de novo; a loja `bairro` não a vê. Negativos: horário lotado some, resposta malformada
de `/disponibilidade` = nenhum horário, recusa do POST = sem confirmação, painel sem filtro/loja desconhecida = erro.

Sem `?loja` (ou aberto por `file://`), o `index.html` segue no modo demonstração (nada enviado), como nas jornadas J1/J2.
