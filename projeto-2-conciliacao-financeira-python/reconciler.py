"""
reconciler.py — motor de conciliação bancária e auditoria de despesas.

Cruza os lançamentos do ERP com o extrato bancário e classifica cada item:

  Regra 0  Duplicidade ............ mesmo documento + contraparte + valor lançado 2x no ERP
  Regra 1  Conciliado (doc+valor) . documento e valor iguais, data dentro da tolerância
  Regra 2  Divergência de valor ... mesmo documento, valor diferente
  Regra 3  Conciliado (valor+data)  sem documento no banco: valor exato + data ± tolerância
                                     (1 para 1, escolhendo a data mais próxima)
  Sobra ERP   -> Pendente no banco   (lançado no ERP, não saiu/entrou na conta)
  Sobra banco -> Pendente no ERP     (movimentou a conta, sem registro no ERP)

Saídas:
  output/relatorio_auditoria.xlsx  (Resumo Executivo · Conciliados · Divergências)
  output/divergencias.csv

Uso:  python reconciler.py [--tolerancia-dias 3]
"""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
OUT = BASE / "output"

NAVY = "162F54"
SLATE = "64748B"
LIGHT = "E6ECF5"


# --------------------------------------------------------------------------- carga
def carregar() -> tuple[pd.DataFrame, pd.DataFrame]:
    erp = pd.read_excel(DATA / "lancamentos_erp.xlsx", dtype={"documento": str})
    ext = pd.read_excel(DATA / "extrato_bancario.xlsx", dtype={"documento": str})
    erp["data_lancamento"] = pd.to_datetime(erp["data_lancamento"])
    ext["data_movimento"] = pd.to_datetime(ext["data_movimento"])
    ext["documento"] = ext["documento"].fillna("").str.strip()
    erp["documento"] = erp["documento"].fillna("").str.strip()
    # valor com sinal no ERP (débito = saída) para comparar com o extrato
    erp["valor_assinado"] = erp.apply(lambda r: -r["valor"] if r["tipo"] == "Débito" else r["valor"], axis=1).round(2)
    ext["valor"] = ext["valor"].round(2)
    # chaves em centavos (evita erro de ponto flutuante)
    erp["_cent"] = (erp["valor_assinado"] * 100).round().astype("int64")
    ext["_cent"] = (ext["valor"] * 100).round().astype("int64")
    return erp, ext


