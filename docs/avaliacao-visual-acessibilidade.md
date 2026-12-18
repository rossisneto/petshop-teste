# Avaliação visual e de acessibilidade (WCAG 2.1 AA)

- Tarefa: `petshop-teste-10-5` (EAP 10.5, marco F5)
- Ambiente: local, `127.0.0.1` servido por `prototipo/e2e_visual_acessibilidade.py`, Chromium (Playwright). Premissa A1 do plano: ambiente local identificado por SHA vale como homologação.
- **SHA avaliado do `index.html`:** `d4ced33906b9bce5d5fe5c640a7a2b7c237d222b` (registrado também em [`resultado-visual-acessibilidade.json`](../prototipo/evidencias/visual-acessibilidade/resultado-visual-acessibilidade.json), com sha256 `4ca946f1c3a5da7c0fee8fa93c5bb003b7b90e7d3fa48a799bbff37c18146219` do `prototipo/index.html`)
- Relógio simulado: `2026-12-16T15:00:00Z` (UTC); fuso do navegador `America/Sao_Paulo`.

## Correções aplicadas em `prototipo/index.html`

| Item | Achado | Correção |
|---|---|---|
| ARIA pendente | `<form id="form">` tinha `aria-describedby="form-err"`, mas `#form-err` não existia | Atributo removido; mensagens de erro por campo (`.err`) passaram a ter `aria-live="polite"` |
| Estado de erro em campos | `#pet` e `#data` inválidos recebiam apenas borda vermelha visual (`.invalid`) | `erro()` passou a definir `aria-invalid="true"` e `aria-describedby` apontando para `#e-pet`/`#e-data`, removendo ambos ao corrigir |
| Alvos interativos no cabeçalho | `.brand` (29 px) e links de `nav.links a` (24 px) ficavam abaixo de 44 px de altura | Definido `display:inline-flex;align-items:center;min-height:44px` mantendo o cabeçalho em 64 px |
| Âncoras sob cabeçalho fixo | `section[id]` sem `scroll-margin-top` para o cabeçalho fixo de 64 px | Adicionado `section[id]{scroll-margin-top:64px}` |
| Foco no seletor de data | Ao tabular até o ícone interno do `input[type=date]`, o contorno `:focus-visible` sumia | Adicionado `input[type=date]:focus-within` ao seletor de foco visível (`outline: 3px solid var(--focus)`) |

## Resultado: 24 de 24

| Categoria | Verificação |
|---|---|
| Visual (desktop e mobile) | Sem rolagem horizontal em `360x800`, `390x844`, `1280x900` e `1440x900`; sem cards/opções sobrepostos ou textos cortados; âncoras `#servicos`, `#agendar` e `#contato` não ficam encobertas pelo cabeçalho fixo |
| Capturas por SHA | Desktop (`1280x900`) e mobile (`360x800`) das jornadas J1 e J2 em `prototipo/evidencias/visual-acessibilidade/` |
| Contraste (WCAG 2.1 AA) | Contraste mínimo observado de **5.15:1** (acima de 4.5:1 para texto normal e 3.0:1 para texto grande) nos estados inicial, selecionado, erro, confirmação e catálogo indisponível; controle negativo confirma reprovação de texto `#bbbbbb` |
| Semântica e ARIA | Landmarks (`header`, `nav[aria-label]`, `main`, `footer`), hierarquia de títulos sem saltos (`h1` → `h2` → `h3`), zero referências `aria-describedby`/`aria-labelledby` pendentes, `role="alert"` na falha de catálogo, `aria-invalid` e `aria-describedby` dinâmicos |
| Alvos e teclado | Todos os alvos interativos visíveis com altura/largura `>= 44 px`; `Tab` percorre cabeçalho, CTAs e formulário com indicador de foco visível; fluxo completo de J2 por teclado (`ArrowRight`, `Space`, `Tab`, `Enter`) confirma e move foco para `#ok`; envio inválido foca o primeiro campo com erro |

## Regressão no mesmo `index.html`

- `prototipo/e2e_j1.py`: 18 de 18 aprovadas
- `prototipo/e2e_j2.py`: 31 de 31 aprovadas
- `prototipo/e2e_jornadas.py`: 29 de 29 aprovadas
- `contracts/validar.py`: 49 de 49 aprovadas
- `contracts/paridade_prototipo.py`: todas as verificações de tela aprovadas

**Reproduzir:** `python3 prototipo/e2e_visual_acessibilidade.py prototipo/evidencias/visual-acessibilidade`

**Limites:** E2E visual e de acessibilidade executado em ambiente local (`127.0.0.1`, Chromium Playwright) sem leitura assistiva real (NVDA/VoiceOver) nesta etapa; o CI do repositório valida apenas contratos.
