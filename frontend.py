import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
from scipy.fft import fft, fftfreq

# --- Configuração da Página (Ícone e Título da Aba) ---
st.set_page_config(
    layout="wide", 
    page_title="Monitoramento de Rolamentos",
    page_icon="⚙️"
)

# --- Configuração da API ---
API_BASE_URL = "http://127.0.0.1:8000/v1" 

# --- CSS CUSTOMIZADO (A MÁGICA ACONTECE AQUI) ---
# Isso injeta estilo CSS para deixar os cartões bonitos e remover espaços vazios
st.markdown("""
<style>
    /* Ajusta o topo da página */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }
    
    /* Estilo para os Cards de Métricas (KPIs) */
    div[data-testid="stMetric"] {
        background-color: #2b313e; /* Cor de fundo escura (se usar tema dark) ou #f0f2f6 (light) */
        border: 1px solid #4e5666;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.2);
        color: white; /* Força texto branco se o fundo for escuro */
    }
    
    /* Títulos das métricas */
    div[data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        color: #adb5bd;
    }

    /* Valores das métricas */
    div[data-testid="stMetricValue"] {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ffffff;
    }
    
    /* Linhas separadoras mais sutis */
    hr {
        margin-top: 1rem;
        margin-bottom: 1rem;
        border: 0;
        border-top: 1px solid #4e5666;
    }
</style>
""", unsafe_allow_html=True)

