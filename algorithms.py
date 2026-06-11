"""
algorithms.py
-------------
Algoritmos solicitados: Busca Linear e Bubble Sort
"""


def busca_linear(dados, chave, valor):
    """Busca Linear - Complexidade O(n)"""
    resultados = []
    for item in dados:
        if str(item.get(chave, "")).lower() == str(valor).lower():
            resultados.append(item)
    return resultados


def bubble_sort(dados, chave):
    """Bubble Sort implementado manualmente - Complexidade O(n²)"""
    dados = dados.copy()  # Não modifica a lista original
    n = len(dados)

    for i in range(n):
        for j in range(0, n - i - 1):
            if dados[j][chave] < dados[j + 1][chave]:
                dados[j], dados[j + 1] = dados[j + 1], dados[j]

    return dados
