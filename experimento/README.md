# Experimento da PoC (tarefa petshop-teste-6-2)

Mede as métricas M1 a M5 de [hipotese-poc.md](../docs/hipotese-poc.md) com **um comando**, a partir de um SHA:

```sh
git checkout <sha>
python3 -m pip install playwright==1.* && python3 -m playwright install chromium   # uma vez
python3 experimento/rodar.py            # grava experimento/saida/resultado.json; sai 0 só se M1..M5 atingidas
```

- **Dados sintéticos.** Petshop, preços, endereço, telefones, nome do pet e ocupação de horários são fictícios; o relógio é
  simulado (`2026-12-16T15:00:00Z`, fuso do navegador `America/Sao_Paulo`). O `resultado.json` diz isso nos campos
  `dados` e `dados_sinteticos: true`.
- **Reprodutível.** Relógio fixo e servidor local em `127.0.0.1`; nada sai da máquina. O resultado registra `git_sha`,
  `arvore_limpa` e o SHA-256 do `index.html`.
- **Falha fechada.** Exceção em cenário conta como falha; árvore com `prototipo/` ou o script alterados, ou sem SHA, não
  dá `todas_atingidas`; o medidor de contraste precisa reprovar um controle negativo (#aaa sobre branco) para M4 valer.

| Métrica | Como é medida |
|---|---|
| M1 | 11 cenários (J1.A1, J2.A1, J2.A2, J2.C1–C8) × 360/768/1440 px × 3 repetições = 99, cada um em contexto novo e sem rolagem horizontal |
| M2 | Toda requisição que não seja GET para o servidor local, em todas as execuções |
| M3 | J1 (Tab até "Contato" + Enter) e J2 (Tab/Espaço/Enter até a confirmação) em 1440 px. A data é preenchida via API no campo nativo com foco de teclado |
| M4 | Razão de contraste WCAG de todo texto visível contra o fundo opaco efetivo, em 5 telas × 3 larguras |
| M5 | Em 5 telas × 3 larguras: faixa "Demonstração… fictício" visível e rótulo próprio nas seções com dado fictício |

Resultados versionados ficam em `resultados/<sha-medido>.json`.