# --------------------------------------------------------------------------- motor
def conciliar(erp: pd.DataFrame, ext: pd.DataFrame, tol_dias: int = 3) -> dict[str, pd.DataFrame]:
    erp = erp.copy()
    ext = ext.copy()
    erp["status"], erp["regra"], erp["id_extrato"] = "", "", ""
    ext["usado"] = False

    # Regra 0 — duplicidades no ERP (mantém a 1ª ocorrência para conciliar)
    chave_dup = ["documento", "contraparte", "_cent"]
    dup_mask = erp.duplicated(subset=chave_dup, keep="first")
    erp.loc[dup_mask, ["status", "regra"]] = ["Duplicidade", "R0 · documento+contraparte+valor repetidos"]
    erp.loc[dup_mask, "id_extrato"] = erp.loc[dup_mask].apply(
        lambda r: erp[(~dup_mask) & (erp["documento"] == r["documento"]) & (erp["_cent"] == r["_cent"])]["id_lancamento"].iloc[0],
        axis=1)  # aponta para o lançamento original

    def casa(idx_erp: int, idx_ext: int, status: str, regra: str) -> None:
        erp.at[idx_erp, "status"] = status
        erp.at[idx_erp, "regra"] = regra
        erp.at[idx_erp, "id_extrato"] = ext.at[idx_ext, "id_extrato"]
        ext.at[idx_ext, "usado"] = True

    # Regra 1 — documento + valor (+ tolerância de data)
    ext_por_doc = {}
    for i, r in ext[ext["documento"] != ""].iterrows():
        ext_por_doc.setdefault(r["documento"], []).append(i)
    for i, r in erp[erp["status"] == ""].iterrows():
        for j in ext_por_doc.get(r["documento"], []):
            if ext.at[j, "usado"]:
                continue
            delta = abs((ext.at[j, "data_movimento"] - r["data_lancamento"]).days)
            if ext.at[j, "_cent"] == r["_cent"] and delta <= tol_dias + 2:  # +2 cobre fim de semana
                casa(i, j, "Conciliado", "R1 · documento + valor")
                break

    # Regra 2 — mesmo documento, valor diferente
    for i, r in erp[erp["status"] == ""].iterrows():
        for j in ext_por_doc.get(r["documento"], []):
            if not ext.at[j, "usado"] and ext.at[j, "_cent"] != r["_cent"]:
                casa(i, j, "Divergência de valor", "R2 · documento igual, valor diferente")
                break

    # Regra 3 — valor exato + janela de datas (para extrato sem documento)
    livres = ext[~ext["usado"]]
    ext_por_valor = {}
    for j, r in livres.iterrows():
        ext_por_valor.setdefault(r["_cent"], []).append(j)
    for i, r in erp[erp["status"] == ""].sort_values("data_lancamento").iterrows():
        candidatos = []
        for j in ext_por_valor.get(r["_cent"], []):
            if ext.at[j, "usado"]:
                continue
            delta = (ext.at[j, "data_movimento"] - r["data_lancamento"]).days
            if -1 <= delta <= tol_dias + 2:
                candidatos.append((abs(delta), j))
        if candidatos:
            casa(i, min(candidatos)[1], "Conciliado", "R3 · valor + data (sem documento no banco)")

    # Sobras
    erp.loc[erp["status"] == "", ["status", "regra"]] = ["Pendente no banco", "Sem movimento bancário correspondente"]
    pend_ext = ext[~ext["usado"]].copy()

    # ---------- tabelas de saída
    ext_idx = ext.set_index("id_extrato")
    conc = erp[erp["status"] == "Conciliado"].copy()
    conc["data_banco"] = conc["id_extrato"].map(ext_idx["data_movimento"])
    conc["historico_banco"] = conc["id_extrato"].map(ext_idx["historico"])
    conc["dias_compensacao"] = (conc["data_banco"] - conc["data_lancamento"]).dt.days
    conciliados = conc[["id_lancamento", "data_lancamento", "documento", "contraparte", "categoria", "tipo", "valor",
                        "id_extrato", "data_banco", "historico_banco", "dias_compensacao", "regra"]]

    div_rows = []
    for _, r in erp[erp["status"] != "Conciliado"].iterrows():
        valor_banco = None
        if r["status"] == "Divergência de valor":
            valor_banco = abs(ext_idx.at[r["id_extrato"], "valor"])
        dif = None if valor_banco is None else round(valor_banco - r["valor"], 2)
        acao = {
            "Duplicidade": "Estornar o lançamento em duplicidade no ERP e bloquear novo pagamento do documento.",
            "Divergência de valor": "Validar juros/multa com o fornecedor e ajustar o lançamento (conta de encargos financeiros).",
            "Pendente no banco": "Acompanhar compensação; se > 30 dias, contatar o favorecido e avaliar cancelamento.",
        }[r["status"]]
        div_rows.append({
            "origem": "ERP", "tipo_ocorrencia": r["status"], "id": r["id_lancamento"],
            "data": r["data_lancamento"], "documento": r["documento"], "contraparte": r["contraparte"],
            "valor_erp": r["valor"], "valor_banco": valor_banco, "diferenca": dif,
            "referencia": r["id_extrato"], "regra": r["regra"], "acao_recomendada": acao,
        })
    for _, r in pend_ext.iterrows():
        div_rows.append({
            "origem": "Banco", "tipo_ocorrencia": "Pendente no ERP", "id": r["id_extrato"],
            "data": r["data_movimento"], "documento": r["documento"], "contraparte": r["historico"],
            "valor_erp": None, "valor_banco": abs(r["valor"]), "diferenca": None, "referencia": "",
            "regra": "Movimento bancário sem lançamento no ERP",
            "acao_recomendada": "Registrar no ERP (tarifa/estorno) com documento-suporte e aprovação do gestor.",
        })
    divergencias = pd.DataFrame(div_rows)

    return {"erp": erp, "extrato": ext, "conciliados": conciliados, "divergencias": divergencias}


