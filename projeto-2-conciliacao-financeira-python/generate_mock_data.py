"""
generate_mock_data.py — gera as planilhas fictícias do Projeto 2.

  data/lancamentos_erp.xlsx (+ .csv)   -> lançamentos financeiros registrados no ERP
  data/extrato_bancario.xlsx (+ .csv)  -> extrato da conta corrente no mesmo período

O volume simula uma rotina de ~R$ 800 mil/mês. Para testar o motor de conciliação,
são inseridas de propósito algumas exceções típicas de auditoria:
  * 1 lançamento DUPLICADO no ERP
  * 1 DIVERGÊNCIA DE VALOR (mesmo documento, valor diferente no banco)
  * 1 PENDÊNCIA NO BANCO (cheque emitido e ainda não compensado)
  * 2 PENDÊNCIAS NO ERP (tarifa bancária e estorno sem lançamento contábil)
Além disso, o banco registra com 0–3 dias de atraso e ~12% das linhas do extrato
vêm SEM número de documento (o motor precisa casar por valor + data).

Todos os nomes, documentos e valores são 100% fictícios. Semente fixa.
Uso:  python generate_mock_data.py
"""
from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEED = 2025
N_LANCAMENTOS = 750
COMPETENCIA = (2025, 3)          # março/2025
ALVO_VOLUME = 800_000.00         # volume financeiro total (entradas + saídas)

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"

FORNECEDORES = [
    "Alfa Suprimentos Ltda", "Beta Serviços Gerais ME", "Gama Transportes S.A.", "Delta Tecnologia Ltda",
    "Épsilon Manutenção Predial", "Zeta Papelaria Comercial", "Eta Energia Distribuidora", "Teta Limpeza e Conservação",
    "Iota Telecom S.A.", "Kappa Locação de Equipamentos", "Lambda Consultoria Contábil", "Mi Seguros Gerais",
    "Ni Alimentação Corporativa", "Ômicron Software ERP", "Pi Logística Integrada", "Rô Segurança Patrimonial",
]
CLIENTES = [
    "Cliente Aurora Comércio", "Cliente Boreal Indústria", "Cliente Cerrado Agro", "Cliente Dunas Varejo",
    "Cliente Estrela Distribuidora", "Cliente Farol Serviços", "Cliente Granito Construções", "Cliente Horizonte Saúde",
]
CATEGORIAS_DESPESA = {
    "Fornecedores - Materiais": (0.9, 2.2), "Serviços de Terceiros": (1.0, 2.6), "Fretes": (0.6, 1.4),
    "Utilidades (energia/telecom)": (0.8, 2.0), "Manutenção": (0.7, 1.8), "Software e Licenças": (0.8, 1.5),
    "Impostos e Taxas": (1.0, 3.0), "Folha - Benefícios": (1.2, 3.2),
}


def dias_uteis(ano: int, mes: int) -> list[date]:
    d = date(ano, mes, 1)
    dias = []
    while d.month == mes:
        if d.weekday() < 5:
            dias.append(d)
        d += timedelta(days=1)
    return dias


