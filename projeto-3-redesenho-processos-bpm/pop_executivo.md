# POP-ADM-007 — Requisição, Compra e Aprovação de Despesas

| Campo | Informação |
|---|---|
| **Código** | POP-ADM-007 |
| **Versão** | 2.0 (redesenho To-Be) |
| **Vigência** | 2024 |
| **Processo** | Compras e aprovação de despesas (P2P — *Procure to Pay*) |
| **Áreas envolvidas** | Administrativo · Facilities · Compras · Financeiro |
| **Dono do processo** | Coordenação Administrativa |
| **Sistema** | ERP (módulos de Requisição, Compras, Recebimento e Contas a Pagar) |

> Documento de portfólio com **cenário fictício e genérico**; não reproduz normas de nenhuma organização real.

---

## 1. Objetivo

Padronizar o fluxo de requisição, cotação, aprovação, recebimento e pagamento de bens e serviços, garantindo **rastreabilidade no ERP**, **cumprimento das alçadas** e **prazo de ciclo de até 10 dias úteis**.

## 2. Escopo

Aplica-se a todas as compras de materiais, serviços e despesas operacionais das áreas Administrativo, Facilities, Compras e Financeiro. **Não se aplica** a folha de pagamento, tributos e contratos de investimento (CAPEX), que seguem POPs próprios.

## 3. Definições

| Termo | Definição |
|---|---|
| **RC** | Requisição de Compra registrada no ERP pela área solicitante |
| **PC** | Pedido de Compra emitido pelo ERP após aprovação |
| **Alçada** | Limite de valor que cada nível pode aprovar |
| **3-way match** | Conferência automática entre PC × Nota Fiscal × Recebimento |
| **SLA** | Prazo máximo acordado para cada etapa |
| **Compra emergencial** | Necessidade que gera risco à operação se não atendida em 48 h |

## 4. Responsabilidades

| Papel | Responsabilidade |
|---|---|
| **Solicitante** | Abrir a RC completa no ERP (especificação, centro de custo, justificativa) e confirmar o recebimento |
| **Gestor da área** | Aprovar a RC dentro da sua alçada e do orçamento do centro de custo |
| **Compras** | Cotar (mín. 3 fornecedores), negociar, emitir o PC e acompanhar a entrega |
| **Financeiro** | Validar o 3-way match, programar e efetuar o pagamento, conciliar |
| **Diretoria** | Aprovar despesas acima de R$ 20.000 e compras emergenciais sem cotação |

## 5. Matriz de alçadas

| Valor da RC | Aprovador | SLA de aprovação |
|---|---|---|
| Até R$ 2.000 | Gestor da área | 1 dia útil |
| R$ 2.000,01 a R$ 20.000 | Gestor da área + Coordenação Administrativa | 2 dias úteis |
| Acima de R$ 20.000 | + Diretoria | 3 dias úteis |
| Fora do orçamento do centro de custo | Diretoria (qualquer valor) | 3 dias úteis |

O ERP direciona a RC automaticamente ao aprovador correto; **não é permitida aprovação por e-mail ou papel**.

## 6. Procedimento

| # | Etapa | Responsável | Como | SLA |
|---|---|---|---|---|
| 1 | Abrir RC no ERP | Solicitante | Preencher item/serviço, quantidade, centro de custo, justificativa e anexar especificação | — |
| 2 | Validar orçamento | ERP (automático) | Bloqueia a RC se o centro de custo não tiver saldo e envia para a Diretoria | imediato |
| 3 | Aprovar RC | Gestor / Coordenação / Diretoria | Aprovar ou devolver com motivo, conforme a alçada (item 5) | 1–3 dias úteis |
| 4 | Cotar | Compras | Mínimo de 3 cotações registradas no ERP (exceto contrato vigente ou fornecedor único justificado) | 3 dias úteis |
| 5 | Emitir PC | Compras | PC gerado a partir da RC aprovada; envio automático ao fornecedor | 1 dia útil |
| 6 | Receber | Solicitante / Almoxarifado | Registrar o recebimento no ERP e conferir com o PC | no ato |
| 7 | Lançar NF | Financeiro | Entrada da NF vinculada ao PC; ERP executa o 3-way match | 1 dia útil |
| 8 | Tratar divergência | Compras + Financeiro | Divergência de preço/quantidade > 2% bloqueia o pagamento até a tratativa | 2 dias úteis |
| 9 | Pagar e conciliar | Financeiro | Programar pagamento no vencimento, pagar e conciliar com o extrato | no vencimento |

**Compra emergencial:** a RC é marcada como *Emergencial*, aprovada pela Diretoria em até 4 h e pode dispensar cotação; Compras regulariza a documentação em até 2 dias úteis.

## 7. Indicadores do processo

| Indicador | Fórmula | Meta |
|---|---|---|
| Tempo de ciclo RC → PC | média de dias úteis entre abertura da RC e emissão do PC | ≤ 6 dias |
| Tempo de ciclo total | média de dias úteis entre RC e pagamento programado | ≤ 10 dias |
| % RC devolvidas (retrabalho) | RC devolvidas ÷ RC abertas | ≤ 8% |
| % compras com 3 cotações | PC com 3+ cotações ÷ PC elegíveis | ≥ 95% |
| % aprovações dentro da alçada | aprovações corretas ÷ total | 100% |
| % 3-way match sem divergência | NF sem bloqueio ÷ NF lançadas | ≥ 92% |

## 8. Registros

RC, cotações, PC, recebimento, NF e comprovante de pagamento ficam **anexados no ERP**, vinculados entre si, por no mínimo 5 anos.

## 9. Matriz RACI

R = Responsável (executa) · A = Aprovador (presta contas) · C = Consultado · I = Informado

| Atividade | Solicitante | Gestor da área | Compras | Financeiro | Diretoria |
|---|:-:|:-:|:-:|:-:|:-:|
| Abrir RC no ERP | **R** | A | I | — | — |
| Validar orçamento do centro de custo | I | **R** | — | C | A |
| Aprovar RC (alçada) | I | **R/A** | I | — | A (> R$ 20 mil) |
| Cotar fornecedores | C | I | **R/A** | — | — |
| Emitir Pedido de Compra | I | I | **R/A** | I | — |
| Receber material/serviço | **R** | A | I | I | — |
| Lançar NF e 3-way match | — | — | C | **R/A** | — |
| Tratar divergências | C | I | **R** | A | — |
| Pagar e conciliar | — | — | — | **R/A** | I |
| Monitorar indicadores do processo | — | C | C | C | **A** |

## 10. Controle de revisões

| Versão | Data | Alteração |
|---|---|---|
| 1.0 | 2022 | Fluxo original (As-Is): requisição por e-mail e aprovação em papel |
| 2.0 | 2024 | Redesenho To-Be: RC e aprovações no ERP, alçadas automáticas, 3-way match |