# --------------------------------------------------------------------------- resumo
def resumo(res: dict[str, pd.DataFrame]) -> tuple[list[tuple[str, object, str]], pd.DataFrame]:
    erp, ext, div = res["erp"], res["extrato"], res["divergencias"]
    n_erp, n_conc = len(erp), int((erp["status"] == "Conciliado").sum())
    vol_erp = erp["valor"].sum()
    vol_conc = erp.loc[erp["status"] == "Conciliado", "valor"].sum()
    vol_exc = div["valor_erp"].fillna(div["valor_banco"]).sum() if len(div) else 0.0
    regra_counts = res["conciliados"]["regra"].value_counts()

    kpis = [
        ("Lançamentos no ERP", n_erp, "int"),
        ("Movimentos no extrato", len(ext), "int"),
        ("Lançamentos conciliados", n_conc, "int"),
        ("Taxa de conciliação (quantidade)", n_conc / n_erp, "pct"),
        ("Volume financeiro analisado (ERP)", vol_erp, "brl"),
        ("Volume conciliado", vol_conc, "brl"),
        ("Taxa de conciliação (valor)", vol_conc / vol_erp, "pct"),
        ("Exceções para tratativa", len(div), "int"),
        ("Valor envolvido nas exceções", vol_exc, "brl"),
        ("Conciliados por documento + valor (R1)", int(regra_counts.filter(like="R1").sum()), "int"),
        ("Conciliados por valor + data (R3)", int(regra_counts.filter(like="R3").sum()), "int"),
        ("Prazo médio de compensação (dias)", res["conciliados"]["dias_compensacao"].mean(), "dec"),
    ]
    por_tipo = (div.assign(valor=div["valor_erp"].fillna(div["valor_banco"]))
                .groupby("tipo_ocorrencia", as_index=False)
                .agg(quantidade=("id", "count"), valor=("valor", "sum"))
                .sort_values("valor", ascending=False)) if len(div) else pd.DataFrame()
    return kpis, por_tipo


