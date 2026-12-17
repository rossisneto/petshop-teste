# Personas, jornadas e casos de uso: Petshop Teste

- Tarefa: `petshop-teste-3-1` (EAP 3.1, marco F1, TAC-PETSHOP-TESTE)
- Data: 2026-12-16 (UTC)
- Autor: agente `claude` (executor)
- Jornadas essenciais: **J1 e J2**
- Aprovação: etapa 6 do wizard aprovada por `rossi` (pessoa, papel `po`) em 2026-12-16

As seções 1 a 4 reproduzem o wizard do Flow na versão 68, aprovado pelo PO; a cópia em JSON está em `jornadas-wizard.json`.
As seções 5 a 7 são do executor e **não fazem parte do que o PO aprovou**.

**Como conferir:** `GET /api/projects/petshop-teste/wizard`, campos `plan.product` e `stages[]` (item com `n` = 6).

## 1. Persona

| ID | Persona | Objetivos | Dor |
|---|---|---|---|
| **P1** | Ana, tutora de cão de porte médio | Saber serviços e preços; agendar banho e tosa rápido | Ter que ligar no horário comercial |

Ana é uma personagem fictícia. Nenhum tutor foi entrevistado para criá-la.

## 2. Jornadas

### J1. Conhecer serviços e contatar o petshop

**Persona:** P1. **Essencial:** sim.

| Passo | Ação | Resultado esperado |
|---|---|---|
| J1.1 | Abrir a página | Vê o petshop, o rótulo de demonstração e a vitrine |
| J1.2 | Consultar serviços e preços por porte | Cada serviço mostra descrição e preço fictício |
| J1.3 | Ir à seção de contato | Vê endereço, telefone, WhatsApp e horário |

**Cenário J1.A1**

- **Dado** a página aberta no preview
- **Quando** a tutora navega até serviços e contato
- **Então** vê os 4 serviços com preço e os dados de contato, tudo rotulado como fictício

### J2. Agendar banho e tosa

**Persona:** P1. **Essencial:** sim.

| Passo | Ação | Resultado esperado |
|---|---|---|
| J2.1 | Clicar em Agendar | Abre a tela de agendamento |
| J2.2 | Escolher serviço, porte, nome do pet, data e horário | Só datas futuras e horários disponíveis são selecionáveis |
| J2.3 | Confirmar | Vê resumo e confirmação simulada, sem envio de dados |

**Cenário J2.A1 (caminho feliz)**

- **Dado** a tela de agendamento
- **Quando** a tutora preenche todos os campos e confirma
- **Então** vê o resumo correto e a mensagem de agendamento simulado

**Cenário J2.A2 (campo vazio)**

- **Dado** a tela de agendamento
- **Quando** confirma com campo obrigatório vazio
- **Então** vê o erro no campo e não avança

## 3. Casos de uso

| ID | Caso de uso | Ator | Jornada | Requisitos |
|---|---|---|---|---|
| UC-1 | Consultar serviços e contato | P1 | J1 | RF-1, RF-2 |
| UC-2 | Agendar banho e tosa (simulado) | P1 | J2 | RF-3, RF-4 |

## 4. Requisitos

Todos têm prioridade `must`.

| ID | Requisito | Jornada |
|---|---|---|
| RF-1 | Exibir vitrine com serviços banho, tosa, banho e tosa e hidratação, com preço fictício por porte | J1 |
| RF-2 | Exibir contato com endereço, telefone, WhatsApp e horário de funcionamento fictícios | J1 |
| RF-3 | Tela de agendamento com escolha de serviço, porte do pet, nome do pet, data e horário disponíveis | J2 |
| RF-4 | Validar campos obrigatórios e mostrar resumo e confirmação simulada, sem enviar nem gravar dados | J2 |
| RNF-1 | Visual e tokens do DNA Nexx (cores, tipografia, componentes), com ícones em SVG | Nenhuma no wizard |
| RNF-2 | Responsivo de 360 px a 1440 px e acessível (contraste AA, navegação por teclado, labels) | Nenhuma no wizard |
| RNF-3 | Rótulo visível de demonstração: dados fictícios, nada é enviado | Nenhuma no wizard |

