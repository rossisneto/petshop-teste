# Homologação da jornada J1: conhecer serviços e contatar

- Tarefa: `petshop-teste-7-1` (EAP 7.1, marco F4)
- Ambiente: local, `127.0.0.1` servido por `prototipo/e2e_j1.py`, Chromium (Playwright). Premissa A1 do plano: ambiente
  local identificado por SHA vale como homologação.
- **SHA homologado:** `de5510569b1bc4e7012696178beeb3f416c0d26e` (registrado também em
  [`resultado-j1.json`](../prototipo/evidencias/j1-homologacao/resultado-j1.json), com o sha256 do `index.html`)
- Relógio simulado em `2026-12-16T15:00:00Z` (UTC); fuso do navegador `America/Sao_Paulo`.

## O que mudou

| Item | Mudança |
|---|---|
| Fonte indisponível | `catalogoValido()` confere `SERVICOS` e `PORTES` (lista não vazia, textos não vazios, ids únicos, preço inteiro > 0 para cada porte). Se falhar, a vitrine mostra "Serviços indisponíveis no momento." com `role=alert`, sem card nem preço, e o formulário de agendamento fica desabilitado. O contato continua visível. A mensagem é montada com `textContent` (T1) |
| D3 (tarefa 3.2) | Atalho "Contato e horário" no hero, visível só até 720 px, onde o menu some |

## Resultado: 18 de 18

| Passo | Verificação |
|---|---|
| J1.1 | Petshop, rótulo de demonstração e 4 serviços, sem estado de erro |
| J1.2 | Cada serviço com descrição e 3 preços em R$; valores iguais ao catálogo |
| J1.3 | Endereço, telefone, WhatsApp, horário e rótulo fictício |
| D3 | Em 360 px o atalho aparece, leva a `#contato` e não há rolagem horizontal; some no desktop |
| Negativos | Catálogo `null`, vazio, preço ausente, preço como texto, preço zero e nome vazio: erro explícito, 0 cards, nenhum "R$" na vitrine, botão de confirmar desabilitado |
| Controle | A mesma rota com o catálogo original mostra 4 serviços (o negativo não é falso positivo) |
| Geral | Só requisições GET à própria página; nenhum erro de JavaScript; `index.html` sem mudança não commitada |

Os negativos trocam o catálogo apenas na resposta servida ao navegador; o arquivo não muda.

**Regressão no mesmo SHA:** `e2e_jornadas.py` 29 de 29, `e2e.py` 11 de 11, `contracts/validar.py` 49 de 49 e
`paridade_prototipo.py` sem falha.

**Reproduzir:** `git checkout <sha> && python3 prototipo/e2e_j1.py /tmp/ev-j1`

**Limites:** o E2E não roda no CI (tarefa 9.1); o CI só valida contratos. Sem UAT humana nesta tarefa. D4 (virada do dia) é da 7.2.
