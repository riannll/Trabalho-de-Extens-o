from collections import deque


class FilaMetricas:
    """
    Fila FIFO para armazenar indicadores calculados.
    """

    def __init__(self):
        self.fila = deque()

    def adicionar_kpi(self, nome, valor):
        self.fila.append((nome, valor))

    def proximo_kpi(self):
        if self.fila:
            return self.fila.popleft()
        return None

    def listar(self):
        return list(self.fila)
