# CI: testes por jornada e bloqueio de merge

- Tarefa: `petshop-teste-9-1` (EAP 9.1, marco F4)
- Data: 2026-12-16 (UTC); revisado em 2026-12-19 (UTC)

## O que roda a cada push e PR

| Check | Workflow | O que faz |
|---|---|---|
| `validar` | `contratos.yml` (tarefa 4.1) | Contratos com exemplos válidos e inválidos |
| `e2e` | `contratos.yml` (tarefa 10.3) | Suíte E2E das jornadas J1 e J2 |
| `jornadas` | `jornadas.yml` | Testes positivos e negativos de J1 e J2 no Chromium |

O check `jornadas` reprova se qualquer item abaixo falhar:

1. **Página real.** `e2e_jornadas.py` precisa passar inteiro. Em J2, inclui as recusas de campo ausente ou inválido.
2. **Páginas sabotadas.** Cada defeito é injetado numa cópia da página, e o check correspondente precisa reprová-la. J1 só
   exibe informação e não tem entrada a recusar, então seus testes negativos são estes.
3. **Cobertura.** J1 e J2 precisam de ao menos um teste positivo e um negativo cada.

Sabotagem que não se aplica mais, roteiro que quebra ou resultado ausente também reprovam. Ao mudar o `index.html`, pode ser
preciso atualizar o trecho em `SABOTAGENS`, em `prototipo/ci_jornadas.py`.

Todos os workflows rodam em runner hospedado do GitHub (`ubuntu-latest`), gratuito desde que o repositório ficou público
(2026-12-19). As páginas sabotadas rodam em paralelo controlado por `CI_JORNADAS_PARALELO` (2 no workflow); valor ausente ou
inválido vira 1 (sequencial). O upload das evidências em caso de falha é só diagnóstico e não reprova o job.

Para rodar localmente (requer Playwright 1.64.0 e Chromium):

```
python3 -m unittest discover -s prototipo
python3 prototipo/ci_jornadas.py /tmp/evidencias
```

## Bloqueio de merge

A regra está em `.github/rulesets/main.json`: merge na `main` só por PR, com `validar`, `e2e` e `jornadas` verdes, branch
atualizada e sem exceção para administradores. Com o repositório público a API aceita o ruleset; foi aplicado com:

```
gh api repos/rossisneto/petshop-teste/rulesets --jq '.[].name'   # não pode listar main-exige-ci-verde
gh api -X POST repos/rossisneto/petshop-teste/rulesets --input .github/rulesets/main.json
```

**Prova:** um PR de teste que quebra a página de propósito deixa `jornadas` vermelho e o GitHub recusa o merge; o PR é
fechado sem merge. Links no relatório da tarefa no Flow.

## Situação do aceite

| Critério | Situação |
|---|---|
| CI executa testes positivos e negativos de cada jornada a cada push | Implementado em runner hospedado; ver o run do SHA entregue no PR #10 |
| Merge bloqueado com CI vermelho | Ruleset `main-exige-ci-verde` ativo; prova no relatório da tarefa |
