import pandas as pd


class ProcessadorKPIs:

    def __init__(self, caminho):
        self.df = pd.read_csv(caminho)

    def variacao_percentual_salario(self):
        self.df["variacao_salario"] = (
            self.df["salario_medio"].pct_change() * 100
        )
        return self.df

    def salario_medio(self):
        return self.df["salario_medio"].mean()

    def kpi_atual(self):
        return self.df.iloc[-1]


# Exemplo de uso
processador = ProcessadorKPIs("dados.csv")

# Adiciona a coluna de variação percentual
df = processador.variacao_percentual_salario()

# Média dos salários
media = processador.salario_medio()
print("Salário médio:", media)

# Último registro (KPI atual)
print(processador.kpi_atual())
