"""
coleta_dados.py
---------------
Módulo de coleta e carregamento de dados públicos do mercado de trabalho brasileiro.
Fontes: IBGE (PNAD Contínua), CAGED e dados simulados.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from typing import Optional, List

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configurações globais
# ---------------------------------------------------------------------------
SETORES = [
    "Tecnologia", "Saúde", "Engenharias", "Administração",
    "Educação", "Direito", "Logística", "Construção Civil", "Comércio",
]

REGIOES = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]

ESCOLARIDADES = [
    "Fundamental Incompleto", "Fundamental Completo",
    "Médio Incompleto", "Médio Completo",
    "Superior Incompleto", "Superior Completo", "Pós-graduação",
]

PARAMS_SETOR = {
    "Tecnologia":       {"media": 9200,  "dp": 2400, "emp": 0.87, "cresc": 0.123},
    "Saúde":            {"media": 6800,  "dp": 1600, "emp": 0.82, "cresc": 0.087},
    "Engenharias":      {"media": 7500,  "dp": 2100, "emp": 0.76, "cresc": 0.062},
    "Administração":    {"media": 4100,  "dp": 1400, "emp": 0.63, "cresc": 0.035},
    "Educação":         {"media": 3600,  "dp":  900, "emp": 0.58, "cresc": 0.021},
    "Direito":          {"media": 5900,  "dp": 2800, "emp": 0.55, "cresc": 0.040},
    "Logística":        {"media": 3200,  "dp":  800, "emp": 0.51, "cresc": 0.028},
    "Construção Civil": {"media": 2800,  "dp":  700, "emp": 0.49, "cresc": 0.015},
    "Comércio":         {"media": 2400,  "dp":  600, "emp": 0.60, "cresc": 0.018},
}

MULT_REGIAO = {
    "Norte": 0.78, "Nordeste": 0.81, "Centro-Oeste": 1.02,
    "Sudeste": 1.18, "Sul": 1.07,
}

MULT_ESCOLARIDADE = {
    "Fundamental Incompleto": 0.52, "Fundamental Completo": 0.65,
    "Médio Incompleto": 0.78,       "Médio Completo": 0.90,
    "Superior Incompleto": 1.10,    "Superior Completo": 1.45,
    "Pós-graduação": 2.10,
}


class CarregadorDados:
    """Carrega dados reais (CAGED / PNAD) ou gera dataset simulado."""

    def __init__(self, seed: int = 42):
        np.random.seed(seed)

    # ------------------------------------------------------------------
    # Carregamento de dados reais
    # ------------------------------------------------------------------

    def carregar_caged_nacional(self, pasta: str = None, ano: int = 2025, meses: Optional[List[int]] = None) -> pd.DataFrame:
        """
        Carrega múltiplos arquivos do Novo CAGED (Brasil inteiro).
        """
        if pasta is None:
            pasta = f"dados/caged/{ano}"

        path = Path(pasta)
        if not path.exists():
            raise FileNotFoundError(
                f"Pasta não encontrada: {pasta}. Baixe os arquivos primeiro.")

        if meses is None:
            meses = range(1, 13)

        df_list = []
        for mes in meses:
            arquivo = path / f"NOVO_CAGED_{ano}{mes:02d}.txt"
            if arquivo.exists():
                logger.info(f"Carregando CAGED {ano}-{mes:02d}...")
                chunk_list = []
                for chunk in pd.read_csv(
                    arquivo,
                    sep=";",
                    encoding="utf-8",
                    dtype=str,
                    low_memory=False,
                    chunksize=400000
                ):
                    chunk.columns = [c.lower().strip() for c in chunk.columns]

                    if "salario_mensal" in chunk.columns:
                        chunk["salario_mensal"] = pd.to_numeric(
                            chunk["salario_mensal"].str.replace(",", "."), errors="coerce"
                        )
                    if "idade" in chunk.columns:
                        chunk["idade"] = pd.to_numeric(
                            chunk["idade"], errors="coerce")

                    chunk_list.append(chunk)

                df_mes = pd.concat(chunk_list, ignore_index=True)
                df_list.append(df_mes)
            else:
                logger.warning(f"Arquivo não encontrado: {arquivo}")

        df = pd.concat(
            df_list, ignore_index=True) if df_list else pd.DataFrame()

        # Padronização
        rename_map = {
            "salario_mensal": "salario",
            "grau_instrucao": "escolaridade",
            "subatividade_ibge": "setor",
            "uf": "uf",
        }
        df.rename(columns=rename_map, inplace=True)

        self._padronizar_colunas(df)

        logger.info(
            f"✅ CAGED Nacional carregado: {len(df):,} registros | {df.get('uf', pd.Series()).nunique()} UFs")
        return df

    def carregar_pnad(self, caminho: str, tipo: str = "trimestral") -> pd.DataFrame:
        """
        Carrega microdados da PNAD Contínua.
        """
        path = Path(caminho)
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")

        logger.info(f"Carregando PNAD Contínua ({tipo}): {caminho}")

        try:
            df = pd.read_csv(caminho, sep=";", encoding="latin-1",
                             dtype=str, low_memory=False)
            logger.info("Arquivo lido como CSV separado por ';'")
        except Exception:
            logger.warning("Tentando leitura fixed-width...")
            df = pd.read_fwf(caminho, header=None,
                             dtype=str, encoding="latin-1")

        df.columns = [c.lower().strip() for c in df.columns]

        # Renomeação de colunas comuns da PNAD
        rename_map = {
            "vd4020": "salario",
            "vd4019": "salario",
            "v8005":  "idade",
            "vd3005": "escolaridade",
            "vd4002": "empregado",
            "uf":     "uf",
            "v1022":  "regiao",
        }
        df.rename(columns=rename_map, inplace=True)

        # Conversões numéricas
        for col in ["salario", "idade"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Empregado booleano
        if "empregado" in df.columns:
            df["empregado"] = df["empregado"].astype(
                float).fillna(0).astype(bool)

        self._mapear_escolaridade_pnad(df)
        self._padronizar_colunas(df)

        logger.info(f"✅ PNAD Contínua carregada: {len(df):,} registros")
        return df

    def _mapear_escolaridade_pnad(self, df: pd.DataFrame):
        """Mapeia códigos de escolaridade da PNAD."""
        escolaridade_map = {
            "1": "Fundamental Incompleto",
            "2": "Fundamental Completo",
            "3": "Médio Incompleto",
            "4": "Médio Completo",
            "5": "Superior Incompleto",
            "6": "Superior Completo",
            "7": "Pós-graduação",
        }
        if "escolaridade" in df.columns:
            df["escolaridade"] = df["escolaridade"].astype(
                str).map(escolaridade_map).fillna("Não informado")

    # ------------------------------------------------------------------
    # Dataset simulado
    # ------------------------------------------------------------------

    def gerar_dados_simulados(self, n: int = 5000) -> pd.DataFrame:
        """Gera dataset sintético realista."""
        registros = []
        n_por_setor = n // len(SETORES)
        resto = n % len(SETORES)

        for i, setor in enumerate(SETORES):
            qtd = n_por_setor + (1 if i < resto else 0)
            p = PARAMS_SETOR[setor]

            for _ in range(qtd):
                regiao = np.random.choice(REGIOES)
                esc = np.random.choice(ESCOLARIDADES, p=self._dist_esc(setor))

                mult_r = MULT_REGIAO[regiao]
                mult_e = MULT_ESCOLARIDADE[esc]

                salario_base = np.random.lognormal(
                    mean=np.log(p["media"] * mult_r * mult_e),
                    sigma=0.42
                )
                salario = max(1412.0, round(salario_base, 2))

                empregado = np.random.random() < p["emp"]
                sexo = np.random.choice(["M", "F"])
                idade = int(np.clip(np.random.normal(35, 9), 18, 68))
                mes = np.random.choice([f"2025-{m:02d}" for m in range(1, 13)])

                registros.append({
                    "setor": setor,
                    "regiao": regiao,
                    "escolaridade": esc,
                    "salario": salario,
                    "empregado": empregado,
                    "sexo": sexo,
                    "idade": idade,
                    "mes": mes,
                })

        df = pd.DataFrame(registros)

        # Garantia de colunas
        colunas_esperadas = ["setor", "regiao", "escolaridade",
                             "salario", "empregado", "sexo", "idade", "mes"]
        for col in colunas_esperadas:
            if col not in df.columns:
                df[col] = None

        logger.info(f"Dataset simulado gerado: {len(df):,} registros")
        return df

    # ------------------------------------------------------------------
    # Métodos auxiliares
    # ------------------------------------------------------------------

    @staticmethod
    def _dist_esc(setor: str) -> list:
        """Distribuição de escolaridade por setor."""
        base = [0.05, 0.08, 0.08, 0.25, 0.15, 0.25, 0.14]
        if setor in ("Tecnologia", "Engenharias", "Saúde"):
            base = [0.01, 0.02, 0.02, 0.10, 0.10, 0.45, 0.30]
        elif setor in ("Comércio", "Logística", "Construção Civil"):
            base = [0.10, 0.15, 0.15, 0.35, 0.10, 0.12, 0.03]

        total = sum(base)
        return [v / total for v in base]

    def _padronizar_colunas(self, df: pd.DataFrame) -> None:
        """Padroniza colunas para compatibilidade com o pipeline."""
        rename_map = {
            "vd4020": "salario",
            "vd4019": "salario",
            "v8005":  "idade",
            "v4032":  "empregado",
        }
        df.rename(columns=rename_map, inplace=True)

        if "empregado" in df.columns:
            df["empregado"] = df["empregado"].map(
                {1: True, 0: False, True: True, False: False})
            df["empregado"] = df["empregado"].fillna(False)


if __name__ == "__main__":
    # Teste rápido
    cd = CarregadorDados(seed=42)
    df = cd.gerar_dados_simulados(3000)
    print(df.head())
    print("\nColunas:", df.columns.tolist())
    print("Setores:", sorted(df["setor"].unique()))
