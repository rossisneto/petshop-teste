# Homologação da jornada J2: agendar banho e tosa

- Tarefa: `petshop-teste-7-2` (EAP 7.2, marco F4)
- Ambiente: local, `127.0.0.1` servido por `prototipo/e2e_j2.py`, Chromium (Playwright). Premissa A1 do plano: ambiente
  local identificado por SHA vale como homologação.
- **SHA homologado:** `eedc62199bb62d9eedd3f3a0136da74c99a38966` (registrado também em
  [`resultado-j2.json`](../prototipo/evidencias/j2-homologacao/resultado-j2.json), com o sha256 `192f98e8e82ad83d6a18c4ee1f743630ef79e70edc9d4943638865d89eb68d5c` do `index.html`)
- Relógio simulado em `2026-12-16T15:00:00Z` e `2026-12-17T02:30:00Z` (UTC); fuso do navegador `America/Sao_Paulo`.
  As datas do formulário são o dia local do navegador.

## O que mudou

| Item | Mudança |
|---|---|
| D4 (tarefa 3.2) | `limites()` recalcula `min`/`max` da data a cada render de horários, foco no campo e validação. Com a página aberta na virada do dia, a data que virou hoje passa a ser recusada e o 60º dia avança |
| Horário (falha fechada) | `validar()` exige que o horário esteja livre na data (não ocupado e, no sábado, antes das 13h). Um horário ocupado ou fora do expediente forçado pelo DOM é recusado |
| Data malformada | Só aceita `AAAA-MM-DD` dentro da janela |
| Confirmação | Some ao reenviar antes de validar; reenviar o mesmo pedido não duplica a mensagem |

## Resultado: 31 de 31

| Passo | Verificação |
|---|---|
| J2.1 | Botão Agendar leva à tela de agendamento |
| J2.2 | Janela de 17/12 a 14/02 no dia local; resumo com serviço, porte, pet e total |
| J2.3 | Confirmação simulada com resumo e aviso de que nada foi enviado; reenviar não duplica |
| C7, C8 | Trocar porte remove a confirmação e recalcula; recarregar limpa tudo, sem cookie nem armazenamento |
| Celular | Em 360 px confirma sem rolagem horizontal |
| Negativos | Sem serviço, porte, nome, data ou horário; nome com espaços ou 1 letra; domingo; hoje; além de 60 dias; horário ocupado forçado; sábado às 15h forçado; data malformada: erro no campo e sem confirmação |
| D4 | Aberta às 23h30 de 16/12, relógio anda 1h: 17/12 é recusado, `min` vira 18/12 e `max` 15/02; 18/12 e 15/02 são aceitos |
| Fonte indisponível | Catálogo `null`: erro explícito (`role=alert`), campos e confirmar desabilitados; envio forçado não gera confirmação nem total. Controle pela mesma rota com o catálogo original confirma |
| Geral | Só GET à própria página; nenhum erro de JavaScript; `index.html` sem mudança não commitada |

**Regressão no mesmo SHA:** `e2e_j1.py` 18 de 18, `e2e_jornadas.py` 29 de 29 (a observação de D4 agora é `False`),
`contracts/validar.py` 49 de 49, `paridade_prototipo.py` sem falha. `e2e.py` 10 de 11: a falha "J2.2 há horários ocupados
desabilitados" já acontece na base `532d017` sem esta mudança (o script usa o relógio real, não o simulado); não foi
corrigida aqui.

**Reproduzir:** `git checkout eedc62199bb62d9eedd3f3a0136da74c99a38966 && python3 prototipo/e2e_j2.py /tmp/ev-j2`

**Limites:** o E2E não roda no CI (tarefa 9.1); o CI só valida contratos. Sem UAT humana nesta tarefa.