# --------------------------------------------------------------------------- Excel
def exportar(res: dict[str, pd.DataFrame], kpis, por_tipo: pd.DataFrame, destino: Path) -> None:
    destino.parent.mkdir(exist_ok=True)
    conc = res["conciliados"].copy()
    div = res["divergencias"].copy()
    for df in (conc, div):
        for c in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[c]):
                df[c] = df[c].dt.date

    with pd.ExcelWriter(destino, engine="openpyxl") as xw:
        pd.DataFrame().to_excel(xw, sheet_name="Resumo Executivo", index=False)
        conc.to_excel(xw, sheet_name="Conciliados", index=False)
        div.to_excel(xw, sheet_name="Divergências", index=False)

    wb = load_workbook(destino)
    hdr_fill = PatternFill("solid", fgColor=NAVY)
    hdr_font = Font(bold=True, color="FFFFFF")
    thin = Side(style="thin", color="D5DCE6")
    brl = 'R$ #,##0.00;[Red]-R$ #,##0.00'

    # --- Resumo Executivo
    ws = wb["Resumo Executivo"]
    ws.sheet_view.showGridLines = False
    ws["B2"] = "Relatório de Auditoria — Conciliação Bancária"
    ws["B2"].font = Font(bold=True, size=16, color=NAVY)
    periodo = f"{res['erp']['data_lancamento'].min():%d/%m/%Y} a {res['erp']['data_lancamento'].max():%d/%m/%Y}"
    ws["B3"] = f"Competência: {periodo} · Gerado em {datetime.now():%d/%m/%Y %H:%M} · Dados 100% fictícios"
    ws["B3"].font = Font(italic=True, color=SLATE)
    ws["B5"], ws["C5"] = "Indicador", "Valor"
    for c in ("B5", "C5"):
        ws[c].fill, ws[c].font = hdr_fill, hdr_font
    for k, (nome, val, fmt) in enumerate(kpis, start=6):
        ws.cell(k, 2, nome).border = Border(bottom=thin)
        cel = ws.cell(k, 3, float(val) if fmt != "int" else int(val))
        cel.border = Border(bottom=thin)
        cel.alignment = Alignment(horizontal="right")
        cel.number_format = {"int": "#,##0", "pct": "0.00%", "brl": brl, "dec": "0.0"}[fmt]
        if nome.startswith("Taxa de conciliação"):
            ws.cell(k, 2).font = Font(bold=True, color=NAVY)
            cel.font = Font(bold=True, color=NAVY, size=12)
    lin = 6 + len(kpis) + 2
    ws.cell(lin, 2, "Exceções por tipo").font = Font(bold=True, size=12, color=NAVY)
    for col, h in enumerate(["Tipo de ocorrência", "Quantidade", "Valor (R$)"], start=2):
        c = ws.cell(lin + 1, col, h)
        c.fill, c.font = hdr_fill, hdr_font
    for k, r in enumerate(por_tipo.itertuples(index=False), start=lin + 2):
        ws.cell(k, 2, r.tipo_ocorrencia)
        ws.cell(k, 3, int(r.quantidade))
        ws.cell(k, 4, float(r.valor)).number_format = brl
    nota = lin + 3 + len(por_tipo)
    ws.cell(nota, 2, "Regras: R0 duplicidade · R1 documento+valor · R2 divergência de valor · "
                     "R3 valor+data (tolerância de dias úteis) · sobras = pendências.").font = Font(italic=True, color=SLATE)
    ws.column_dimensions["A"].width = 3
    ws.column_dimensions["B"].width = 44
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 18

    # --- abas de detalhe
    larguras = {"historico_banco": 48, "contraparte": 32, "regra": 40, "acao_recomendada": 70, "categoria": 26}
    for nome in ("Conciliados", "Divergências"):
        ws = wb[nome]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for c in ws[1]:
            c.fill, c.font = hdr_fill, hdr_font
            c.alignment = Alignment(vertical="center", wrap_text=True)
        ws.row_dimensions[1].height = 30
        for col_idx, c in enumerate(ws[1], start=1):
            col = get_column_letter(col_idx)
            ws.column_dimensions[col].width = larguras.get(c.value, 15)
            if c.value in ("valor", "valor_erp", "valor_banco", "diferenca"):
                for cell in ws[col][1:]:
                    cell.number_format = brl
            if c.value in ("data_lancamento", "data_banco", "data"):
                for cell in ws[col][1:]:
                    cell.number_format = "dd/mm/yyyy"
            if c.value == "acao_recomendada":
                for cell in ws[col][1:]:
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
    alerta = PatternFill("solid", fgColor="FBE7E5")
    for row in wb["Divergências"].iter_rows(min_row=2):
        for cell in row:
            cell.fill = alerta if row[1].value in ("Divergência de valor", "Duplicidade") else PatternFill("solid", fgColor=LIGHT)
    wb.save(destino)


# --------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description="Conciliação ERP x extrato bancário")
    ap.add_argument("--tolerancia-dias", type=int, default=3)
    args = ap.parse_args()

    erp, ext = carregar()
    res = conciliar(erp, ext, args.tolerancia_dias)
    kpis, por_tipo = resumo(res)

    destino = OUT / "relatorio_auditoria.xlsx"
    exportar(res, kpis, por_tipo, destino)
    res["divergencias"].to_csv(OUT / "divergencias.csv", index=False, sep=";", encoding="utf-8-sig", decimal=",")

    print("=" * 62)
    print(" CONCILIAÇÃO BANCÁRIA — RESUMO EXECUTIVO (dados fictícios)")
    print("=" * 62)
    for nome, val, fmt in kpis:
        txt = {"int": f"{val:,.0f}", "pct": f"{val:.2%}", "brl": f"R$ {val:,.2f}", "dec": f"{val:.1f}"}[fmt]
        print(f" {nome:<42}{txt:>18}")
    print("-" * 62)
    for r in res["divergencias"].itertuples(index=False):
        v = r.valor_erp if pd.notna(r.valor_erp) else r.valor_banco
        print(f" [{r.tipo_ocorrencia:<20}] {r.id:<10} R$ {v:>10,.2f}  {str(r.contraparte)[:28]}")
    print("-" * 62)
    print(f" Relatório: {destino.relative_to(BASE)}")
    print(f" CSV:       {(OUT / 'divergencias.csv').relative_to(BASE)}")


if __name__ == "__main__":
    main()
