# =============================================================================
# PROJETO FINAL: STREAM VISION - ANÁLISE DE DADOS DE CONSUMO
# PARTICIPANTES: [Eduardo Paulo, Constantino Esper, Daniel Freitas, Bruno Fernandes]
# =============================================================================

import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt
import random

DB_CONFIG = {
    'host': 'localhost',
    'user': 'senai',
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

# =============================================================================
# FASE 1: EXTRAÇÃO DE DADOS (MySQL & Mock Data)
# =============================================================================

def gerar_dados_mock():
    """Gera um DataFrame de dados de teste para execução local sem DB."""
    print("--- GERANDO DADOS DE TESTE (MOCK DATA) ---")
    
    data = {
        'minutos_assistidos': [random.randint(5, 120) for _ in range(500)],
        'Pais': random.choices(['Brasil', 'EUA', 'Portugal', 'México', 'Canadá'], k=500, weights=[0.4, 0.2, 0.2, 0.1, 0.1]),
        'Genero': random.choices(['Ação', 'Comédia', 'Documentário', 'Sci-Fi', 'Romance'], k=500, weights=[0.3, 0.25, 0.15, 0.2, 0.1]),
        'Nome_Usuario': [f'User_{i}' for i in random.choices(range(1, 30), k=500)],
        'ID_Visualizacao': range(1, 501),
        'id_usuario': random.choices(range(1, 30), k=500),
    }
    df = pd.DataFrame(data)
    print(f"DataFrame de mock data gerado com {len(df)} linhas.")
    return df


def obter_dados_streamvision():
    """Tenta conectar ao MySQL e extrair dados; usa mock data como fallback."""
    print("--- FASE 1: Extração de Dados ---")
    conexao = None
    df = None
    
    try:
        print("1. Tentando conectar ao MySQL...")
        conexao = mysql.connector.connect(**DB_CONFIG)
        
        if conexao.is_connected():
            print("Conexão com o MySQL bem-sucedida! Extraindo dados...")
            df = pd.read_sql_query(SQL_QUERY, conexao)
            print(f"Dados extraídos com sucesso: {len(df)} linhas.")
        else:
            print("AVISO: Conexão MySQL falhou. Usando dados de teste.")
            df = gerar_dados_mock()
            
    except mysql.connector.Error as err:
        print(f"ERRO DE CONEXÃO: {err}. Usando dados de teste.")
        df = gerar_dados_mock()
        
    finally:
        if conexao and conexao.is_connected():
            conexao.close()
            print("Conexão com o MySQL fechada.")

    if df is not None and not df.empty:
        # Garantir tipos de coluna, conforme visto nos notebooks
        df['minutos_assistidos'] = pd.to_numeric(df['minutos_assistidos'], errors='coerce')
        df.dropna(subset=['minutos_assistidos'], inplace=True)
        return df
    return None

# =============================================================================
# FASE 2: ANÁLISE DE DADOS (Pandas GroupBy e Filtros)
# =============================================================================

def processar_dados(df_completo):
    print("\n--- FASE 2: Análise de KPIs ---")
    
    # PERGUNTA 1: O que prende o público? (Gênero com mais minutos assistidos)
    print("2.1. Analisando Top Gêneros (Minutos Assistidos)...")
    kpi_genero = df_completo.groupby('Genero')['minutos_assistidos'].sum()
    kpi_genero = kpi_genero.sort_values(ascending=False).head(5)
    
    # PERGUNTA 2: Onde estamos a crescer? (País com mais visualizações)
    print("2.2. Analisando Top Países (Contagem de Visualizações)...")
    kpi_pais = df_completo.groupby('Pais')['ID_Visualizacao'].count()
    kpi_pais = kpi_pais.sort_values(ascending=False).head(5)

    # PERGUNTA 3: Qual o perfil do "Super Usuário"? (Top 3 clientes que mais assistem)
    print("2.3. Analisando o Perfil do Super Usuário...")
    kpi_usuario = df_completo.groupby(['id_usuario', 'Nome_Usuario'])['minutos_assistidos'].sum()
    kpi_usuario = kpi_usuario.sort_values(ascending=False).head(3)
    
    print(f"\nResultado Top Gêneros:\n{kpi_genero.to_string()}")
    print(f"\nResultado Top Países:\n{kpi_pais.to_string()}")
    print(f"\nResultado Super Usuário:\n{kpi_usuario.to_string()}")

    return kpi_genero, kpi_pais, kpi_usuario

# =============================================================================
# FASE 3: VISUALIZAÇÃO (Matplotlib)
# =============================================================================

def gerar_relatorio_visual(kpi_genero, kpi_pais, kpi_usuario):
    """Gera um dashboard com 3 gráficos para as 3 perguntas."""
    print("\n--- FASE 3: Geração do Dashboard Visual ---")
    plt.style.use('seaborn-v0_8-darkgrid')
    
    # 1. Configurar o Dashboard (3 gráficos em linha)
    fig, axes = plt.subplots(1, 3, figsize=(22, 7))
    fig.suptitle('StreamVision - Análise Crucial de Consumo', fontsize=18, fontweight='bold', color='#2c3e50')
    
    # --- GRÁFICO 1: TOP GÊNEROS (Barra - O que prende o público?) ---
    kpi_genero.plot(kind='bar', ax=axes[0], color='#3498db', edgecolor='black')
    axes[0].set_title('Top 5 Gêneros (Minutos Assistidos)', fontsize=14)
    axes[0].set_ylabel('Total de Minutos (M)', fontsize=12)
    axes[0].set_xlabel('Gênero', fontsize=12)
    axes[0].tick_params(axis='x', rotation=45)
    
    # --- GRÁFICO 2: TOP PAÍSES (Pizza - Onde estamos a crescer?) ---
    # Cores personalizadas
    cores_pais = ['#f39c12', '#e74c3c', '#9b59b6', '#2ecc71', '#1abc9c']
    
    axes[1].pie(
        kpi_pais, 
        labels=kpi_pais.index, 
        autopct='%1.1f%%', 
        startangle=90, 
        colors=cores_pais,
        wedgeprops={'edgecolor': 'black', 'linewidth': 0.5}
    )
    axes[1].set_title('Top 5 Países (Total de Visualizações)', fontsize=14)
    axes[1].axis('equal') # Garantir que seja um círculo
    
    # --- GRÁFICO 3: SUPER USUÁRIOS (Barra Horizontal - Perfil) ---
    kpi_usuario_plot = kpi_usuario.sort_values(ascending=True)
    
    # Usa o Nome_Usuario como label (segundo nível do MultiIndex)
    nomes_usuarios = [idx[1] for idx in kpi_usuario_plot.index]
    
    kpi_usuario_plot.plot(
        kind='barh', 
        ax=axes[2], 
        color=['#7f8c8d', '#55efc4', '#00b894'], 
        edgecolor='black'
    )
    axes[2].set_title('Top 3 Super Usuários (Minutos Assistidos)', fontsize=14)
    axes[2].set_xlabel('Total de Minutos (M)', fontsize=12)
    axes[2].set_ylabel('Usuário', fontsize=12)
    axes[2].set_yticklabels(nomes_usuarios)
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.95]) # Ajusta layout para a super title
    plt.show()

# =============================================================================
# FASE 4: EXECUÇÃO PRINCIPAL (Refatoração)
# =============================================================================

def main():
    print("--- INICIANDO SISTEMA STREAMVISION ---")
    
    # 1. Extração
    df_completo = obter_dados_streamvision()
    
    if df_completo is not None:
        # 2. Análise
        kpi_genero, kpi_pais, kpi_usuario = processar_dados(df_completo)
        
        # 3. Visualização
        gerar_relatorio_visual(kpi_genero, kpi_pais, kpi_usuario)
        
    else:
        print("\nERRO FATAL: Não foi possível obter dados para análise (nem do DB, nem mock data).")
    
    print("\n--- PROJETO STREAMVISION CONCLUÍDO COM SUCESSO! ---")


if __name__ == "__main__":
    main()