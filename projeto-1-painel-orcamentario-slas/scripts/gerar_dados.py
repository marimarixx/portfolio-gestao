"""
Gera a base fictícia do Projeto 1 — Controle Orçamentário, Custos e SLAs.

Saídas:
  data/orcamento_slas.csv  -> base tabular (para Excel / Power BI)
  data/orcamento_slas.js   -> mesma base, carregada pelo dashboard (funciona offline e no GitHub Pages)

Todos os valores são 100% fictícios. Semente fixa = resultado reproduzível.
Uso:  python scripts/gerar_dados.py
"""
import csv
import json
import random
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)

rng = random.Random(2025)

MESES = ["2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12",
         "2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]

# unidade, código, centro de custo, orçamento anual (R$), chamados/mês (média)
CENTROS = [
    ("Administrativo", "CC-101", "Pessoal administrativo",      300_000, 45),
    ("Administrativo", "CC-102", "Materiais e escritório",       60_000, 70),
    ("Administrativo", "CC-103", "Serviços de terceiros",       140_000, 38),
    ("Compras",        "CC-201", "Equipe de compras",           260_000, 95),
    ("Compras",        "CC-202", "Sistemas e licenças (ERP)",    90_000, 30),
    ("Compras",        "CC-203", "Fretes e logística",          150_000, 60),
    ("Facilities",     "CC-301", "Manutenção predial",          200_000, 85),
    ("Facilities",     "CC-302", "Energia e utilidades",        180_000, 25),
    ("Facilities",     "CC-303", "Limpeza e conservação",       120_000, 55),
]

# Sazonalidade leve do orçamento (soma = 12)
SAZ = [1.00, 1.00, 0.98, 1.00, 1.02, 1.06, 0.96, 0.98, 1.00, 1.00, 1.00, 1.00]
SAZ = [s * 12 / sum(SAZ) for s in SAZ]

# Trajetória do realizado/orçado no total da operação: começa acima do orçamento
# e converge para baixo dele após as ações de controle (renegociação, ERP, etc.)
FATOR_MES = [1.065, 1.058, 1.050, 1.030, 1.012, 0.995,
             0.975, 0.958, 0.944, 0.932, 0.924, 0.917]

# Cumprimento de SLA (% de chamados no prazo) no total: +18 p.p. em 12 meses
SLA_MES = [0.741, 0.752, 0.768, 0.785, 0.800, 0.818,
           0.835, 0.852, 0.868, 0.885, 0.902, 0.920]
META_SLA = 0.90

# Viés estrutural por centro de custo (alguns estouram o orçamento, outros economizam)
VIES = {"CC-302": 0.075, "CC-203": 0.055, "CC-102": 0.03,
        "CC-201": -0.035, "CC-101": -0.02, "CC-301": -0.03}

linhas = []
for m, mes in enumerate(MESES):
    brutos = []
    for unidade, cod, nome, anual, cham in CENTROS:
        orcado = round(anual / 12 * SAZ[m] / 100) * 100
        ruido = rng.uniform(-0.035, 0.035)
        brutos.append([unidade, cod, nome, orcado, FATOR_MES[m] + VIES.get(cod, 0) + ruido, cham])
    # reescala para que o total do mês siga exatamente FATOR_MES
    tot_orc = sum(b[3] for b in brutos)
    tot_real = sum(b[3] * b[4] for b in brutos)
    ajuste = FATOR_MES[m] * tot_orc / tot_real
    for unidade, cod, nome, orcado, fator, cham in brutos:
        realizado = round(orcado * fator * ajuste, 2)
        total = max(10, int(round(cham * rng.uniform(0.85, 1.15))))
        taxa = min(0.99, max(0.55, SLA_MES[m] + rng.uniform(-0.03, 0.03)))
        no_prazo = int(round(total * taxa))
        linhas.append({
            "mes": mes,
            "unidade": unidade,
            "cod_centro_custo": cod,
            "centro_custo": nome,
            "orcado": orcado,
            "realizado": realizado,
            "desvio": round(realizado - orcado, 2),
            "desvio_pct": round((realizado - orcado) / orcado * 100, 2),
            "chamados_total": total,
            "chamados_no_prazo": no_prazo,
            "sla_cumprido_pct": round(no_prazo / total * 100, 2),
            "meta_sla_pct": META_SLA * 100,
        })

campos = list(linhas[0].keys())
with open(DATA / "orcamento_slas.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
    w.writeheader()
    w.writerows(linhas)

with open(DATA / "orcamento_slas.js", "w", encoding="utf-8") as f:
    f.write("// Gerado por scripts/gerar_dados.py — dados 100% fictícios\n")
    f.write("window.ORCAMENTO_SLAS = ")
    json.dump(linhas, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";\n")

# ---- Conferência dos números-chave
def soma(campo, filtro):
    return sum(l[campo] for l in linhas if filtro(l))

orc = soma("orcado", lambda l: True)
real = soma("realizado", lambda l: True)
q1 = soma("realizado", lambda l: l["mes"] in MESES[:3])
q4 = soma("realizado", lambda l: l["mes"] in MESES[-3:])
def sla(mes):
    return soma("chamados_no_prazo", lambda l: l["mes"] == mes) / soma("chamados_total", lambda l: l["mes"] == mes) * 100

print(f"Linhas: {len(linhas)}")
print(f"Orçado anual:     R$ {orc:,.2f}")
print(f"Realizado anual:  R$ {real:,.2f}  ({(real/orc-1)*100:+.1f}% vs orçado)")
print(f"Custo trimestral: {(q4/q1-1)*100:+.1f}% (últimos 3 meses vs 3 primeiros)")
print(f"SLA: {sla(MESES[0]):.1f}% -> {sla(MESES[-1]):.1f}% ({sla(MESES[-1]) - sla(MESES[0]):+.1f} p.p.)")
