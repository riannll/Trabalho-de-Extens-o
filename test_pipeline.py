"""
test_pipeline.py
---------------
Script para testar todo o pipeline do Dashboard de Empregabilidade e Renda.

Execução:
    python test_pipeline.py
"""

from fila_metricas import FilaMetricas
from visualizacao import Visualizador
from analise_estatistica import AnalisadorEstatistico
from coleta_dados import CarregadorDados
import sys
from pathlib import Path

# Adiciona o diretório atual ao path
sys.path.insert(0, str(Path(__file__).parent))


def testar_pipeline():
    print("=" * 70)
    print("🧪 TESTE COMPLETO DO PIPELINE - DASHBOARD DE EMPREGABILIDADE")
    print("=" * 70)

    # ------------------------------------------------------------------
    # 1. Carregamento de dados
    # ------------------------------------------------------------------
    print("\n[1/4] Gerando dados simulados...")
    cd = CarregadorDados(seed=42)
    df = cd.gerar_dados_simulados(n=8000)

    print(f"   ✅ Dataset gerado: {len(df):,} registros")
    print(
        f"   Setores: {df['setor'].nunique()} | Regiões: {df['regiao'].nunique()}")

    # ------------------------------------------------------------------
    # 2. KPIs
    # ------------------------------------------------------------------
    print("\n[2/4] Calculando KPIs...")
    fila = FilaMetricas()
    fila.adicionar_kpi(
        "Salário Médio", df["salario"].mean(), formato="currency")
    fila.adicionar_kpi("Taxa de Empregabilidade",
                       df["empregado"].mean() * 100, formato="percent")
    fila.adicionar_kpi("Idade Média", df["idade"].mean())

    print("\n── KPIs ──────────────────────────────────────")
    for kpi in fila.listar():
        print(kpi)

    # ------------------------------------------------------------------
    # 3. Análise Estatística
    # ------------------------------------------------------------------
    print("\n[3/4] Executando análises estatísticas...")
    ae = AnalisadorEstatistico(df)

    print("\nResumo por Setor (top 3):")
    resumo = ae.resumo_por_setor()
    print(resumo[["media", "mediana", "dp", "n"]].head(3))

    print("\nCorrelação Escolaridade × Salário:")
    corr = ae.correlacao_escolaridade_renda()
    print(
        f"   Pearson r = {corr['coeficiente']:.4f} | p = {corr['p_valor']:.4f}")
    print(f"   → {corr['interpretacao']}")

    print("\nTeste ANOVA entre setores:")
    anova = ae.anova_setores()
    print(f"   F = {anova['f_stat']:.4f} | p = {anova['p_valor']:.4f}")
    print(f"   {anova['conclusao']}")

    ranking = ae.ranking_setores()
    print("\nTop 3 Setores no Ranking:")
    print(
        ranking[["salario_medio", "empregabilidade_pct", "score_final"]].head(3))

    # ------------------------------------------------------------------
    # 4. Visualizações
    # ------------------------------------------------------------------
    print("\n[4/4] Gerando visualizações...")
    viz = Visualizador(df, output_dir="outputs_teste/")

    viz.grafico_salario_por_setor()
    viz.grafico_distribuicao_normal(setor="Tecnologia")
    viz.grafico_correlacao_escolaridade()
    viz.grafico_ranking(ranking["score_final"])
    viz.grafico_empregabilidade_regiao()
    viz.grafico_evolucao_temporal()

    print("\n✅ Todos os gráficos foram salvos na pasta 'outputs_teste/'")
    print("\n" + "=" * 70)
    print("🎉 TESTE DO PIPELINE CONCLUÍDO COM SUCESSO!")
    print("=" * 70)


if __name__ == "__main__":
    testar_pipeline()
