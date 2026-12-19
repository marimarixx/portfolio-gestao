# Réplica no Power BI — Modelo e Fórmulas DAX

Guia para reconstruir o [Painel Executivo de Controle Orçamentário, Custos e SLAs](index.html) no Power BI Desktop a partir de `data/orcamento_slas.csv` (dados fictícios).

## 1. Importação (Power Query)

1. **Obter dados → Texto/CSV** → `orcamento_slas.csv` · Origem do arquivo: *65001: Unicode (UTF-8)* · Delimitador: **ponto e vírgula**.
2. Tipos de dados:
   - `mes` → Texto; crie a coluna `Data` = `Date.FromText([mes] & "-01")` (tipo Data).
   - `orcado`, `realizado`, `desvio` → Número decimal fixo (moeda).
   - `chamados_total`, `chamados_no_prazo` → Número inteiro.
3. Renomeie a consulta para **`fOrcamento`** (tabela fato).

```powerquery
let
    Fonte = Csv.Document(File.Contents("C:\...\orcamento_slas.csv"), [Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Cab = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cab, {
        {"orcado", Currency.Type}, {"realizado", Currency.Type}, {"desvio", Currency.Type},
        {"desvio_pct", type number}, {"chamados_total", Int64.Type}, {"chamados_no_prazo", Int64.Type},
        {"sla_cumprido_pct", type number}, {"meta_sla_pct", type number}}, "en-US"),
    ComData = Table.AddColumn(Tipos, "Data", each Date.FromText([mes] & "-01"), type date)
in
    ComData
```

## 2. Modelo (esquema estrela)

| Tabela | Tipo | Chave | Observação |
|---|---|---|---|
| `fOrcamento` | Fato | `Data`, `cod_centro_custo` | 1 linha por mês × centro de custo |
| `dCalendario` | Dimensão | `Data` | Marcar como tabela de datas |
| `dCentroCusto` | Dimensão | `cod_centro_custo` | Unidade + nome do centro de custo |

```dax
dCalendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2025, 7, 1 ), DATE ( 2026, 6, 30 ) ),
    "Ano", YEAR ( [Date] ),
    "MesNum", MONTH ( [Date] ),
    "MesAno", FORMAT ( [Date], "mmm/yy" ),
    "AnoMes", FORMAT ( [Date], "yyyy-mm" )
)

dCentroCusto =
DISTINCT ( SELECTCOLUMNS ( fOrcamento,
    "cod_centro_custo", fOrcamento[cod_centro_custo],
    "centro_custo", fOrcamento[centro_custo],
    "unidade", fOrcamento[unidade] ) )
```

Relacionamentos: `dCalendario[Date]` 1 → * `fOrcamento[Data]` e `dCentroCusto[cod_centro_custo]` 1 → * `fOrcamento[cod_centro_custo]` (filtro em direção única). Ordene `MesAno` por `AnoMes`.

## 3. Medidas DAX

Crie uma tabela vazia `_Medidas` para organizar.

### Orçamento e custos

```dax
Orçado = SUM ( fOrcamento[orcado] )

Realizado = SUM ( fOrcamento[realizado] )

Desvio R$ = [Realizado] - [Orçado]

Desvio % = DIVIDE ( [Desvio R$], [Orçado] )

% Execução Orçamentária = DIVIDE ( [Realizado], [Orçado] )

Realizado Acumulado =
CALCULATE ( [Realizado], DATESYTD ( dCalendario[Date], "06-30" ) )   -- ano fiscal jul–jun

Orçado Acumulado =
CALCULATE ( [Orçado], DATESYTD ( dCalendario[Date], "06-30" ) )

Status Orçamento =
SWITCH ( TRUE (),
    [Desvio %] > 0.05, "🔴 Acima (>5%)",
    [Desvio %] > 0, "🟡 Atenção",
    "🟢 Dentro do orçado" )
```

