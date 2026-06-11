"""
data_loader.py
-------------
Módulo responsável por carregar e pré-processar os dados do arquivo CSV.
"""

import pandas as pd
import csv
from pathlib import Path


def carregar_dados(caminho: str = "data/vendas.csv"):
    """
    Carrega os dados de um arquivo CSV e retorna uma lista de dicionários.
    Realiza pré-processamento básico (conversão de tipos).
    """
    path = Path(caminho)

    if not path.exists():
        print(f"❌ Arquivo não encontrado: {caminho}")
        print("Criando arquivo de exemplo...")
        criar_arquivo_exemplo(caminho)
        path = Path(caminho)

    try:
        # Leitura com pandas para maior robustez
        df = pd.read_csv(path, parse_dates=['data'])

        # Conversão para lista de dicionários (conforme requisito da atividade)
        dados = df.to_dict('records')

        # Pré-processamento básico
        for item in dados:
            item['quantidade'] = int(item['quantidade'])
            item['preco_unitario'] = float(item['preco_unitario'])
            item['custo_unitario'] = float(item['custo_unitario'])
            # Garantir que 'data' seja string para facilitar manipulações
            if isinstance(item['data'], pd.Timestamp):
                item['data'] = item['data'].strftime('%Y-%m-%d')

        print(
            f"✅ Dados carregados com sucesso! Total de registros: {len(dados)}")
        return dados

    except Exception as e:
        print(f"Erro ao carregar o arquivo: {e}")
        return []


def criar_arquivo_exemplo(caminho: str = "data/vendas.csv"):
    """Cria um arquivo CSV de exemplo caso não exista."""
    Path("data").mkdir(exist_ok=True)

    dados_exemplo = [
        ["data", "produto", "quantidade",
            "preco_unitario", "custo_unitario", "regiao"],
        ["2025-01-01", "Notebook Dell", 15, 4500.00, 3200.00, "Sudeste"],
        ["2025-01-02", "Mouse Wireless", 45, 89.90, 35.00, "Nordeste"],
        ["2025-01-03", "Monitor 27\"", 8, 1250.00, 780.00, "Sul"],
        ["2025-01-05", "Notebook Dell", 22, 4400.00, 3100.00, "Sudeste"],
        ["2025-01-10", "Teclado Mecânico", 60, 189.90, 85.00, "Centro-Oeste"],
        ["2025-01-15", "Headset Gamer", 35, 299.90, 140.00, "Nordeste"],
        ["2025-01-20", "SSD 1TB", 28, 420.00, 280.00, "Sudeste"],
        ["2025-01-25", "Impressora", 5, 980.00, 650.00, "Sul"],
        ["2025-02-01", "Notebook Dell", 18, 4600.00, 3250.00, "Sudeste"],
        ["2025-02-05", "Mouse Wireless", 52, 85.00, 32.00, "Nordeste"],
    ]

    with open(caminho, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(dados_exemplo)

    print(f"Arquivo de exemplo criado em: {caminho}")


# Teste rápido ao executar o módulo diretamente
if __name__ == "__main__":
    dados = carregar_dados()
    if dados:
        print("\nPrimeiros 3 registros:")
        for item in dados[:3]:
            print(item)
