"""
fila_metricas.py
--------------
Classe responsável por gerenciar a fila de KPIs do dashboard.
"""

from collections import deque
from typing import List, Dict, Any


class FilaMetricas:
    """
    Gerencia uma fila ordenada de KPIs (Key Performance Indicators)
    para exibição no dashboard de empregabilidade e renda.
    """

    def __init__(self):
        self._fila: deque = deque()
        self._kpis: List[Dict[str, Any]] = []

    def adicionar_kpi(self, nome: str, valor: float, unidade: str = "", formato: str = ""):
        """
        Adiciona um KPI à fila.

        Args:
            nome: Nome do indicador
            valor: Valor numérico
            unidade: Unidade de medida (ex: '%', 'R$', 'horas')
            formato: Formato especial (ex: 'percent', 'currency')
        """
        kpi = {
            "nome": nome,
            "valor": valor,
            "unidade": unidade,
            "formato": formato
        }

        self._fila.append(kpi)
        self._kpis.append(kpi)

    def listar(self) -> List[str]:
        """
        Retorna lista formatada dos KPIs para exibição.
        """
        return [self._formatar_kpi(kpi) for kpi in self._kpis]

    def _formatar_kpi(self, kpi: Dict[str, Any]) -> str:
        """Formata um KPI para exibição amigável."""
        nome = kpi["nome"]
        valor = kpi["valor"]
        unidade = kpi["unidade"]

        if kpi["formato"] == "percent" or "%" in nome.lower():
            return f"  {nome:.<35} {valor:>8.2f}%"

        elif kpi["formato"] == "currency" or "salário" in nome.lower() or "renda" in nome.lower():
            return f"  {nome:.<35} R$ {valor:>10,.2f}"

        elif isinstance(valor, float):
            return f"  {nome:.<35} {valor:>10,.2f}{unidade}"
        else:
            return f"  {nome:.<35} {valor}{unidade}"

    def limpar(self):
        """Limpa todos os KPIs."""
        self._fila.clear()
        self._kpis.clear()

    def __len__(self):
        return len(self._kpis)

    def __str__(self):
        return "\n".join(self.listar())
