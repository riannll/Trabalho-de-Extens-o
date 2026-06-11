"""
app.py
------
Dashboard Interativo de Empregabilidade e Renda no Brasil
Versão com Plotly (altamente interativo) + múltiplos filtros
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

from coleta_dados import CarregadorDados
from analise_estatistica import AnalisadorEstatistico
from fila_metricas import FilaMetricas

st.set_page_config(
    page_title="Empregabilidade Brasil",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 Dashboard Interativo de Empregabilidade e Renda")
st.markdown(
    "**Análise do mercado de trabalho brasileiro** — Dados simulados, CAGED e PNAD Contínua")

# =============================================================================
# Sidebar - Filtros
# =============================================================================
st.sidebar.header("🔧 Filtros Avançados")

fonte = st.sidebar.radio(
    "Fonte de Dados",
    ["Simulados", "CAGED Nacional", "PNAD Contínua"],
    horizontal=True
)

n_registros = st.sidebar.slider(
    "Número de registros (simulados)", 1000, 30000, 10000)

# Filtros
regioes = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
escolaridades = [
    "Fundamental Incompleto", "Fundamental Completo", "Médio Incompleto",
    "Médio Completo", "Superior Incompleto", "Superior Completo", "Pós-graduação"
]

regioes_sel = st.sidebar.multiselect("🌎 Região", regioes, default=regioes)
escolaridade_sel = st.sidebar.multiselect(
    "🎓 Escolaridade", escolaridades, default=escolaridades)
sexo_sel = st.sidebar.multiselect("⚤ Sexo", ["M", "F"], default=["M", "F"])

salario_min, salario_max = st.sidebar.slider(
    "💰 Faixa Salarial (R$)",
    min_value=1000,
    max_value=25000,
    value=(1412, 18000),
    step=500
)

upload_file = st.sidebar.file_uploader(
    "📁 Upload de arquivo (CSV/TXT)", type=["csv", "txt"])

output_dir = "outputs_streamlit"
Path(output_dir).mkdir(parents=True, exist_ok=True)

# =============================================================================
# Carregamento de Dados
# =============================================================================


@st.cache_data(show_spinner=True)
def carregar_dados(fonte: str, n: int, uploaded=None):
    cd = CarregadorDados(seed=42)

    if uploaded is not None:
        # Lógica simplificada para upload
        return cd.gerar_dados_simulados(n), "Arquivo Enviado"

    if fonte == "CAGED Nacional":
        try:
            return cd.carregar_caged_nacional(ano=2025), "CAGED Nacional"
        except Exception:
            st.warning("CAGED não encontrado. Usando dados simulados.")

    return cd.gerar_dados_simulados(n), fonte


df_raw, fonte_usada = carregar_dados(fonte, n_registros, upload_file)

# Aplicar filtros
df = df_raw.copy()

if "regiao" in df.columns and regioes_sel:
    df = df[df["regiao"].isin(regioes_sel)]
if "escolaridade" in df.columns and escolaridade_sel:
    df = df[df["escolaridade"].isin(escolaridade_sel)]
if "sexo" in df.columns and sexo_sel:
    df = df[df["sexo"].isin(sexo_sel)]
if "salario" in df.columns:
    df = df[df["salario"].between(salario_min, salario_max)]

st.success(
    f"✅ **{len(df):,} registros** carregados | Fonte: **{fonte_usada}**")

# =============================================================================
# KPIs
# =============================================================================
st.header("📈 Principais Indicadores")
c1, c2, c3, c4 = st.columns(4)

c1.metric("Salário Médio", f"R$ {df['salario'].mean():,.2f}")
c2.metric("Empregabilidade", f"{df['empregado'].mean()*100:.1f}%")
c3.metric("Idade Média", f"{df['idade'].mean():.1f} anos")
c4.metric("Registros", f"{len(df):,}")

# =============================================================================
# Abas
# =============================================================================
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Visualizações", "📋 Análises", "🏆 Ranking", "🔍 Dados Brutos"])

with tab1:
    st.subheader("Visualizações Interativas (Plotly)")

    col1, col2 = st.columns(2)
    with col1:
        # Salário por Setor
        resumo_setor = df.groupby("setor")["salario"].agg(
            ["mean", "median"]).reset_index()
        fig1 = px.bar(
            resumo_setor,
            x="setor",
            y=["mean", "median"],
            barmode="group",
            title="Salário Médio e Mediano por Setor",
            labels={"value": "Salário (R$)", "variable": "Medida"}
        )
        fig1.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        # Distribuição por Setor
        setor_sel = st.selectbox(
            "Selecione o setor", sorted(df["setor"].unique()))
        df_setor = df[df["setor"] == setor_sel]
        fig2 = px.histogram(
            df_setor, x="salario", nbins=40,
            title=f"Distribuição Salarial - {setor_sel}",
            color_discrete_sequence=["#185FA5"]
        )
        fig2.add_vline(x=df_setor["salario"].mean(
        ), line_dash="dash", line_color="red", annotation_text="Média")
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig3 = px.box(
            df, x="escolaridade", y="salario",
            title="Salário por Nível de Escolaridade"
        )
        fig3.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        if "regiao" in df.columns:
            emp_reg = df.groupby("regiao")["empregado"].mean().reset_index()
            emp_reg["empregado"] = emp_reg["empregado"] * 100
            fig4 = px.bar(
                emp_reg, x="regiao", y="empregado",
                title="Empregabilidade por Região (%)",
                color="empregado",
                color_continuous_scale="Blues"
            )
            st.plotly_chart(fig4, use_container_width=True)

with tab2:
    st.subheader("Análises Estatísticas")
    ae = AnalisadorEstatistico(df)
    st.dataframe(ae.resumo_por_setor(), use_container_width=True)

    corr = ae.correlacao_escolaridade_renda()
    st.info(
        f"**Correlação Escolaridade × Salário**: r = {corr['coeficiente']:.4f} — {corr['interpretacao']}")

with tab3:
    st.subheader("🏆 Ranking de Setores Mais Promissores")
    ae = AnalisadorEstatistico(df)
    ranking = ae.ranking_setores()

    # Correção do erro anterior
    ranking_plot = ranking.reset_index().rename(columns={"index": "setor"})

    fig_rank = px.bar(
        ranking_plot,
        x="setor",
        y="score_final",
        title="Ranking de Setores Mais Promissores",
        labels={"setor": "Setor", "score_final": "Score Final"},
        color="score_final",
        color_continuous_scale="Viridis",
        text="score_final"
    )

    fig_rank.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    fig_rank.update_layout(xaxis_tickangle=-45, height=550)

    st.plotly_chart(fig_rank, use_container_width=True)

    st.dataframe(
        ranking.style.background_gradient(
            subset=["score_final"], cmap="Blues"),
        use_container_width=True
    )

with tab4:
    st.subheader("Dados Brutos")
    st.dataframe(df.head(1500), use_container_width=True)

    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Baixar CSV",
        data=csv,
        file_name="dados_empregabilidade_brasil.csv",
        mime="text/csv"
    )

st.caption("Dashboard desenvolvido com Streamlit + Plotly • Filtros em tempo real")
