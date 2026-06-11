"""
visualizacao.py
---------------
Módulo de geração de gráficos e relatórios do Dashboard de Empregabilidade.
Usa matplotlib/seaborn para gráficos estáticos.

Uso:
    from visualizacao import Visualizador
    viz = Visualizador(df, output_dir="outputs/")
    viz.grafico_salario_por_setor()
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from scipy import stats
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Paleta de cores institucional
CORES = {
    "primario":   "#185FA5",
    "secundario": "#1D9E75",
    "acento":     "#534AB7",
    "alerta":     "#BA7517",
    "perigo":     "#A32D2D",
    "cinza":      "#888780",
    "claro":      "#F1EFE8",
}

SETORES_CORES = [
    "#185FA5", "#1D9E75", "#534AB7", "#BA7517",
    "#A32D2D", "#0F6E56", "#3B6D11", "#993C1D", "#5F5E5A",
]


def _configurar_estilo():
    plt.rcParams.update({
        "figure.facecolor":  "white",
        "axes.facecolor":    "white",
        "axes.spines.top":   False,
        "axes.spines.right": False,
        "axes.grid":         True,
        "grid.color":        "#E8E6DF",
        "grid.linewidth":    0.7,
        "font.family":       "DejaVu Sans",
        "font.size":         11,
        "axes.labelsize":    12,
        "axes.titlesize":    13,
        "axes.titleweight":  "bold",
    })


class Visualizador:
    """
    Gera gráficos a partir do DataFrame processado.
    """

    def __init__(self, df: pd.DataFrame, output_dir: str = "outputs/"):
        self.df = df.copy()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        _configurar_estilo()

    # ------------------------------------------------------------------
    # 1. Gráfico de barras — salário médio e mediano por setor
    # ------------------------------------------------------------------
    def grafico_salario_por_setor(
        self, salvar: bool = True, nome: str = "01_salario_por_setor.png"
    ) -> plt.Figure:
        """Gráfico de barras agrupadas: média e mediana salarial por setor."""
        resumo = (
            self.df.groupby("setor")["salario"]
            .agg(media="mean", mediana="median")
            .sort_values("media", ascending=False)
        )

        fig, ax = plt.subplots(figsize=(10, 6))
        y = np.arange(len(resumo))
        h = 0.35

        ax.barh(y + h/2, resumo["media"],   h, label="Média",
                color=CORES["primario"], alpha=0.9)
        ax.barh(y - h/2, resumo["mediana"], h, label="Mediana",
                color=CORES["secundario"], alpha=0.9)

        ax.set_yticks(y)
        ax.set_yticklabels(resumo.index)
        ax.xaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"R${x/1000:.0f}k"))
        ax.set_xlabel("Salário (R$)")
        ax.set_title("Salário médio e mediano por setor profissional")
        ax.legend(loc="lower right")

        # Anotações de valor
        for i, (_, row) in enumerate(resumo.iterrows()):
            ax.text(row["media"] + 100, i + h/2,
                    f"R${row['media']/1000:.1f}k", va="center", fontsize=9)
            ax.text(row["mediana"] + 100, i - h/2,
                    f"R${row['mediana']/1000:.1f}k", va="center", fontsize=9)

        fig.tight_layout()
        if salvar:
            filepath = self.output_dir / nome
            fig.savefig(filepath, dpi=150, bbox_inches="tight")
            logger.info(f"Gráfico salvo: {filepath}")
        return fig

    # ------------------------------------------------------------------
    # 2. Distribuição normal dos salários
    # ------------------------------------------------------------------
    def grafico_distribuicao_normal(
        self,
        setor: Optional[str] = None,
        salvar: bool = True,
        nome: str = "02_distribuicao_normal.png",
    ) -> plt.Figure:
        """Plota histograma + curva de distribuição normal ajustada."""
        if setor:
            serie = self.df.loc[self.df["setor"] == setor, "salario"].dropna()
        else:
            serie = self.df["salario"].dropna()

        if len(serie) == 0:
            logger.warning("Nenhum dado disponível para o setor informado.")
            return None

        media, dp = serie.mean(), serie.std()
        x = np.linspace(max(0, media - 4 * dp), media + 4 * dp, 400)
        pdf = stats.norm.pdf(x, media, dp)

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.hist(serie, bins=50, density=True, color=CORES["claro"],
                edgecolor=CORES["cinza"], alpha=0.7, label="Dados observados")
        ax.plot(x, pdf, color=CORES["acento"], lw=2.5,
                label=f"Normal (μ={media/1000:.1f}k, σ={dp/1000:.1f}k)")

        # Área acima de R$ 5.000
        x_fill = x[x >= 5000]
        if len(x_fill) > 0:
            ax.fill_between(x_fill, stats.norm.pdf(x_fill, media, dp),
                            alpha=0.25, color=CORES["secundario"],
                            label="P(salário ≥ R$5k)")

        ax.axvline(5000, color=CORES["perigo"], lw=1.5, ls="--", alpha=0.8)
        ax.axvline(media, color=CORES["primario"], lw=1.5, ls="--", alpha=0.8)
        ax.text(media + 150, ax.get_ylim()[1] * 0.85,
                f"μ={media/1000:.1f}k", color=CORES["primario"], fontsize=9)

        titulo = f"Distribuição salarial — {setor}" if setor else "Distribuição salarial geral"
        ax.set_title(titulo)
        ax.set_xlabel("Salário (R$)")
        ax.set_ylabel("Densidade de probabilidade")
        ax.xaxis.set_major_formatter(
            mticker.FuncFormatter(lambda v, _: f"R${v/1000:.0f}k"))
        ax.legend()

        fig.tight_layout()
        if salvar:
            filepath = self.output_dir / nome
            fig.savefig(filepath, dpi=150, bbox_inches="tight")
            logger.info(f"Gráfico salvo: {filepath}")
        return fig

    # ------------------------------------------------------------------
    # 3. Correlação escolaridade × renda
    # ------------------------------------------------------------------
    def grafico_correlacao_escolaridade(
        self, salvar: bool = True, nome: str = "03_escolaridade_renda.png"
    ) -> plt.Figure:
        """Gráfico de linha + pontos mostrando a relação escolaridade × renda."""
        ORDEM = [
            "Fundamental Incompleto", "Fundamental Completo",
            "Médio Incompleto", "Médio Completo",
            "Superior Incompleto", "Superior Completo", "Pós-graduação",
        ]
        medias = (
            self.df.groupby("escolaridade")["salario"]
            .mean()
            .reindex(ORDEM)
            .dropna()
        )
        labels = [e.replace(" ", "\n") for e in medias.index]

        fig, ax = plt.subplots(figsize=(11, 5))
        ax.plot(range(len(medias)), medias.values, "-o",
                color=CORES["primario"], lw=2.5, ms=9, zorder=3)

        for i, v in enumerate(medias.values):
            ax.text(i, v + 150, f"R${v/1000:.1f}k",
                    ha="center", fontsize=9, color=CORES["primario"])

        ax.fill_between(range(len(medias)), medias.values,
                        alpha=0.10, color=CORES["primario"])

        ax.set_xticks(range(len(medias)))
        ax.set_xticklabels(labels, fontsize=9)
        ax.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda v, _: f"R${v/1000:.0f}k"))
        ax.set_title("Renda média por nível de escolaridade")
        ax.set_ylabel("Salário médio (R$)")

        fig.tight_layout()
        if salvar:
            filepath = self.output_dir / nome
            fig.savefig(filepath, dpi=150, bbox_inches="tight")
            logger.info(f"Gráfico salvo: {filepath}")
        return fig

    # ------------------------------------------------------------------
    # 4. Ranking de setores
    # ------------------------------------------------------------------
    def grafico_ranking(
        self, scores: pd.Series, salvar: bool = True, nome: str = "04_ranking_setores.png"
    ) -> plt.Figure:
        """Gráfico de barras horizontal com ranking de setores."""
        s = scores.sort_values(ascending=True)
        fig, ax = plt.subplots(figsize=(9, 6))
        bars = ax.barh(s.index, s.values,
                       color=CORES["primario"], alpha=0.85)

        for bar, val in zip(bars, s.values):
            ax.text(val + 1, bar.get_y() + bar.get_height()/2,
                    f"{val:.0f}", va="center", fontsize=10, fontweight="bold")

        ax.set_xlim(0, max(110, s.max() * 1.1))
        ax.set_xlabel("Score composto (0–100)")
        ax.set_title("Ranking de setores mais promissores")
        fig.tight_layout()

        if salvar:
            filepath = self.output_dir / nome
            fig.savefig(filepath, dpi=150, bbox_inches="tight")
            logger.info(f"Gráfico salvo: {filepath}")
        return fig

    # ------------------------------------------------------------------
    # 5. Empregabilidade por região
    # ------------------------------------------------------------------
    def grafico_empregabilidade_regiao(
        self, salvar: bool = True, nome: str = "05_empregabilidade_regiao.png"
    ) -> plt.Figure:
        """Heatmap de empregabilidade por setor e região."""
        if "regiao" not in self.df.columns:
            logger.warning("Coluna 'regiao' não encontrada. Pulando gráfico.")
            return None

        pivot = (
            self.df.groupby(["setor", "regiao"])["empregado"]
            .mean()
            .mul(100)
            .unstack("regiao")
            .round(1)
        )

        fig, ax = plt.subplots(figsize=(11, 7))
        im = ax.imshow(pivot.values, aspect="auto",
                       cmap="Blues", vmin=40, vmax=95)

        plt.colorbar(im, ax=ax, label="Taxa de empregabilidade (%)")

        ax.set_xticks(range(len(pivot.columns)))
        ax.set_xticklabels(pivot.columns, rotation=45, ha="right")
        ax.set_yticks(range(len(pivot.index)))
        ax.set_yticklabels(pivot.index)
        ax.set_title("Empregabilidade (%) por Setor e Região")

        # Anotações
        for i in range(len(pivot.index)):
            for j in range(len(pivot.columns)):
                val = pivot.values[i, j]
                if not np.isnan(val):
                    color = "white" if val > 65 else "#222"
                    ax.text(j, i, f"{val:.0f}%", ha="center", va="center",
                            fontsize=9, color=color, fontweight="bold")

        fig.tight_layout()
        if salvar:
            filepath = self.output_dir / nome
            fig.savefig(filepath, dpi=150, bbox_inches="tight")
            logger.info(f"Gráfico salvo: {filepath}")
        return fig

    # ------------------------------------------------------------------
    # 6. Evolução temporal (novo método corrigido)
    # ------------------------------------------------------------------
    def grafico_evolucao_temporal(
        self,
        salvar: bool = True,
        nome: str = "06_evolucao_salarial.png"
    ) -> Optional[plt.Figure]:
        """Gráfico de evolução salarial ao longo do tempo."""
        if "mes" not in self.df.columns or "salario" not in self.df.columns:
            logger.warning(
                "Colunas 'mes' e/ou 'salario' não encontradas para evolução temporal.")
            return None

        # Agrega salário médio por mês
        evol = self.df.groupby("mes")["salario"].mean().reset_index()

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(evol["mes"], evol["salario"], marker="o", linewidth=2.5,
                color=CORES["primario"], markersize=6)

        ax.set_title("Evolução do Salário Médio ao Longo do Tempo")
        ax.set_xlabel("Mês")
        ax.set_ylabel("Salário Médio (R$)")
        ax.grid(True, alpha=0.3)

        # Formatação do eixo Y
        ax.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"R${x:,.0f}"))

        # Anotações nos pontos
        for i, row in evol.iterrows():
            ax.annotate(f"R${row['salario']:,.0f}",
                        (row["mes"], row["salario"]),
                        textcoords="offset points",
                        xytext=(0, 10),
                        ha='center',
                        fontsize=9)

        fig.tight_layout()

        if salvar:
            filepath = self.output_dir / nome
            fig.savefig(filepath, dpi=150, bbox_inches="tight")
            logger.info(f"Gráfico de evolução salvo: {filepath}")

        return fig
