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

Almoço e pausa individual são `bloqueio` por unidade (funcionário): afetam só aquela unidade.

Rodar os testes (banco DESCARTÁVEL; o teste recria o schema `public`):

    AGENDA_TEST_DSN="host=/tmp port=5432 dbname=postgres user=postgres" python3 -m unittest -v agenda/test_agenda.py

Subir a API: `AGENDA_DSN=... python3 agenda/api.py 8023`.

Fora desta entrega (pendente): ligar o `prototipo/index.html` à API e o E2E Playwright celular ↔ painel.
O vínculo celular ↔ painel está provado no nível da API (`test_reserva_do_celular_aparece_no_painel_com_mesmo_id`).
