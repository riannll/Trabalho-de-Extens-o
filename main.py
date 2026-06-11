"""
main.py
-------
MAPA DE MÉTRICAS - Sistema de Análise de Desempenho
Versão Final - Atividade Avaliativa
"""

from data_loader import carregar_dados
from metrics import calcular_kpis
from algorithms import busca_linear, bubble_sort
from structures import Stack
from visualization import gerar_graficos
from complexity_analysis import analisar_complexidade, comparar_algoritmos

# Pilha para histórico de relatórios
historico = Stack()
dados = []


def menu():
    print("\n" + "=" * 65)
    print("          MAPA DE MÉTRICAS - ANÁLISE DE DESEMPENHO")
    print("=" * 65)
    print("1. Carregar dados do arquivo")
    print("2. Calcular KPIs")
    print("3. Buscar registros (Busca Linear)")
    print("4. Ordenar dados (Bubble Sort)")
    print("5. Análise Temporal")
    print("6. Gerar Gráficos")
    print("7. Ver Histórico de Relatórios")
    print("8. Detecção de Anomalias")
    print("9. Análise de Complexidade Big O")
    print("0. Sair")
    print("=" * 65)
    return input("Digite sua opção: ")


def analise_temporal(dados):
    """Análise Temporal Simples"""
    if not dados:
        print("Nenhum dado carregado.")
        return

    # Separar por mês (simplificado)
    meses = {}
    for item in dados:
        mes = item['data'][:7]  # YYYY-MM
        meses[mes] = meses.get(mes, 0) + \
            item['quantidade'] * item['preco_unitario']

    print("\nAnálise Temporal - Faturamento por Mês:")
    for mes, valor in sorted(meses.items()):
        print(f"  {mes}: R$ {valor:,.2f}")

    # Variação percentual
    if len(meses) >= 2:
        valores = list(meses.values())
        variacao = ((valores[-1] - valores[0]) / valores[0]
                    * 100) if valores[0] != 0 else 0
        print(f"\nVariação do primeiro para o último mês: {variacao:+.2f}%")


def main():
    global dados
    print(" Sistema Mapa de Métricas iniciado...\n")

    while True:
        opcao = menu()

        if opcao == "1":
            dados = carregar_dados()
            print(f" {len(dados)} registros carregados com sucesso!")

        elif opcao == "2" and dados:
            kpis = calcular_kpis(dados)
            print("\n KPIs Calculados:")
            for chave, valor in kpis.items():
                print(f"   • {chave.replace('_', ' ').title()}: {valor}")
            historico.push({"tipo": "KPIs", "valores": kpis})

        elif opcao == "3" and dados:
            produto = input("Digite o nome do produto para buscar: ")
            resultados = busca_linear(dados, "produto", produto)
            print(f"\n {len(resultados)} registro(s) encontrado(s):")
            for r in resultados[:5]:  # mostra os 5 primeiros
                print(r)

        elif opcao == "4" and dados:
            print("Ordenando por quantidade vendida (Bubble Sort)...")
            ordenados = bubble_sort(dados, "quantidade")
            print("\nTop 5 mais vendidos:")
            for item in ordenados[:5]:
                print(f"   {item['produto']}: {item['quantidade']} unidades")

        elif opcao == "5" and dados:
            analise_temporal(dados)

        elif opcao == "6" and dados:
            kpis = calcular_kpis(dados)
            gerar_graficos(dados, kpis)
            historico.push({"tipo": "Gráficos Gerados"})

        elif opcao == "7":
            if historico.is_empty():
                print("Histórico vazio.")
            else:
                print("\n Histórico de Relatórios:")
                temp = historico.items.copy()
                for i, item in enumerate(reversed(temp), 1):
                    print(f"{i}. {item['tipo']}")

        elif opcao == "8" and dados:
            print(" Detectando anomalias...")
            valores = [item['quantidade'] * item['preco_unitario']
                       for item in dados]
            if valores:
                media = sum(valores) / len(valores)
                desvio = (sum((x - media)**2 for x in valores) /
                          len(valores)) ** 0.5
                anomalias = [item for item in dados
                             if abs(item['quantidade'] * item['preco_unitario'] - media) > 2 * desvio]
                print(f"{len(anomalias)} anomalia(s) detectada(s).")

        elif opcao == "9":
            analisar_complexidade()
            comparar_algoritmos()

        elif opcao == "0":
            print("\n Encerrando o sistema. Até logo!")
            break

        else:
            if dados:
                print("Opção inválida ou dados não carregados.")
            else:
                print("Por favor, carregue os dados primeiro (opção 1).")


if __name__ == "__main__":
    main()
