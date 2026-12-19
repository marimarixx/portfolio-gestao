# Portfólio · Gestão Administrativa • Operações • Finanças • Processos & Dados

![Capa](assets/linkedin-banner.png)

🌐 **Site ao vivo / Live site:** https://marimarixx.github.io/portfolio-gestao/

🇧🇷 [Português](#-português) · 🇺🇸 [English](#-english)

---

## 🇧🇷 Português

Portfólio com **4 estudos de caso** que unem gestão administrativa e financeira com análise de dados e automação.
Formação: **Bacharelado em Administração** (Unitri, 2020–2024) · **Sistemas de Informação** (Uniube, 2025–2028, em curso).

> ⚠️ **Todos os dados são 100% fictícios e anonimizados**, criados para demonstrar metodologia sem expor informações corporativas.

| # | Projeto | Período | Destaques (simulados) | Tecnologias |
|---|---|---|---|---|
| 1 | [Painel Executivo de Controle Orçamentário, Custos e SLAs](projeto-1-painel-orcamentario-slas/) | 2025 – 2026 | R$ 1,5 mi monitorados · −12% custos · +18 p.p. SLA | HTML/JS, Chart.js, Power BI (DAX), Python |
| 2 | [Automação de Conciliação Financeira e Auditoria de Despesas](projeto-2-conciliacao-financeira-python/) | 2025 | 99,6% conciliado · 5/5 exceções detectadas · relatório Excel | Python, pandas, openpyxl |
| 3 | [Redesenho de Processos: As-Is vs. To-Be + POP](projeto-3-redesenho-processos-bpm/) | 2024 | −25% tempo de ciclo · +20% eficiência · POP + RACI | Mermaid, HTML/CSS (print) |
| 4 | [Framework de QA e Auditoria para Respostas de IA](projeto-4-framework-qa-ia/) | 2025 – 2026 | κ 0,47 → 0,84 · −70% falhas · rubrica em 5 dimensões | HTML/JS, Chart.js, Python |

### Estrutura

```
├── index.html                          página inicial do portfólio
├── assets/
│   ├── css/base.css                    identidade visual (azul-marinho #162F54)
│   ├── js/links.js                     links de .md → visualização no GitHub
│   ├── linkedin-banner.html|svg|png    capa do LinkedIn 1584 × 396 px
├── linkedin_projetos_textos.md         textos PT/EN + 3 posts para o LinkedIn
├── projeto-1-painel-orcamentario-slas/ dashboard, CSV, DAX, estudo de caso
├── projeto-2-conciliacao-financeira-python/  scripts, planilhas, relatório
├── projeto-3-redesenho-processos-bpm/  As-Is/To-Be, POP, RACI (imprimível)
└── projeto-4-framework-qa-ia/          rubrica, taxonomia, painel de calibração
```

### Como executar localmente

```bash
# servir o portfólio (os dashboards também abrem direto no navegador)
python -m http.server 8000
# acesse http://localhost:8000

# Projeto 2 — conciliação em Python
cd projeto-2-conciliacao-financeira-python
pip install -r requirements.txt
python generate_mock_data.py
python reconciler.py          # gera output/relatorio_auditoria.xlsx

# (opcional) regerar as bases fictícias dos projetos 1 e 4
python projeto-1-painel-orcamentario-slas/scripts/gerar_dados.py
python projeto-4-framework-qa-ia/scripts/gerar_calibracao.py
```

### Publicar no GitHub Pages (≈ 3 minutos)

1. Em [github.com/new](https://github.com/new), crie o repositório **`portfolio-gestao`** como **Public**, sem README/licença.
2. No terminal, dentro desta pasta:
   ```bash
   git remote add origin https://github.com/marimarixx/portfolio-gestao.git
   git push -u origin main
   ```
3. No repositório: **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main` / `(root)` → Save**.
4. Aguarde 1–2 min (aba **Actions** mostra o deploy). Links ao vivo:
   - Portfólio: `https://marimarixx.github.io/portfolio-gestao/`
   - Projeto 1: `…/portfolio-gestao/projeto-1-painel-orcamentario-slas/`
   - Projeto 2: `…/portfolio-gestao/projeto-2-conciliacao-financeira-python/`
   - Projeto 3: `…/portfolio-gestao/projeto-3-redesenho-processos-bpm/`
   - Projeto 4: `…/portfolio-gestao/projeto-4-framework-qa-ia/`

O arquivo `.nojekyll` faz o GitHub Pages servir os arquivos como estão. Nos HTMLs, os links para arquivos `.md`/`.py` abrem automaticamente a visualização formatada no GitHub.

---

## 🇺🇸 English

A portfolio of **4 case studies** combining business administration and finance with data analysis and automation.
Education: **B.A. in Business Administration** (Unitri, 2020–2024) · **Information Systems** (Uniube, 2025–2028, in progress).

> ⚠️ **All data is 100% fictitious and anonymized**, created to demonstrate methodology without exposing any corporate information. Project pages are written in Portuguese.

| # | Project | Period | Highlights (simulated) | Stack |
|---|---|---|---|---|
| 1 | [Executive Dashboard for Budget Control, Costs and SLAs](projeto-1-painel-orcamentario-slas/) | 2025 – 2026 | BRL 1.5M tracked · −12% costs · +18 p.p. SLA | HTML/JS, Chart.js, Power BI (DAX), Python |
| 2 | [Financial Reconciliation Automation and Expense Audit](projeto-2-conciliacao-financeira-python/) | 2025 | 99.6% auto-reconciled · 5/5 exceptions flagged · Excel report | Python, pandas, openpyxl |
| 3 | [Process Redesign: As-Is vs. To-Be + SOP](projeto-3-redesenho-processos-bpm/) | 2024 | −25% cycle time · +20% efficiency · SOP + RACI | Mermaid, HTML/CSS (print) |
| 4 | [QA and Audit Framework for AI Responses](projeto-4-framework-qa-ia/) | 2025 – 2026 | κ 0.47 → 0.84 · −70% failures · 5-dimension rubric | HTML/JS, Chart.js, Python |

### Run locally

```bash
python -m http.server 8000                      # open http://localhost:8000
cd projeto-2-conciliacao-financeira-python
pip install -r requirements.txt
python generate_mock_data.py && python reconciler.py
```

### Deploy to GitHub Pages

Create a public repo named `portfolio-gestao`, push the `main` branch, then go to **Settings → Pages → Deploy from a branch → `main` / root**. The site will be live at `https://YOUR-USER.github.io/portfolio-gestao/`.
