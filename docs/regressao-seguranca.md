# Regressão e varredura de segurança

- Tarefa: `petshop-teste-9-2` (EAP 9.2, marco F5). Data: 2026-12-19 (UTC)

## Regressão dos defeitos corrigidos

`regressao/regressao.py` roda no job `e2e` logo após `e2e/suite.py`, no mesmo SHA, e reprova se alguma verificação que
prova a correção de um defeito estiver ausente, renomeada ou falhando (falha fechada: resultado ausente, malformado, de
outro SHA ou de outra jornada reprova). Defeitos cobertos: D3 (atalho de contato no celular), D4 (limites de data na
virada do dia), vitrine e agendamento fail-closed com catálogo indisponível, horário ocupado/fora do expediente forçado,
data malformada e reenvio sem duplicar a confirmação. `regressao/test_regressao.py` testa os casos negativos sem navegador
e confere que cada verificação registrada existe em `prototipo/e2e_j1.py`/`e2e_j2.py`.

## Varredura de segurança

Workflow `seguranca` (job `varredura`): `seguranca/varredura.py` procura credenciais em todo arquivo versionado (achado sai
redigido, sem o valor), exige `pip install` fixado com `==` e igual a `seguranca/requisitos-ci.txt`, e actions fixadas por
SHA. Depois `pip-audit --strict` varre `requisitos-ci.txt` contra vulnerabilidades conhecidas.

Local: `python3 -m unittest discover -s regressao && python3 -m unittest discover -s seguranca && python3 seguranca/varredura.py`.

**Limite:** o check `varredura` ainda não está em `.github/rulesets/main.json`; incluí-lo exige reaplicar o ruleset (ação de admin).
