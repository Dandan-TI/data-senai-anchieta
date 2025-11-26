# =============================================================================
# STREAMLIT DASHBOARD – STREAMVISION
# =============================================================================

import streamlit as st
import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt
import random

# -----------------------------------------------------------------------------
# CONFIGURAÇÃO DO BANCO
# -----------------------------------------------------------------------------
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'streamvision_db'
}

SQL_QUERY = """
    SELECT
        V.minutos_assistidos,
        U.pais AS Pais,
        C.genero AS Genero,
        U.nome AS Nome_Usuario,
        V.id_view AS ID_Visualizacao,
        V.id_usuario
    FROM
        Visualizacoes V
    INNER JOIN
        Usuarios U ON V.id_usuario = U.id_usuario
    INNER JOIN
        Conteudos C ON V.id_conteudo = C.id_conteudo;
    """

# -----------------------------------------------------------------------------
# FUNÇÕES DE EXTRAÇÃO
# -----------------------------------------------------------------------------

def gerar_dados_mock():
    data = {
        'minutos_assistidos': [random.randint(5, 120) for _ in range(500)],
        'Pais': random.choices(['Brasil', 'EUA', 'Portugal', 'México', 'Canadá'], k=500),
        'Genero': random.choices(['Ação', 'Comédia', 'Documentário', 'Sci-Fi', 'Romance'], k=500),
        'Nome_Usuario': [f'User_{i}' for i in random.choices(range(1, 30), k=500)],
        'ID_Visualizacao': range(1, 501),
        'id_usuario': random.choices(range(1, 30), k=500),
    }
    return pd.DataFrame(data)


def obter_dados_streamvision():
    try:
        conexao = mysql.connector.connect(**DB_CONFIG)

        if conexao.is_connected():
            df = pd.read_sql(SQL_QUERY, conexao)
            return df
        else:
            return gerar_dados_mock()

    except:
        return gerar_dados_mock()


# -----------------------------------------------------------------------------
# PROCESSAMENTO (KPIs)
# -----------------------------------------------------------------------------

def calcular_kpis(df):
    kpi_genero = df.groupby('Genero')['minutos_assistidos'].sum().sort_values(ascending=False).head(5)
    kpi_pais = df.groupby('Pais')['ID_Visualizacao'].count().sort_values(ascending=False).head(5)
    kpi_usuario = df.groupby(['id_usuario', 'Nome_Usuario'])['minutos_assistidos'].sum().sort_values(ascending=False).head(3)
    return kpi_genero, kpi_pais, kpi_usuario


# -----------------------------------------------------------------------------
# INTERFACE STREAMLIT
# -----------------------------------------------------------------------------

st.set_page_config(page_title="StreamVision Dashboard", layout="wide")

st.title("📊 StreamVision – Dashboard Analítico")
st.write("Análise de consumo de conteúdo por gênero, país e usuários.")

# Carregar dados
df = obter_dados_streamvision()

# ----------------------------- SIDEBAR -----------------------------
st.sidebar.header("Filtros")

# FILTRO DE GÊNERO
generos_unicos = sorted(df["Genero"].unique())
genero_filtro = st.sidebar.multiselect("Filtrar por Gênero", generos_unicos, default=generos_unicos)

# FILTRO DE PAÍS
paises_unicos = sorted(df["Pais"].unique())
pais_filtro = st.sidebar.multiselect("Filtrar por País", paises_unicos, default=paises_unicos)

# Aplicar filtros
df = df[df["Genero"].isin(genero_filtro)]
df = df[df["Pais"].isin(pais_filtro)]

# Calcular KPIs após filtros
kpi_genero, kpi_pais, kpi_usuario = calcular_kpis(df)

# -----------------------------------------------------------------------------
# ABAS DO DASHBOARD
# -----------------------------------------------------------------------------

aba1, aba2, aba3 = st.tabs(["📁 Dados", "📊 Visualizações", "📤 Exportar CSV"])

# ================================
# 📁 ABA 1 – DADOS
# ================================
with aba1:
    st.subheader("📁 Dados Utilizados no Dashboard")
    st.dataframe(df, use_container_width=True)

# ================================
# 📊 ABA 2 – GRÁFICOS
# ================================
with aba2:
    st.header("📈 Análises Principais")

    col1, col2, col3 = st.columns(3)

    # --- GRÁFICO 1: GÊNEROS ---
    with col1:
        st.subheader("Top 5 Gêneros")
        fig, ax = plt.subplots()
        kpi_genero.plot(kind='bar', ax=ax)
        ax.set_ylabel("Minutos assistidos")
        st.pyplot(fig)

    # --- GRÁFICO 2: PAÍSES ---
    with col2:
        st.subheader("Top 5 Países")
        fig, ax = plt.subplots()
        ax.pie(kpi_pais, labels=kpi_pais.index, autopct='%1.1f%%', startangle=90)
        ax.axis('equal')
        st.pyplot(fig)

    # --- GRÁFICO 3: SUPER USUÁRIOS ---
    with col3:
        st.subheader("Top 3 Super Usuários")
        fig, ax = plt.subplots()
        kpi_usuario.sort_values().plot(kind='barh', ax=ax)
        ax.set_xlabel("Minutos assistidos")
        st.pyplot(fig)

# ================================
# 📤 ABA 3 – EXPORTAR CSV
# ================================
with aba3:
    st.header("📤 Exportar Dados em CSV")

    st.write("Clique no botão abaixo para baixar **todos os dados filtrados**:")

    csv = df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="📥 Baixar CSV",
        data=csv,
        file_name="streamvision_dados.csv",
        mime="text/csv"
    )

    st.success("Arquivo pronto para download!")

# -----------------------------------------------------------------------------
# FINAL
# -----------------------------------------------------------------------------

st.success("Dashboard carregado com sucesso!")

