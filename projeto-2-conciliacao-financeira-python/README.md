# Automação de Conciliação Financeira e Auditoria de Despesas

**Período:** 2025 · **Áreas:** Finanças · Controles Internos · Auditoria · Automação de Processos
**Ferramentas:** Python 3 · pandas · openpyxl · Excel

> ⚠️ **Dados 100% fictícios.** Nomes de fornecedores/clientes, documentos e valores são gerados por script. O projeto reproduz uma metodologia de trabalho, sem qualquer informação corporativa real.

---

## 1. Contexto

Rotinas de controle financeiro com **~R$ 800 mil/mês** em movimentações exigem conferir, item a item, se o que foi lançado no **ERP** de fato aconteceu na **conta bancária** — e vice-versa. Feita manualmente em planilhas, essa conferência consome dias no fechamento e deixa passar duplicidades e cobranças indevidas.

Este projeto une a experiência prévia em rotinas financeiras (2021–2023) com automação desenvolvida na graduação em **Sistemas de Informação**: um motor em Python que cruza as duas fontes, classifica cada item e entrega um **relatório de auditoria pronto para o gestor**.

## 2. Como funciona

```
data/lancamentos_erp.xlsx ─┐                        ┌─> output/relatorio_auditoria.xlsx
                           ├─> reconciler.py ───────┤      · Resumo Executivo
data/extrato_bancario.xlsx ┘   (regras R0–R3)       │      · Conciliados
                                                    │      · Divergências (+ ação recomendada)
                                                    └─> output/divergencias.csv
```

| Regra | O que verifica | Resultado |
|---|---|---|
| **R0** | Mesmo documento + contraparte + valor lançado mais de uma vez no ERP | Duplicidade |
| **R1** | Documento e valor iguais, data dentro da tolerância (padrão: 3 dias úteis) | Conciliado |
| **R2** | Mesmo documento, valor diferente | Divergência de valor |
| **R3** | Extrato sem nº de documento: valor exato + janela de datas, 1-para-1, data mais próxima | Conciliado |
| Sobra ERP | Lançado no ERP sem movimento bancário | Pendente no banco |
| Sobra banco | Movimento bancário sem lançamento no ERP | Pendente no ERP |

Detalhes técnicos: comparação de valores em **centavos inteiros** (evita erro de ponto flutuante), índices por documento e por valor (cruzamento em tempo linear) e cada divergência sai com uma **ação recomendada** para tratativa.

## 3. Base fictícia

`generate_mock_data.py` gera **751 lançamentos** no ERP (março/2025, volume de R$ 800,2 mil) e o extrato correspondente, simulando situações reais:

- compensação bancária com **0 a 3 dias** de atraso;
- **~12%** das linhas do extrato **sem número de documento**;
- **5 exceções propositais:** 1 duplicidade, 1 divergência de valor (juros por atraso), 1 cheque não compensado, 1 tarifa bancária e 1 estorno não lançados no ERP.

## 4. Como executar

```bash
cd projeto-2-conciliacao-financeira-python
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

python generate_mock_data.py    # cria data/*.xlsx e data/*.csv
python reconciler.py            # cria output/relatorio_auditoria.xlsx e output/divergencias.csv
python reconciler.py --tolerancia-dias 5   # opcional: muda a janela de datas
```

## 5. Exemplo de saída (execução validada)

```
==============================================================
 CONCILIAÇÃO BANCÁRIA — RESUMO EXECUTIVO (dados fictícios)
==============================================================
 Lançamentos no ERP                                       751
 Movimentos no extrato                                    751
 Lançamentos conciliados                                  748
 Taxa de conciliação (quantidade)                      99.60%
 Volume financeiro analisado (ERP)              R$ 800,246.21
 Volume conciliado                              R$ 798,599.96
 Taxa de conciliação (valor)                           99.79%
 Exceções para tratativa                                    5
 Valor envolvido nas exceções                     R$ 3,286.15
 Conciliados por documento + valor (R1)                   663
 Conciliados por valor + data (R3)                         85
 Prazo médio de compensação (dias)                        1.4
--------------------------------------------------------------
 [Duplicidade         ] ERP-00751  R$     246.31  Beta Serviços Gerais ME
 [Divergência de valor] ERP-00295  R$     683.71  Gama Transportes S.A.
 [Pendente no banco   ] ERP-00134  R$     716.23  Kappa Locação de Equipamento
 [Pendente no ERP     ] BCO-00337  R$     389.90  TARIFA PACOTE DE SERVICOS
 [Pendente no ERP     ] BCO-00549  R$   1,250.00  ESTORNO PIX NAO IDENTIFICADO
```

**Aba “Divergências” do relatório:**

| Ocorrência | ID | Documento | Valor ERP | Valor banco | Diferença | Ação recomendada |
|---|---|---|---:|---:|---:|---|
| Duplicidade | ERP-00751 | NF-150745 | R$ 246,31 | — | — | Estornar o lançamento duplicado e bloquear novo pagamento |
| Divergência de valor | ERP-00295 | NF-785050 | R$ 683,71 | R$ 871,16 | R$ 187,45 | Validar juros/multa e ajustar em encargos financeiros |
| Pendente no banco | ERP-00134 | CHQ-007734 | R$ 716,23 | — | — | Acompanhar compensação do cheque |
| Pendente no ERP | BCO-00337 | — | — | R$ 389,90 | — | Lançar tarifa bancária com documento-suporte |
| Pendente no ERP | BCO-00549 | — | — | R$ 1.250,00 | — | Identificar o estorno e registrar no ERP |

## 6. Resultado

- **99,6%** dos lançamentos conciliados automaticamente (99,8% em valor);
- 100% das exceções inseridas foram identificadas e classificadas, cada uma com ação recomendada;
- conferência que levaria horas em planilha roda em **segundos** e é **reproduzível** (mesma entrada → mesmo resultado, com trilha de qual regra casou cada item).

## 7. Próximos passos possíveis

Leitura direta de arquivos **OFX/CNAB** do banco · conexão com a API/relatórios do ERP · agendamento diário · painel de pendências por idade (aging).

## 8. Competências demonstradas

Conciliação bancária · Controles internos · Auditoria de despesas · Contas a pagar e a receber · Python (pandas, openpyxl) · Automação de processos · Qualidade de dados · Relatórios executivos em Excel
