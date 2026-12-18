# Suíte E2E das jornadas essenciais

- Tarefa: `petshop-teste-10-3` (EAP 10.3, marco F5)
- Rodar: `python3 e2e/suite.py <pasta>`; testes da consolidação: `python3 -m unittest e2e/test_suite.py`
- CI: job `e2e` em `.github/workflows/contratos.yml`, runner próprio (Playwright e Chromium instalados)
- Relógio simulado em UTC, fuso do navegador `America/Sao_Paulo`; durações em ms (`duracao_ms`)

## O que a suíte faz

Roda `prototipo/e2e_j1.py` e `prototipo/e2e_j2.py` e grava `resultado-suite.json` com o SHA do HEAD.

| Jornada | Positivos | Negativos | Dependência externa indisponível |
|---|---|---|---|
| J1 | J1.1 a J1.3: vitrine, preços, contato | catálogo `null`, vazio, sem preço, preço inválido/zero, nome vazio | catálogo `null`: alerta `role=alert`, sem card nem preço; controle pela mesma rota |
| J2 | J2.1 a J2.3: agendar, resumo, confirmação idempotente | campos vazios, domingo, hoje, mais de 60 dias, horário ocupado/forçado, data malformada, virada D4 | catálogo `null`: alerta, campos e confirmar desabilitados, envio forçado sem confirmação; controle |

## Falha fechada

A suíte reprova se, para qualquer jornada: o script sai com código diferente de 0 ou estoura 600 s; o resultado falta,
é JSON inválido, é de outra jornada ou de outro SHA; alguma verificação não é `true`; a contagem não bate; falta
verificação positiva ou negativa; ou falta, com o nome exato, a verificação de dependência indisponível. Um resultado
antigo na pasta é apagado antes de cada execução. Os testes em `e2e/test_suite.py` cobrem cada um desses casos.

## Resultado

- Verde: J1 18 de 18 (4 positivas, 6 negativas), J2 31 de 31 (5 positivas, 15 negativas) no SHA `5496ef1`, em
  [`e2e/evidencias/resultado-suite.json`](../e2e/evidencias/resultado-suite.json). O CI do PR roda de novo no SHA final.
- Prova negativa: com o endereço alterado no `index.html` (não commitado), a suíte fica VERMELHA (J1 10 de 18; J2 recusa
  a árvore suja) e sai com código 1.