### Redução de custo operacional (3 últimos vs. 3 primeiros meses do filtro)

```dax
Custo Médio 3 Primeiros Meses =
VAR PrimeiraData = CALCULATE ( MIN ( fOrcamento[Data] ), ALLSELECTED ( dCalendario ) )
VAR Janela = DATESINPERIOD ( dCalendario[Date], PrimeiraData, 3, MONTH )
RETURN DIVIDE ( CALCULATE ( [Realizado], Janela ), 3 )

Custo Médio 3 Últimos Meses =
VAR UltimaData = CALCULATE ( MAX ( fOrcamento[Data] ), ALLSELECTED ( dCalendario ) )
VAR Janela = DATESINPERIOD ( dCalendario[Date], EOMONTH ( UltimaData, 0 ), -3, MONTH )
RETURN DIVIDE ( CALCULATE ( [Realizado], Janela ), 3 )

Redução de Custo % =
DIVIDE ( [Custo Médio 3 Últimos Meses], [Custo Médio 3 Primeiros Meses] ) - 1
```

### SLA

```dax
Chamados = SUM ( fOrcamento[chamados_total] )

Chamados no Prazo = SUM ( fOrcamento[chamados_no_prazo] )

SLA % = DIVIDE ( [Chamados no Prazo], [Chamados] )

Meta SLA = 0.90

Gap vs Meta (p.p.) = ( [SLA %] - [Meta SLA] ) * 100

SLA Primeiro Mês =
VAR PrimeiraData = CALCULATE ( MIN ( fOrcamento[Data] ), ALLSELECTED ( dCalendario ) )
RETURN CALCULATE ( [SLA %], dCalendario[Date] = PrimeiraData )

SLA Último Mês =
VAR UltimaData = CALCULATE ( MAX ( fOrcamento[Data] ), ALLSELECTED ( dCalendario ) )
RETURN CALCULATE ( [SLA %], dCalendario[Date] = UltimaData )

Evolução SLA (p.p.) = ( [SLA Último Mês] - [SLA Primeiro Mês] ) * 100
```

### Formatação condicional (cor do desvio)

```dax
Cor Desvio = IF ( [Desvio R$] > 0, "#A93226", "#1F7A55" )
```

Aplique em *Formatação condicional → Cor das barras → Valor do campo → `Cor Desvio`*.

## 4. Layout sugerido (equivalente ao dashboard HTML)

| Área | Visual | Campos |
|---|---|---|
| Topo | Segmentações | `dCentroCusto[unidade]`, `dCalendario[MesAno]` (intervalo) |
| Topo | 5 Cartões | Orçado · Realizado (+ % Execução) · Desvio R$ · Redução de Custo % · Evolução SLA (p.p.) |
| Esquerda/cima | Gráfico de colunas + linha | Eixo `MesAno`; colunas Orçado, Realizado; linha % Execução |
| Direita/cima | Barras horizontais | Eixo `centro_custo`; valor Desvio R$; cor `Cor Desvio` |
| Esquerda/baixo | Linhas | Eixo `MesAno`; legenda `unidade`; valor SLA %; linha constante Meta SLA |
| Direita/baixo | Rosca | Legenda `unidade`; valor Realizado |
| Rodapé | Matriz | Unidade › Centro de custo; Orçado, Realizado, Desvio R$, Desvio %, SLA % |

**Paleta:** `#162F54` (azul-marinho), `#2F5A93`, `#7F9CC4`, `#CBD5E1` (cinza-ardósia), verde `#1F7A55`, vermelho `#A93226`.

## 5. Valores de conferência (sem filtros)

| Medida | Valor esperado |
|---|---|
| Orçado | R$ 1.500.600,00 |
| Realizado | R$ 1.483.183,24 |
| % Execução Orçamentária | 98,8% |
| Redução de Custo % | −12,0% |
| SLA Primeiro Mês → Último Mês | 74,6% → 92,6% (+18,0 p.p.) |
