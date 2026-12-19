# Painel Executivo de Controle Orçamentário, Custos e SLAs

**Período:** 2025 – 2026 · **Áreas:** Gestão Administrativa · Finanças · Operações · Análise de Dados
**Ferramentas:** Excel · Power BI (DAX) · HTML/CSS/JavaScript · Chart.js · Python (geração da base)

> ⚠️ **Dados 100% fictícios e anonimizados.** Este estudo de caso reproduz uma metodologia de trabalho; nenhum número, nome de centro de custo ou informação corporativa real foi utilizado.

🔗 **Dashboard ao vivo:** [`index.html`](index.html) · 📊 **Base:** [`data/orcamento_slas.csv`](data/orcamento_slas.csv) · 🧮 **Réplica Power BI:** [`dax_powerbi.md`](dax_powerbi.md)

---

## 1. Contexto

Uma operação administrativa com **3 unidades internas** — **Administrativo, Compras e Facilities** — e **orçamento anual de ~R$ 1,5 milhão** distribuído em **9 centros de custo** precisava de uma visão única para:

- acompanhar **Orçado x Realizado** mês a mês;
- localizar rapidamente **quais centros de custo estavam desviando** e em quanto;
- medir o **cumprimento de SLAs** dos chamados internos (compras, manutenção, suprimentos, etc.).

Antes do painel, o acompanhamento era feito em planilhas isoladas por unidade, consolidadas manualmente no fechamento — o que atrasava decisões e escondia tendências.

## 2. Objetivo

Construir um painel executivo, de leitura em menos de 1 minuto, que respondesse a três perguntas:

1. **Estamos dentro do orçamento?** (execução orçamentária e desvio)
2. **Onde está o desvio?** (centros de custo acima/abaixo do orçado)
3. **O serviço interno está melhorando?** (SLA no prazo vs. meta de 90%)

## 3. Base de dados

| Campo | Descrição |
|---|---|
| `mes` | Competência (jul/2025 a jun/2026) |
| `unidade` | Administrativo, Compras ou Facilities |
| `cod_centro_custo` / `centro_custo` | 9 centros de custo (CC-101 a CC-303) |
| `orcado` / `realizado` | Valores mensais em R$ |
| `desvio` / `desvio_pct` | Realizado − Orçado (R$ e %) |
| `chamados_total` / `chamados_no_prazo` | Volume de chamados e quantos cumpriram o SLA |
| `sla_cumprido_pct` / `meta_sla_pct` | % no prazo e meta (90%) |

108 linhas (12 meses × 9 centros de custo). A base é gerada de forma reproduzível por [`scripts/gerar_dados.py`](scripts/gerar_dados.py) (semente fixa), que também cria `data/orcamento_slas.js`, usado pelo dashboard.

## 4. O que o painel mostra

- **Filtros funcionais** por unidade e por intervalo de meses — todos os cards, gráficos e a tabela recalculam.
- **5 KPIs no topo:** Orçado, Realizado (% de execução), Desvio orçamentário, Redução de custo operacional (média dos 3 últimos meses vs. 3 primeiros) e Evolução do SLA (p.p.).
- **4 gráficos interativos (Chart.js):**
  1. Orçado x Realizado mensal + linha de % de execução;
  2. Desvio por centro de custo (verde = economia, vermelho = estouro);
  3. Cumprimento de SLA por unidade vs. meta de 90%;
  4. Composição do custo realizado (por unidade ou por centro de custo).
- **Tabela de detalhamento** por centro de custo, com totais.

## 5. Resultados (simulados)

| Indicador | Início (jul/25) | Fim (jun/26) | Variação |
|---|---|---|---|
| Custo operacional médio mensal (trimestre) | R$ 131,4 mil | R$ 115,6 mil | **−12,0%** |
| Execução orçamentária no ano | — | 98,8% | **R$ 17,4 mil abaixo do orçado** |
| Chamados atendidos no prazo (SLA) | 74,6% | 92,6% | **+18,0 p.p.** (meta de 90% superada) |

**Leitura executiva:**
- A operação começou o ciclo **~6% acima do orçado** e terminou **~8% abaixo**, fechando o ano dentro do orçamento.
- Os estouros se concentram em **Energia e utilidades (+6,3%)** e **Fretes e logística (+4,8%)** — itens indexados a tarifas e combustível, que pedem renegociação contratual e revisão de rotas, e não corte linear.
- **Equipe de compras (−5,9%)** e **Manutenção predial (−3,6%)** puxaram a economia, coerente com a padronização de cotações e a manutenção preventiva.
- O SLA cruzou a meta de 90% no penúltimo mês, após a centralização da abertura de chamados.

## 6. Ações de gestão simuladas no ciclo

1. Rotina mensal de **análise de desvios** com os responsáveis por centro de custo (limiar de ±5%).
2. **Renegociação** de contratos de terceiros e padronização de cotações (mín. 3 fornecedores).
3. **Centralização dos chamados** internos com prazos por tipo de demanda e fila única.
4. Migração das aprovações para o **ERP**, eliminando planilhas paralelas.

## 7. Como executar

```bash
# (opcional) regerar a base fictícia
python scripts/gerar_dados.py

# abrir o painel — basta abrir index.html no navegador,
# ou servir a pasta do portfólio:
python -m http.server 8000   # depois acesse http://localhost:8000/projeto-1-painel-orcamentario-slas/
```

Para Power BI: importe `data/orcamento_slas.csv` (separador `;`, UTF-8) e siga [`dax_powerbi.md`](dax_powerbi.md).

## 8. Competências demonstradas

Controle orçamentário · Análise de variações (Orçado x Realizado) · Gestão de custos · Indicadores de desempenho (KPIs/SLAs) · Visualização de dados · Modelagem de dados · DAX · JavaScript · Comunicação executiva
