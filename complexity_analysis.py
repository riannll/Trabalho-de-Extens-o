"""
complexity_analysis.py
----------------------
Análise de Complexidade Big O
"""


def analisar_complexidade():
    print("\n" + "="*75)
    print("          ANÁLISE DE COMPLEXIDADE - NOTAÇÃO BIG O")
    print("="*75)

    print("\n1. Busca Linear")
    print("   Complexidade: O(n)")
    print("   Justificativa: No pior caso, percorre todos os elementos da lista.")

    print("\n2. Bubble Sort")
    print("   Complexidade: O(n²)")
    print("   Justificativa: Dois loops aninhados (n*(n-1)/2 comparações).")

    print("\n3. Cálculo de KPIs")
    print("   Complexidade: O(n)")
    print("   Justificativa: Uma única passagem pelos dados.")

    print("\n4. Detecção de Anomalias")
    print("   Complexidade: O(n)")
    print("   Justificativa: Duas passadas lineares (média + detecção).")

    print("\n" + "="*75)


def comparar_algoritmos():
    print("\nComparação de Algoritmos:")
    print("• Busca Linear → Boa para listas pequenas/não ordenadas")
    print("• Bubble Sort  → Didático, mas lento para grandes volumes")
    print("• Dicionário (Hash Table) → O(1) médio para buscas (melhor alternativa)")
