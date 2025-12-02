# agl_dashboard.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="AGL - Analisador de Acessos",
    layout="wide"
)

st.title("AGL – Analisador de Acessos à Empilhadeira")

uploaded_file = st.sidebar.file_uploader(
    "Envie o arquivo CSV de eventos da empilhadeira",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Envie um arquivo CSV para iniciar a análise.")
    st.stop()

# leitura
df = pd.read_csv(uploaded_file, engine="python")

st.subheader("Prévia dos dados brutos")
st.dataframe(df.head())

# função para localizar colunas
col_map = {c.strip().lower(): c for c in df.columns}
def get_col(possiveis):
    for p in possiveis:
        if p in col_map:
            return col_map[p]
    return None

col_datahora     = get_col(["data/hora", "datahora", "data_hora", "data"])
col_empilhadeira = get_col(["empilhadeira"])
col_tag          = get_col(["tag"])
col_resultado    = get_col(["resultado", "status"])

# normalização
df_norm = df.copy()
df_norm = df_norm.rename(columns={
    col_empilhadeira: "Empilhadeira",
    col_tag: "Tag",
    col_resultado: "Resultado",
    **({col_datahora: "DataHora"} if col_datahora else {})
})
df_norm["Resultado"] = df_norm["Resultado"].astype(str).str.upper().str.strip()

# cálculos
mask_aut = df_norm["Resultado"].str.contains("AUTORIZ")
aut = df_norm[mask_aut]
neg = df_norm[~mask_aut]

total = len(df_norm)
n_aut = len(aut)
n_neg = len(neg)
perc_aut = (n_aut / total * 100) if total > 0 else 0
perc_neg = (n_neg / total * 100) if total > 0 else 0

# KPIs
st.subheader("Indicadores gerais (KPI)")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total de acessos", total)
with col2:
    st.metric("Autorizados", n_aut, f"{perc_aut:.1f}%")
with col3:
    st.metric("Não autorizados", n_neg, f"{perc_neg:.1f}%")

st.markdown("---")

# gráfico pizza
st.subheader("Distribuição de acessos (Autorizado x Não autorizado)")
fig1, ax1 = plt.subplots()
ax1.pie([n_aut, n_neg], labels=["Autorizados", "Não autorizados"], autopct="%1.1f%%")
ax1.axis("equal")
st.pyplot(fig1)

st.markdown("---")

# acessos por TAG
if "Tag" in df_norm.columns:
    st.subheader("Acessos por TAG")
    acessos_por_tag = df_norm["Tag"].value_counts()
    st.bar_chart(acessos_por_tag)

st.markdown("---")

# acessos por empilhadeira
if "Empilhadeira" in df_norm.columns:
    st.subheader("Acessos por empilhadeira")
    acessos_por_emp = df_norm["Empilhadeira"].value_counts()
    st.bar_chart(acessos_por_emp)

st.markdown("---")

st.subheader("Base de eventos normalizada")
st.dataframe(df_norm)
