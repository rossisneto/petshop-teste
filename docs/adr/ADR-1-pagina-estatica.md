# ADR-1: página estática única, sem backend

- Tarefa: `petshop-teste-4-1` (EAP 4.1, marco F2, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Situação: **decisão aprovada pela arquitetura; este detalhamento aguarda revisão** (seção 1)

## 1. Aprovação da arquitetura

| Item | Registro no wizard do Flow (versão 68, etapa 8) |
|---|---|
| Quem aprovou | `rossi` (pessoa, papel `arquitetura`) |
| Data | 2026-12-16 |
| ADR aprovada | "ADR-1: página estática única (HTML/CSS/JS sem dependências e sem build), tokens do DNA Nexx inline, ícones SVG em sprite; sem backend, nada enviado" |
| Contratos aprovados | "Sem contratos de API: o agendamento é só front; único 'contrato' é o modelo de dados local SERVICOS/PORTES/HORAS no index.html" |

**Como conferir:** `GET /api/projects/petshop-teste/wizard`, campo `stages[]`, item com `n` = 8.

**O que a aprovação não cobre:** ela foi dada sobre os dois textos acima, antes deste documento. As alternativas, a RR-01, os
contratos de agendamento e confirmação e o modelo de ameaças foram escritos depois pelo executor. Eles não mudam a decisão.

## 2. Contexto

O projeto testa o wizard do Flow com um petshop fictício. A página precisa mostrar serviços e contato (J1) e simular um
agendamento (J2). O TAC exclui publicação, backend, login, dado real e integração com terceiros, e o PO não autorizou gasto novo.
O PO já validou o protótipo (tarefa 3.2).

## 3. Decisão

1. Um único `index.html` com HTML, CSS e JavaScript, sem dependências e sem build.
2. Tokens do DNA Nexx e ícones SVG dentro do próprio arquivo.
3. Dados fictícios em constantes (`SERVICOS`, `PORTES`, `HORAS`); horários ocupados calculados por função determinística.
4. Nada é enviado nem gravado: sem rede, cookie ou armazenamento do navegador.
5. Os dados seguem os contratos da seção 6, validados no CI.

## 4. Alternativas

| Alternativa | A favor | Contra | Resultado |
|---|---|---|---|
| **A. Página estática única** | Já existe e foi validada pelo PO; abre sem instalar nada | Dados, estilo e lógica no mesmo arquivo; testes dependem do navegador | **Escolhida** |
| B. Página estática com JS e JSON separados | Separa dados de lógica; facilita teste unitário | Carregar JSON exige servidor local; muda a versão validada sem ganho para duas jornadas | Recusada; primeira opção se a página crescer |
| C. Framework com build (por exemplo, React com Vite) | Componentes e ecossistema de testes | Dependências e build para manter; reescreve o que foi validado | Recusada |
| D. Backend com API e banco | Agendamento de verdade | Fora do escopo do TAC; exigiria guardar dado pessoal | Recusada |
| E. Serviço externo de agenda incorporado | Agenda pronta | Integração com terceiro e envio de dados, ambos fora do escopo | Recusada |

**Consequências aceitas:** mudar preço ou horário exige editar o código; não há histórico de agendamentos; a ocupação é inventada.

**Quando rever:** se entrar no escopo publicação, gravação, dado real, integração ou uma terceira jornada.

**Reversão:** custo baixo. Trocar de alternativa custa refazer uma página; os contratos continuam valendo e não há dado a migrar.

## 5. RR-01 (pesquisa e reuso)

Com o produto em protótipo, a norma exige só a pergunta 1. As demais foram respondidas para registrar a escolha.

| Pergunta | Resposta |
|---|---|
| 1. Já existe equivalente no portfólio? | Sim, em parte. Reusados: o `index.html` e os testes da 3.2, os tokens do DNA Nexx vindos do nexx-flow e o padrão de `contracts/` com JSON Schema e exemplos, também do nexx-flow |
| 2. Existe opção externa que resolve? | Para a página, as opções C e E, recusadas na seção 4. Para validar contratos, adotada a biblioteca `jsonschema` (licença MIT), só no CI |
| 3. A solução cria algo que outro produto precisará? | Não. Os contratos são específicos deste petshop fictício |
| 4. Qual o custo de reverter? | Baixo (seção 4) |

**Limite:** as opções externas foram comparadas por tipo, a partir do escopo. Não houve pesquisa de versões, preços nem licenças dos
produtos recusados.

## 6. Fronteiras e contratos

```text
Navegador da tutora
└── index.html
    ├── Catálogo (constantes) ────────► vitrine (J1) e preço do agendamento (J2)
    ├── Formulário ─► validação ──────► confirmação na tela (J2)
    └── ocupados(data) ───────────────► horários desabilitados
Nada cruza esta fronteira depois de carregar a página.
```

| Contrato | O que descreve | Origem no código |
|---|---|---|
| [`petshop.catalogo.v1`](../../contracts/petshop.catalogo.v1.schema.json) | Serviços, preços por porte e grade de horários | `SERVICOS`, `PORTES`, `HORAS` |
| [`petshop.agendamento.v1`](../../contracts/petshop.agendamento.v1.schema.json) | Os cinco campos do formulário | `validar()` |
| [`petshop.confirmacao.v1`](../../contracts/petshop.confirmacao.v1.schema.json) | Conteúdo da mensagem final | Evento `submit` |

São contratos de dados internos, não de API. O catálogo é lido do `index.html` real. Os outros dois são modelos lógicos: a página
aplica as regras, mas não monta esses objetos.

### Unidades e tempo

- Preço e total: **reais inteiros (BRL)**, não centavos.
- Data (`AAAA-MM-DD`) e hora (`HH:MM`): **dia e hora locais do navegador**, não UTC.
- Janela: de amanhã até 60 dias depois de hoje, inclusive. "Hoje" é o dia no momento de **confirmar**, não o de abrir a página.

### Regras que o JSON Schema não expressa

Estão em [`contracts/validar.py`](../../contracts/validar.py). Os códigos de campo seguem os ids de erro da tela (`e-data` é `E-DATA`).

| Código | Recusa quando |
|---|---|
| `E-SERVICO`, `E-PORTE` | Ausente ou fora do catálogo |
| `E-PET` | Ausente, ou fora de 2 a 40 caracteres sem contar espaços nas pontas |
| `E-DATA` | Ausente, inexistente, fora da janela ou domingo |
| `E-HORA` | Ausente, fora da grade, ocupada, ou a partir das 13:00 no sábado. Só é avaliada com data válida |
| `E-ESTRUTURA` | Campo extra ou forma errada. Barra, por exemplo, telefone do tutor e confirmação sem `simulado: true` |
| `E-CONTEXTO` | Falta saber o dia de hoje ou os horários ocupados. Sem isso, recusa em vez de supor |
| `E-DUPLICADO` | Id repetido no catálogo |
| `E-AGENDAMENTO`, `E-TOTAL` | Confirmação de agendamento inválido, ou com total diferente do catálogo |

**Repetição:** confirmar de novo produz a mesma confirmação, porque ela não tem protocolo nem horário de emissão.

**Mudança de contrato:** campo novo, removido ou com outro significado exige uma versão `v2`.

### Validação

| Verificação | Onde roda | Resultado em 2026-12-16 |
|---|---|---|
| `python3 contracts/validar.py`: catálogo real e exemplos (9 válidos, 36 inválidos) | CI, a cada push e PR | 49 de 49 |
| `python3 contracts/paridade_prototipo.py`: os mesmos exemplos na página real | Máquina do executor | 25 de 25 comparáveis; 4 não podem ser digitados na tela |

Cada exemplo inválido declara o erro esperado e só passa se for recusado por esse motivo. O CI também falha se algum código ficar
sem exemplo inválido.

**Diferença conhecida (D4, tarefa 3.2):** com a página aberta na virada do dia, o protótipo ainda aceita a data que virou hoje. O
contrato recusa. A correção é da tarefa 7.2: recalcular os limites ao confirmar.

## 7. Modelo de ameaças resumido

O que proteger: a confiança de que nada é real nem coletado, e a integridade da página. Não há segredo, conta nem dado guardado.

| ID | Ameaça | Controle atual | O que resta |
|---|---|---|---|
| T1 | Código injetado pelo nome do pet | O nome só entra na tela por `textContent`; `innerHTML` recebe apenas constantes do código | Manter a regra nas tarefas 7.1 e 7.2; sem teste dedicado hoje |
| T2 | Página passa a enviar ou gravar dados | Teste E2E da 3.2 verifica requisições, cookie e armazenamento; o contrato recusa campo extra | O E2E ainda não roda no CI (tarefa 9.1). Uma CSP reforçaria o bloqueio |
| T3 | Demonstração confundida com serviço real (risco R2 do RAID) | Rótulos na página; `simulado: true` obrigatório; sem protocolo | Conferir os rótulos na UAT |
| T4 | Tutora digita dado pessoal no nome do pet | O valor fica só na memória e some ao recarregar | Aceito |
| T5 | Dependência comprometida | A página não tem nenhuma; o CI usa `jsonschema` em versão fixa e token só de leitura | Dependências indiretas e `actions/checkout@v4` não estão fixadas por hash |
| T6 | Validação contornada pelo console do navegador | Nenhum, pois não há efeito fora da própria tela | Aceito. Com backend, toda regra teria de ser repetida no servidor |

Isto é uma análise de projeto, não um teste de segurança.

## 8. Aceite

| Critério | Situação |
|---|---|
| ADR aprovada pela arquitetura com alternativas e RR-01 | Decisão aprovada por `rossi`, papel `arquitetura`, em 2026-12-16 (seção 1). Alternativas e RR-01 estão nas seções 4 e 5, escritas depois da aprovação; cabe ao revisor dizer se é preciso nova aprovação |
| Contratos com exemplos válidos e inválidos validados no CI | Atendido: workflow [`contratos`](../../.github/workflows/contratos.yml), seção 6 |
