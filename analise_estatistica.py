"""
analise_estatistica.py
-----------------------
Módulo de análise estatística aplicada ao mercado de trabalho brasileiro.
Calcula estatísticas descritivas, correlações, testes de hipótese e probabilidades.
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


class AnalisadorEstatistico:
    """
    Realiza análises estatísticas sobre o DataFrame de mercado de trabalho.
    """

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._validar_colunas()

    def _validar_colunas(self):
        """Valida colunas obrigatórias."""
        obrigatorias = {"setor", "salario", "empregado", "escolaridade"}
        ausentes = obrigatorias - set(self.df.columns)
        if ausentes:
            raise ValueError(f"Colunas ausentes no DataFrame: {ausentes}")
        logger.info(f"Analisador inicializado com {len(self.df):,} registros")

    # ------------------------------------------------------------------
    # 1. Estatísticas descritivas
    # ------------------------------------------------------------------

    def resumo_por_setor(self) -> pd.DataFrame:
        """Resumo estatístico de salários por setor."""
        grupo = self.df.groupby("setor")["salario"]
        resultado = pd.DataFrame({
            "media":   grupo.mean().round(2),
            "mediana": grupo.median().round(2),
            "dp":      grupo.std().round(2),
            "q1":      grupo.quantile(0.25).round(2),
            "q3":      grupo.quantile(0.75).round(2),
            "min":     grupo.min().round(2),
            "max":     grupo.max().round(2),
            "n":       grupo.count(),
        })
        resultado["cv"] = (resultado["dp"] / resultado["media"] * 100).round(1)
        resultado["iqr"] = (resultado["q3"] - resultado["q1"]).round(2)
        return resultado.sort_values("media", ascending=False)

    def resumo_por_regiao(self) -> pd.DataFrame:
        """Resumo salarial por região."""
        if "regiao" not in self.df.columns:
            logger.warning("Coluna 'regiao' não encontrada.")
            return pd.DataFrame()

        return (
            self.df.groupby("regiao")["salario"]
            .agg(media="mean", mediana="median", dp="std", n="count")
            .round(2)
            .sort_values("media", ascending=False)
        )

    def taxa_empregabilidade(self, por: str = "setor") -> pd.Series:
        """Taxa de empregabilidade por agrupamento."""
        if por not in self.df.columns:
            raise ValueError(f"Coluna '{por}' não encontrada.")

        return (
            self.df.groupby(por)["empregado"]
            .mean()
            .mul(100)
            .round(1)
            .rename("empregabilidade_pct")
            .sort_values(ascending=False)
        )

    # ------------------------------------------------------------------
    # 2. Correlação escolaridade × renda
    # ------------------------------------------------------------------

    ORDEM_ESC = [
        "Fundamental Incompleto", "Fundamental Completo",
        "Médio Incompleto", "Médio Completo",
        "Superior Incompleto", "Superior Completo", "Pós-graduação",
    ]

    def correlacao_escolaridade_renda(self) -> Dict:
        """Correlação entre escolaridade e salário."""
        df_ord = self.df.copy()
        mapping = {v: i for i, v in enumerate(self.ORDEM_ESC)}
        df_ord["esc_num"] = df_ord["escolaridade"].map(mapping)
        df_ord = df_ord.dropna(subset=["esc_num", "salario"])

        if len(df_ord) < 2:
            return {"coeficiente": 0, "p_valor": 1, "interpretacao": "Dados insuficientes", "medias_por_esc": pd.DataFrame()}

        r, p = stats.pearsonr(df_ord["esc_num"], df_ord["salario"])

        if abs(r) < 0.3:
            interpretacao = "Correlação fraca"
        elif abs(r) < 0.7:
            interpretacao = "Correlação moderada"
        else:
            interpretacao = "Correlação forte"

        medias = (
            self.df.groupby("escolaridade")["salario"]
            .agg(media="mean", mediana="median", n="count")
            .reindex(self.ORDEM_ESC)
            .round(2)
        )

        return {
            "coeficiente": round(r, 4),
            "p_valor": round(p, 6),
            "interpretacao": interpretacao,
            "medias_por_esc": medias,
        }

    # ------------------------------------------------------------------
    # 3. Distribuição normal e probabilidades
    # ------------------------------------------------------------------

    def ajustar_distribuicao_normal(self, setor: Optional[str] = None) -> Dict:
        """Ajusta distribuição normal e calcula probabilidades."""
        if setor:
            serie = self.df.loc[self.df["setor"] == setor, "salario"].dropna()
        else:
            serie = self.df["salario"].dropna()

        if len(serie) == 0:
            raise ValueError("Nenhum dado disponível para análise.")

        media, dp = serie.mean(), serie.std()

        # Teste de normalidade (Shapiro-Wilk)
        amostra = serie.sample(min(5000, len(serie)), random_state=42)
        _, p_sw = stats.shapiro(amostra)

        p_acima_5k = 1 - stats.norm.cdf(5000, loc=media, scale=dp)
        p_acima_10k = 1 - stats.norm.cdf(10000, loc=media, scale=dp)

        return {
            "setor": setor or "Todos",
            "n": len(serie),
            "media": round(media, 2),
            "dp": round(dp, 2),
            "p_acima_5k": round(p_acima_5k * 100, 1),
            "p_acima_10k": round(p_acima_10k * 100, 1),
            "shapiro_p": round(p_sw, 6),
            "normal_ok": p_sw > 0.05,
        }

    def probabilidade_empregabilidade_por_area(self) -> pd.DataFrame:
        """Probabilidade de empregabilidade com IC 95% por setor."""
        rows = []
        for setor, grp in self.df.groupby("setor"):
            n = len(grp)
            if n < 5:
                continue
            k = grp["empregado"].sum()
            p_hat = k / n
            z = 1.96
            margem = z * np.sqrt(p_hat * (1 - p_hat) / n)
            rows.append({
                "setor": setor,
                "prob": round(p_hat * 100, 1),
                "ic_inf": round(max(0, (p_hat - margem) * 100), 1),
                "ic_sup": round(min(100, (p_hat + margem) * 100), 1),
                "n": n,
            })
        return pd.DataFrame(rows).sort_values("prob", ascending=False).reset_index(drop=True)

    # ------------------------------------------------------------------
    # 4. Testes de hipótese
    # ------------------------------------------------------------------

    def teste_hipotese_setores(self, setor_a: str, setor_b: str) -> Dict:
        """Teste t de Student (Welch) entre dois setores."""
        a = self.df.loc[self.df["setor"] == setor_a, "salario"].dropna()
        b = self.df.loc[self.df["setor"] == setor_b, "salario"].dropna()

        if len(a) < 2 or len(b) < 2:
            raise ValueError("Amostras insuficientes para o teste t.")

        t, p = stats.ttest_ind(a, b, equal_var=False)

        alfa = 0.05
        conclusao = (
            f"Rejeitar H0 (p={p:.4f} < {alfa}): diferença significativa entre {setor_a} e {setor_b}."
            if p < alfa
            else f"Não rejeitar H0 (p={p:.4f} >= {alfa}): sem evidência de diferença significativa."
        )

        return {
            "setor_a": setor_a,
            "media_a": round(a.mean(), 2),
            "setor_b": setor_b,
            "media_b": round(b.mean(), 2),
            "t_stat": round(t, 4),
            "p_valor": round(p, 6),
            "conclusao": conclusao,
        }

    def anova_setores(self) -> Dict:
        """Teste ANOVA one-way entre todos os setores."""
        grupos = [g["salario"].dropna().values for _,
                  g in self.df.groupby("setor")]

        if len(grupos) < 2:
            return {"f_stat": 0, "p_valor": 1.0, "conclusao": "Número insuficiente de grupos para ANOVA."}

        f_stat, p_val = stats.f_oneway(*grupos)
        return {
            "f_stat": round(f_stat, 4),
            "p_valor": round(p_val, 6),
            "conclusao": (
                "Rejeitar H0: há diferença significativa entre pelo menos dois setores."
                if p_val < 0.05
                else "Não rejeitar H0: médias salariais estatisticamente equivalentes."
            ),
        }

    # ------------------------------------------------------------------
    # 5. Ranking composto
    # ------------------------------------------------------------------

    def ranking_setores(self, peso_salario: float = 0.5, peso_emp: float = 0.3, peso_cresc: float = 0.2) -> pd.DataFrame:
        """
        Ranking ponderado de setores.
        """
        resumo = self.resumo_por_setor()[["media"]].copy()
        emp = self.taxa_empregabilidade("setor").rename("emp_pct")
        df_r = resumo.join(emp, how="inner")

        # Normalização Min-Max
        df_r["norm_salario"] = (df_r["media"] - df_r["media"].min()) / \
            (df_r["media"].max() - df_r["media"].min() + 1e-8)
        df_r["norm_emp"] = (df_r["emp_pct"] - df_r["emp_pct"].min()) / \
            (df_r["emp_pct"].max() - df_r["emp_pct"].min() + 1e-8)

        # Crescimento (se disponível, senão usa valor fixo)
        if "cresc" in self.df.columns:
            cresc = self.df.groupby("setor")["cresc"].mean()
            df_r = df_r.join(cresc.rename("cresc"))
            df_r["norm_cresc"] = (df_r["cresc"] - df_r["cresc"].min()) / \
                (df_r["cresc"].max() - df_r["cresc"].min() + 1e-8)
        else:
            df_r["norm_cresc"] = 0.5  # valor neutro

        df_r["score_final"] = (
            df_r["norm_salario"] * peso_salario +
            df_r["norm_emp"] * peso_emp +
            df_r["norm_cresc"] * peso_cresc
        ) * 100

        return (
            df_r[["media", "emp_pct", "score_final"]]
            .rename(columns={"media": "salario_medio"})
            .round(2)
            .sort_values("score_final", ascending=False)
        )
