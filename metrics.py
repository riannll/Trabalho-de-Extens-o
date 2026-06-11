"""
metrics.py
----------
Cálculo dos KPIs (Key Performance Indicators)
"""


def calcular_kpis(dados):
    """Calcula os principais indicadores de desempenho."""
    if not dados:
        return {}

    total_vendas = sum(item['quantidade'] * item['preco_unitario']
                       for item in dados)
    total_custo = sum(item['quantidade'] * item['custo_unitario']
                      for item in dados)
    lucro_total = total_vendas - total_custo
    num_transacoes = len(dados)

    ticket_medio = total_vendas / num_transacoes if num_transacoes > 0 else 0
    margem_lucro = (lucro_total / total_vendas *
                    100) if total_vendas > 0 else 0

    return {
        "faturamento_total": round(total_vendas, 2),
        "lucro_total": round(lucro_total, 2),
        "ticket_medio": round(ticket_medio, 2),
        "margem_lucro": round(margem_lucro, 2),
        "total_transacoes": num_transacoes
    }
