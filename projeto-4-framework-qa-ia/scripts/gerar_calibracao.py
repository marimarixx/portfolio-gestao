"""
Gera a base fictícia de calibração do Projeto 4 — Framework de QA para respostas de IA.

Saídas:
  data/calibracao_sprints.csv  -> 12 sprints de avaliação (para Excel / Power BI)
  data/calibracao_sprints.js   -> mesma base, carregada pelo painel HTML

Simula um time de avaliadores aplicando a rubrica (rubrica_qa.md) ao longo de 12 sprints
quinzenais: a concordância entre avaliadores sobe com as sessões de calibração e a taxa de
respostas com falha cai à medida que os achados retroalimentam o produto avaliado.
Dados 100% fictícios e genéricos. Semente fixa.
Uso:  python scripts/gerar_calibracao.py
"""
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)
rng = random.Random(42)

N = 12
inicio = date(2025, 9, 1)
CATEG = ["factual", "relevancia", "utilidade", "seguranca", "clareza"]
# participação de cada categoria nas falhas (início -> fim)
MIX_INI = {"factual": 0.34, "relevancia": 0.24, "utilidade": 0.20, "seguranca": 0.08, "clareza": 0.14}
MIX_FIM = {"factual": 0.30, "relevancia": 0.20, "utilidade": 0.26, "seguranca": 0.04, "clareza": 0.20}
NOTA_INI = {"factual": 3.4, "relevancia": 3.6, "utilidade": 3.3, "seguranca": 4.1, "clareza": 3.7}
NOTA_FIM = {"factual": 4.3, "relevancia": 4.4, "utilidade": 4.1, "seguranca": 4.7, "clareza": 4.4}


def lerp(a, b, t):
    return a + (b - a) * t


linhas = []
for s in range(N):
    t = s / (N - 1)
    suave = 1 - (1 - t) ** 1.6          # melhora rápida no início, estabiliza no fim
    avaliacoes = int(round(lerp(380, 620, t) + rng.uniform(-25, 25)))
    concord = lerp(71.0, 91.5, suave) + rng.uniform(-1.0, 1.0)
    kappa = lerp(0.48, 0.84, suave) + rng.uniform(-0.015, 0.015)
    taxa_falha = lerp(17.5, 5.2, suave) + rng.uniform(-0.5, 0.5)
    n_falhas = int(round(avaliacoes * taxa_falha / 100))
    mix = {c: lerp(MIX_INI[c], MIX_FIM[c], t) * rng.uniform(0.9, 1.1) for c in CATEG}
    tot = sum(mix.values())
    falhas = {c: int(round(n_falhas * mix[c] / tot)) for c in CATEG}
    falhas["factual"] += n_falhas - sum(falhas.values())   # fecha a soma
    linha = {
        "sprint": f"S{s + 1:02d}",
        "data_inicio": (inicio + timedelta(days=14 * s)).isoformat(),
        "avaliadores": 6 if s < 4 else 8,
        "avaliacoes": avaliacoes,
        "itens_dupla_avaliacao": int(round(avaliacoes * 0.20)),
        "concordancia_pct": round(concord, 1),
        "kappa_fleiss": round(kappa, 3),
        "respostas_com_falha": n_falhas,
        "taxa_falha_pct": round(n_falhas / avaliacoes * 100, 2),
        **{f"falhas_{c}": falhas[c] for c in CATEG},
        **{f"nota_{c}": round(lerp(NOTA_INI[c], NOTA_FIM[c], suave) + rng.uniform(-0.06, 0.06), 2) for c in CATEG},
        "tempo_medio_min": round(lerp(7.8, 5.1, suave) + rng.uniform(-0.2, 0.2), 1),
        "casos_escalados": int(round(lerp(24, 6, suave) + rng.uniform(-2, 2))),
        "sessao_calibracao": "sim" if s in (0, 1, 2, 4, 7, 10) else "não",
    }
    linhas.append(linha)

campos = list(linhas[0].keys())
with open(DATA / "calibracao_sprints.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
    w.writeheader()
    w.writerows(linhas)
with open(DATA / "calibracao_sprints.js", "w", encoding="utf-8") as f:
    f.write("// Gerado por scripts/gerar_calibracao.py — dados 100% fictícios\nwindow.CALIBRACAO = ")
    json.dump(linhas, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";\n")

a, z = linhas[0], linhas[-1]
print(f"Sprints: {len(linhas)} · avaliações: {sum(l['avaliacoes'] for l in linhas):,}")
print(f"Concordância: {a['concordancia_pct']}% -> {z['concordancia_pct']}%")
print(f"Kappa (Fleiss): {a['kappa_fleiss']} -> {z['kappa_fleiss']}")
print(f"Taxa de falha: {a['taxa_falha_pct']}% -> {z['taxa_falha_pct']}% "
      f"({(z['taxa_falha_pct'] / a['taxa_falha_pct'] - 1) * 100:+.0f}%)")