## 5. Cenários complementares (proposta do executor)

Descrevem regras que o protótipo já aplica e detalham RF-3 e RF-4. Servem de base para os testes negativos. As datas seguem o
fuso do navegador, não UTC.

| ID | Dado | Quando | Então |
|---|---|---|---|
| J2.C1 | serviço, porte e nome preenchidos | escolhe um domingo e confirma | vê "Fechado aos domingos.", nenhum horário aparece e não há confirmação |
| J2.C2 | serviço, porte e nome preenchidos | informa a data de hoje ou uma data além de 60 dias e confirma | vê "Escolha uma data entre amanhã e os próximos 60 dias." e não há confirmação |
| J2.C3 | os demais campos válidos | informa nome do pet com menos de 2 letras, sem contar espaços nas pontas, e confirma | vê "Informe o nome do pet (mínimo 2 letras)." e não há confirmação |
| J2.C4 | os demais campos válidos | confirma sem escolher horário | vê "Escolha um horário disponível." e não há confirmação |
| J2.C5 | uma data com horários ocupados | consulta os horários | os ocupados aparecem desabilitados |
| J2.C6 | um sábado escolhido | consulta os horários | só vê horários antes das 13h |
| J2.C7 | uma confirmação já na tela | troca o porte | a confirmação some e o total é recalculado |
| J2.C8 | um agendamento já confirmado na página | recarrega a página | o formulário volta vazio, sem cookie nem armazenamento local |

## 6. Verificação no protótipo

Executada em 2026-12-16 (UTC) em servidor local, com o `index.html` de sha256
`c77beb49eccf2501a87f98b8fbc00c59009a663eaae0cf523400ae05c5e37d97`.

| O que foi verificado | Como | Resultado |
|---|---|---|
| J1.A1, J2.A1, J2.A2 e parte dos RNF | `e2e.py` existente | 11 de 11 |
| J2.C1 a J2.C8 | Roteiro Playwright avulso, não versionado | 8 de 8 cenários |
| Sem rolagem horizontal em 360 px e 1440 px (RNF-2) | Mesmo roteiro avulso | Aprovado |

**Não verificado:** contraste AA e navegação por teclado (RNF-2) e conformidade visual com o DNA Nexx (RNF-1), além da presença
de ícones SVG. O teste mostra que a tela se comporta como descrito, não que resolve o problema do tutor.

`index.html` e `e2e.py` ainda não estão neste repositório. Recomendo versioná-los na tarefa 3.2.

## 7. Diferenças entre o texto aprovado e o protótipo

Nenhuma impede J1 ou J2. Ficam para o PO avaliar na tarefa 3.2.

| ID | Texto aprovado | O que o protótipo faz | Sugestão |
|---|---|---|---|
| D1 | J2.1: "Abre a tela de agendamento" | Leva à seção de agendamento na mesma página | Manter o protótipo e ler "tela" como seção |
| D2 | J2.2: "Só datas futuras [...] são selecionáveis" | O domingo pode ser escolhido no campo de data, mas não mostra horários e é recusado ao confirmar | Manter; J2.C1 cobre o caso |
| D3 | J1.3: "Ir à seção de contato" | Em telas de até 720 px o menu com o link "Contato" fica oculto; chega-se rolando a página | Incluir um atalho para contato no celular |

## 8. Aceite

| Critério | Situação |
|---|---|
| Toda jornada tem persona, passos e pelo menos um cenário Dado/Quando/Então | Atendido: J1 (P1, 3 passos, 1 cenário) e J2 (P1, 3 passos, 2 cenários), na seção 2 |
| Jornadas essenciais declaradas: J1, J2 | Atendido: cabeçalho e seção 2 |