# --- Função de Helper para o FFT ---
def calculate_fft(data_series, time_spacing):
    N = len(data_series)
    if N == 0 or time_spacing == 0 or np.isnan(time_spacing):
        return np.array([]), np.array([])
    y = np.array(data_series)
    yf = fft(y)
    amplitude = 2.0/N * np.abs(yf[0:N//2])
    xf = fftfreq(N, time_spacing)[:N//2]
    positive_mask = xf >= 0
    return xf[positive_mask], amplitude[positive_mask]

# --- Função Principal de Renderização ---
def renderizar_graficos(data_inicio, data_fim, titulo_secao):
    params = {
        "inicio": data_inicio.isoformat(),
        "fim": data_fim.isoformat()
    }
    
    try:
        with st.spinner('Conectando ao banco de dados...'):
            response = requests.get(f"{API_BASE_URL}/api/dados", params=params)
            response.raise_for_status() 
            dados = response.json()

        if dados:
            df = pd.DataFrame(dados)
            df['timestamp_esp'] = pd.to_datetime(df['timestamp_esp'], format='mixed')
            df = df.sort_values(by='timestamp_esp')
            df.dropna(subset=['x', 'y', 'z'], inplace=True)

            # --- KPIs (Cards Estilizados) ---
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("📡 Registros", len(df))
            with col2:
                max_x = df['x'].max()
                st.metric("💥 Máx Vibração X", f"{max_x:.2f} g", delta=f"{max_x - 1.0:.2f} ref" if max_x > 1.0 else None, delta_color="inverse")
            with col3:
                max_y = df['y'].max()
                st.metric("💥 Máx Vibração Y", f"{max_y:.2f} g", delta=f"{max_y - 1.0:.2f} ref" if max_y > 1.0 else None, delta_color="inverse")
            with col4:
                st.metric("🕒 Última Leitura", df['timestamp_esp'].iloc[-1].strftime('%H:%M:%S'))

            st.markdown("---")

            # --- Layout dos Gráficos ---
            # 1. Domínio do Tempo
            st.subheader(f"📉 {titulo_secao} - Domínio do Tempo")
            
            # Ajuste de cores do Plotly para combinar com visual profissional
            fig_tempo = px.line(
                df,
                x='timestamp_esp',
                y=['x', 'y', 'z'],
                labels={'timestamp_esp': 'Tempo', 'value': 'Amplitude (g)', 'variable': 'Eixo'},
                height=380,
                color_discrete_sequence=["#00f2c3", "#ff6b6b", "#1c83e1"] # Cores Neon/Tech
            )
            # Fundo transparente e layout limpo
            fig_tempo.update_layout(
                hovermode="x unified",
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"), # Adapte se usar tema claro
                margin=dict(l=20, r=20, t=30, b=20),
                legend=dict(orientation="h", y=1.1)
            )
            fig_tempo.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#444')
            fig_tempo.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#444')
            
            st.plotly_chart(fig_tempo, use_container_width=True)

            # 2. FFT (Lado a Lado com Tabela se quiser, ou full width)
            st.subheader("📊 Análise Espectral (FFT)")
            time_diff_seconds = df['timestamp_esp'].diff().median().total_seconds()
            
            if time_diff_seconds > 0:
                freq_x, amp_x = calculate_fft(df['x'], time_diff_seconds)
                freq_y, amp_y = calculate_fft(df['y'], time_diff_seconds)

                df_fft_x = pd.DataFrame({'Frequência (Hz)': freq_x, 'Amplitude': amp_x, 'Eixo': 'X'})
                df_fft_y = pd.DataFrame({'Frequência (Hz)': freq_y, 'Amplitude': amp_y, 'Eixo': 'Y'})
                df_fft = pd.concat([df_fft_x, df_fft_y])

                fig_fft = px.line(
                    df_fft,
                    x='Frequência (Hz)',
                    y='Amplitude',
                    color='Eixo',
                    height=380,
                    color_discrete_sequence=["#00f2c3", "#ff6b6b"]
                )
                fig_fft.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="white"),
                    margin=dict(l=20, r=20, t=30, b=20),
                    legend=dict(orientation="h", y=1.1)
                )
                fig_fft.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#444')
                fig_fft.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#444')
                
                st.plotly_chart(fig_fft, use_container_width=True)
            else:
                st.warning("⚠️ Dados insuficientes ou intervalo inválido para cálculo do FFT.")
                
            return df

        else:
            st.warning(f"⚠️ Nenhum dado encontrado entre {data_inicio.strftime('%H:%M')} e {data_fim.strftime('%H:%M')}.")
            return None

    except Exception as e:
        st.error(f"❌ Erro de conexão com a API: {e}")
        return None

# ==================================================
# SIDEBAR E NAVEGAÇÃO
# ==================================================

with st.sidebar:
    st.title("⚙️ Menu")
    st.write("Sistema de Monitoramento de Vibração")
    
    pagina = st.radio(
        "Navegação:",
        ["Dashboard (Tempo Real)", "Análises Históricas", "Configurações"],
        index=0
    )
    
    st.markdown("---")
    
    # Status do sistema na sidebar
    st.caption("Status do Sistema")
    st.success("API Conectada")
    st.success("Banco de Dados Ativo")
    
    st.markdown("---")
    st.markdown("© 2025 PIBITI - IFSP")

# ==================================================
# PÁGINA 1: DASHBOARD
# ==================================================
if pagina == "Dashboard (Tempo Real)":
    # Título com Colunas para Botão ficar alinhado à direita
    col_tit, col_btn = st.columns([4, 1])
    with col_tit:
        st.title("🚀 Monitoramento em Tempo Real")
    with col_btn:
        st.write("") # Espaço para alinhar verticalmente
        if st.button("🔄 Atualizar", type="primary"):
            st.rerun()
            
    st.markdown("Visualização dos dados recebidos nos **últimos 10 minutos**.")
    
    agora = datetime.now()
    dez_min_atras = agora - timedelta(minutes=10)
    
    renderizar_graficos(dez_min_atras, agora, "Vibração Recente")

# ==================================================
# PÁGINA 2: ANÁLISES
# ==================================================
elif pagina == "Análises Históricas":
    st.title("🔍 Análise Detalhada")
    
    with st.container(border=True): # Borda ao redor dos filtros
        st.subheader("Filtros de Pesquisa")
        with st.form("filtro_form"):
            col1, col2 = st.columns(2)
            padrao_inicio = datetime.now() - timedelta(hours=2)
            padrao_fim = datetime.now()
            
            with col1:
                d_inicio = st.date_input("Data Início", padrao_inicio)
                t_inicio = st.time_input("Hora Início", padrao_inicio.time())
            with col2:
                d_fim = st.date_input("Data Fim", padrao_fim)
                t_fim = st.time_input("Hora Fim", padrao_fim.time())
                
            submitted = st.form_submit_button("🔎 Buscar Dados", type="primary")
    
    if submitted:
        data_inicio = datetime.combine(d_inicio, t_inicio)
        data_fim = datetime.combine(d_fim, t_fim)
        st.markdown("---")
        st.markdown(f"### Resultados de: `{data_inicio}` até `{data_fim}`")
        
        df = renderizar_graficos(data_inicio, data_fim, "Histórico")
        
        if df is not None:
            with st.expander("📋 Ver Tabela de Dados Brutos"):
                st.dataframe(df, use_container_width=True)

# ==================================================
# PÁGINA 3: CONFIGURAÇÕES
# ==================================================
elif pagina == "Configurações":
    st.title("⚙️ Configurações")
    
    with st.container(border=True):
        st.header("Parâmetros de Conexão")
        st.text_input("API Endpoint", value=API_BASE_URL, disabled=True)
        st.selectbox("Driver de Banco de Dados", ["MySQL (pymysql)", "MongoDB (pymongo)"], disabled=True)
        st.info("Para alterar o banco de dados, modifique o arquivo `dependencies.py` no backend e reinicie a API.")