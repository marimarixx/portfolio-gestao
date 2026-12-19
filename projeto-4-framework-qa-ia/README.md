# Framework de Garantia de Qualidade (QA) e Auditoria para Respostas de IA

**Período:** 2025 – 2026 · **Áreas:** Garantia de Qualidade · Auditoria · Análise de Dados · IA
**Ferramentas:** Rubricas de avaliação · Estatística de concordância (Kappa de Fleiss) · Python · HTML/JS · Chart.js

> ⚠️ **Framework 100% autoral e genérico.** Não contém diretrizes, dados, exemplos ou critérios proprietários de nenhuma empresa ou plataforma. As métricas do painel são **simuladas** com dados fictícios.

🔗 **Painel ao vivo:** [`index.html`](index.html) · 📘 **Rubrica completa:** [`rubrica_qa.md`](rubrica_qa.md) · 📊 **Base:** [`data/calibracao_sprints.csv`](data/calibracao_sprints.csv)

---

## 1. Problema

Avaliar respostas de IA e resultados de busca “no olho” gera notas inconsistentes: dois avaliadores olham a mesma resposta e chegam a vereditos diferentes. Sem um padrão comum, os dados de qualidade não servem para decisão.

## 2. Solução

Um framework com quatro peças:

| Peça | O que define |
|---|---|
| **Rubrica ponderada** | 5 dimensões — Precisão Factual (30%), Relevância (25%), Utilidade (20%), Segurança (15%), Clareza (10%) — com escala ancorada de 1 a 5 |
| **Falhas críticas (G1–G5)** | Situações que reprovam a resposta automaticamente (ex.: fabricação de fatos, exposição de dados pessoais) |
| **Taxonomia de falhas** | 18 códigos em 5 categorias (F, R, U, S, C) para análise de causa-raiz |
| **Calibração** | Amostra de 20% com dupla avaliação, Kappa de Fleiss, sessões de calibração e escalonamento de divergências |

Também cobre **edge cases** (perguntas ambíguas, premissas falsas, temas sensíveis ao tempo, pedidos parcialmente inadequados) com regras de desempate explícitas.

## 3. Painel de calibração (simulado)

12 sprints quinzenais (set/2025 a fev/2026), 6 → 8 avaliadores, 6.020 avaliações:

| Indicador | S01 | S12 | Variação |
|---|---:|---:|---:|
| Kappa de Fleiss | 0,47 (moderada) | 0,84 (quase perfeita) | +0,37 |
| Concordância entre avaliadores | 70,1% | 91,4% | +21,3 p.p. |
| Taxa de respostas com falha | 17,3% | 5,2% | **−70%** |
| Tempo médio por avaliação | 7,9 min | 5,1 min | −35% |

**Recursos do painel:** filtro por intervalo de sprints, seleção das categorias de falha, 5 KPIs, 4 gráficos (concordância/κ com marcação das sessões de calibração, taxa de falhas, falhas por categoria empilhadas e radar de nota média por dimensão) e tabela por sprint.

## 4. Como executar

```bash
# regerar a base fictícia (opcional)
python scripts/gerar_calibracao.py

# abrir index.html no navegador, ou servir a pasta do portfólio:
python -m http.server 8000   # http://localhost:8000/projeto-4-framework-qa-ia/
```

## 5. Competências demonstradas

Garantia de qualidade (QA) · Desenho de rubricas e critérios de aceite · Auditoria de conteúdo · Avaliação de IA e de relevância de busca · Estatística de concordância (Kappa) · Análise de causa-raiz · Indicadores de qualidade · Visualização de dados