def proximo_dia_util(d: date, n: int) -> date:
    while n > 0 or d.weekday() >= 5:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def main() -> None:
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    dias = dias_uteis(*COMPETENCIA)

    # ---------- 1. Lançamentos do ERP
    erp = []
    for i in range(1, N_LANCAMENTOS + 1):
        credito = rng.random() < 0.30
        if credito:
            contraparte = rng.choice(CLIENTES)
            categoria = "Recebimento de Clientes"
            fator = rng.lognormvariate(0.6, 0.7)
            prefixo = "NFS"
        else:
            contraparte = rng.choice(FORNECEDORES)
            categoria = rng.choice(list(CATEGORIAS_DESPESA))
            lo, hi = CATEGORIAS_DESPESA[categoria]
            fator = rng.uniform(lo, hi) * rng.lognormvariate(0, 0.55)
            prefixo = rng.choice(["NF", "NF", "BOL", "FAT"])
        erp.append({
            "id_lancamento": f"ERP-{i:05d}",
            "data_lancamento": rng.choice(dias),
            "documento": f"{prefixo}-{rng.randint(100000, 999999)}",
            "contraparte": contraparte,
            "categoria": categoria,
            "tipo": "Crédito" if credito else "Débito",
            "valor_bruto": fator,
        })

    # escala para atingir o volume-alvo (~R$ 800 mil)
    escala = ALVO_VOLUME / sum(l["valor_bruto"] for l in erp)
    for l in erp:
        l["valor"] = round(l.pop("valor_bruto") * escala, 2)
        l["centro_custo"] = rng.choice(["CC-101", "CC-102", "CC-201", "CC-203", "CC-301", "CC-302"])
        l["status_erp"] = "Liquidado"

    # ---------- 2. Extrato bancário espelhando o ERP
    extrato = []
    for l in erp:
        dt = proximo_dia_util(l["data_lancamento"], rng.choice([0, 0, 0, 1, 1, 2, 3]))
        sem_doc = rng.random() < 0.12
        if l["tipo"] == "Crédito":
            hist = f"RECEBIMENTO PIX {l['contraparte'].upper()}"
            valor = l["valor"]
        else:
            hist = rng.choice(["PAG BOLETO", "TED ENVIADA", "PIX ENVIADO", "DEB AUTOMATICO"]) + f" {l['contraparte'].upper()}"
            valor = -l["valor"]
        extrato.append({
            "data_movimento": dt,
            "historico": hist if sem_doc else f"{hist} DOC {l['documento']}",
            "documento": "" if sem_doc else l["documento"],
            "valor": valor,
            "_ref": l["id_lancamento"],
        })

    # ---------- 3. Exceções propositais
    debitos = [l for l in erp if l["tipo"] == "Débito"]
    alvo_dup, alvo_div, alvo_pend = rng.sample(debitos, 3)

    # 3a. duplicidade: mesmo documento lançado 2x no ERP (só existe 1 saída no banco)
    dup = dict(alvo_dup)
    dup["id_lancamento"] = f"ERP-{N_LANCAMENTOS + 1:05d}"
    dup["data_lancamento"] = proximo_dia_util(alvo_dup["data_lancamento"], 1)
    erp.append(dup)

    # 3b. divergência de valor: banco debitou valor diferente (juros/multa por atraso)
    for e in extrato:
        if e["_ref"] == alvo_div["id_lancamento"]:
            e["valor"] = round(e["valor"] - 187.45, 2)
            e["documento"] = alvo_div["documento"]
            e["historico"] = f"PAG BOLETO C/ JUROS {alvo_div['contraparte'].upper()} DOC {alvo_div['documento']}"

    # 3c. pendência no banco: cheque emitido, ainda não compensado
    alvo_pend["documento"] = f"CHQ-{rng.randint(1000, 9999):06d}"
    alvo_pend["data_lancamento"] = dias[-1]
    alvo_pend["status_erp"] = "Emitido"
    extrato = [e for e in extrato if e["_ref"] != alvo_pend["id_lancamento"]]

    # 3d. pendências no ERP: movimentos que só existem no banco
    extrato.append({"data_movimento": dias[9], "historico": "TARIFA PACOTE DE SERVICOS", "documento": "",
                    "valor": -389.90, "_ref": None})
    extrato.append({"data_movimento": dias[15], "historico": "ESTORNO PIX NAO IDENTIFICADO", "documento": "",
                    "valor": 1250.00, "_ref": None})

    # ---------- 4. Montagem final
    df_erp = pd.DataFrame(erp).sort_values(["data_lancamento", "id_lancamento"]).reset_index(drop=True)
    df_erp = df_erp[["id_lancamento", "data_lancamento", "documento", "contraparte", "categoria",
                     "centro_custo", "tipo", "valor", "status_erp"]]

    df_ext = pd.DataFrame(extrato).drop(columns="_ref")
    df_ext = df_ext.sort_values(["data_movimento", "valor"]).reset_index(drop=True)
    saldo_inicial = 350_000.00
    df_ext["saldo"] = (saldo_inicial + df_ext["valor"].cumsum()).round(2)
    df_ext.insert(0, "id_extrato", [f"BCO-{i:05d}" for i in range(1, len(df_ext) + 1)])

    for df, nome in ((df_erp, "lancamentos_erp"), (df_ext, "extrato_bancario")):
        df.to_csv(DATA / f"{nome}.csv", index=False, sep=";", encoding="utf-8-sig", decimal=",")
        df.to_excel(DATA / f"{nome}.xlsx", index=False)

    vol = df_erp["valor"].sum()
    print(f"ERP:     {len(df_erp):>4} lançamentos · volume R$ {vol:,.2f}")
    print(f"Extrato: {len(df_ext):>4} movimentos  · {int((df_ext['documento'] == '').sum())} sem nº de documento")
    print(f"Arquivos gravados em {DATA}")


if __name__ == "__main__":
    main()
