# Mapeamento e Redesenho de Processos Administrativos — As-Is vs. To-Be + POP

**Período:** 2024 · **Áreas:** Processos (BPM) · Gestão Administrativa · Compras · Melhoria Contínua
**Ferramentas:** Notação de processos (Mermaid/BPMN simplificado) · ERP · Excel · HTML/CSS

> ⚠️ **Cenário fictício e genérico**, construído para portfólio. Não reproduz processos, normas ou dados de nenhuma organização real.

🔗 **Documento interativo / imprimível:** [`index.html`](index.html) · 📄 **POP completo:** [`pop_executivo.md`](pop_executivo.md)

---

## Resumo

Estudo de caso de otimização do processo de **compras e aprovação de despesas** que atravessa **4 áreas operacionais** (Administrativo, Facilities, Compras e Financeiro). O fluxo original dependia de e-mail, papel e assinaturas sequenciais; o redesenho levou o processo inteiro para o **ERP**, com alçadas automáticas e conferência *3-way match*.

| Indicador | As-Is | To-Be | Variação |
|---|---:|---:|---:|
| Tempo de ciclo total (dias úteis) | 12,4 | 9,3 | **−25%** |
| RC processadas por analista/mês | 150 | 180 | **+20%** |
| Etapas do fluxo | 14 | 9 | −36% |
| Passagens entre áreas (handoffs) | 9 | 5 | −44% |
| RC devolvidas (retrabalho) | 18% | 6% | −12 p.p. |
| Compras com 3 cotações | 41% | 96% | +55 p.p. |
| Aprovações fora da alçada | 7% | 0% | −7 p.p. |

## Conteúdo do documento (`index.html`)

1. **Método** — diagnóstico, mapeamento, análise de causa-raiz, redesenho, padronização e medição.
2. **Fluxo As-Is** — diagrama com raias por área e gargalos destacados.
3. **Matriz de gargalos e ganhos** — 6 gargalos com causa-raiz, impacto medido, solução e ganho.
4. **Fluxo To-Be** — diagrama do processo no ERP, com etapas automatizadas destacadas.
5. **Indicadores antes × depois** — tabela e tempo por etapa.
6. **POP-ADM-007** — objetivo, escopo, alçadas, procedimento passo a passo com SLAs, indicadores e registros.
7. **Matriz RACI** — 10 atividades × 5 papéis.

## Como gerar o PDF (para “Em destaque” no LinkedIn)

1. Abra `index.html` no navegador (local ou pelo link do GitHub Pages).
2. Clique em **“⎙ Salvar como PDF”** (ou `Ctrl + P`).
3. Destino: **Salvar como PDF** · Papel **A4** · marque **Gráficos de plano de fundo** · Margens: padrão.

O CSS de impressão (`@media print`) esconde menus e botões, aplica quebras de página entre as seções e preserva as cores das tabelas e da matriz RACI.

## Competências demonstradas

Mapeamento de processos (As-Is / To-Be) · BPM · Análise de causa-raiz · Elaboração de POP · Matriz RACI · Matriz de alçadas · Compras (P2P) · Indicadores de processo · Implantação de ERP · Gestão da mudança
