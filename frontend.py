import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
from scipy.fft import fft, fftfreq

# --- Configuração ---
st.set_page_config(layout="wide", page_title="Monitoramento de Rolamentos", page_icon="⚙️")
API_BASE_URL = "http://127.0.0.1:8000/v1" 

# --- CSS Customizado (Cards e Métricas) ---
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 3rem; }
    
    /* Estilo dos Cards de KPI */
    div[data-testid="stMetric"] {
        background-color: #2b313e; border: 1px solid #4e5666;
        padding: 15px; border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.2); color: white;
    }
    div[data-testid="stMetricLabel"] { font-size: 0.9rem; color: #adb5bd; }
    div[data-testid="stMetricValue"] { font-size: 1.5rem; font-weight: bold; color: #ffffff; }
    
    /* Título do Card */
    .sensor-title {
        font-size: 1.5rem;
        font-weight: bold;
        color: #00f2c3;
        margin-bottom: 1rem;
        border-bottom: 1px solid #444;
        padding-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# --- Função FFT ---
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

# --- 1. FUNÇÃO DE BUSCA DE DADOS (Apenas busca e limpa) ---
def buscar_dados_api(data_inicio, data_fim):
    params = {
        "inicio": data_inicio.isoformat(),
        "fim": data_fim.isoformat()
    }
    try:
        response = requests.get(f"{API_BASE_URL}/api/dados", params=params)
        response.raise_for_status() 
        dados = response.json()

        if dados:
            df = pd.DataFrame(dados)
            # Limpeza e Conversão
            df['timestamp_esp'] = pd.to_datetime(df['timestamp_esp'], errors='coerce')
            if 'timestamp_servidor' in df.columns:
                df['timestamp_servidor'] = pd.to_datetime(df['timestamp_servidor'], errors='coerce')
            else:
                df['timestamp_servidor'] = pd.NaT

            df['data_final'] = df['timestamp_esp'].fillna(df['timestamp_servidor'])
            df.dropna(subset=['data_final'], inplace=True)
            df = df.sort_values(by='data_final')
            df.dropna(subset=['x', 'y', 'z'], inplace=True)
            
            return df
        return None
    except Exception as e:
        st.error(f"Erro na API: {e}")
        return None

# --- 2. FUNÇÃO DE DESENHAR UM CARD (Recebe DF de UM sensor) ---
def desenhar_card_sensor(df_sensor, nome_sensor):
    # Cria uma caixa visual (Card)
    with st.container(border=True):
        st.markdown(f"<div class='sensor-title'>🎯 {nome_sensor}</div>", unsafe_allow_html=True)
        
        # KPIs
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Amostras", len(df_sensor))
        c2.metric("Max X", f"{df_sensor['x'].max():.2f} g")
        c3.metric("Max Y", f"{df_sensor['y'].max():.2f} g")
        c4.metric("Último Sinal", df_sensor['data_final'].iloc[-1].strftime('%H:%M:%S'))
        
        # Gráfico Tempo
        st.caption("📉 Domínio do Tempo")
        fig_t = px.line(
            df_sensor, x='data_final', y=['x', 'y', 'z'],
            height=300, color_discrete_sequence=["#00f2c3", "#ff6b6b", "#1c83e1"]
        )
        fig_t.update_layout(
            hovermode="x unified", plot_bgcolor="rgba(0,0,0,0)", 
            paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"),
            margin=dict(l=0, r=0, t=0, b=0), showlegend=True, legend=dict(y=1.1, orientation='h')
        )
        fig_t.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#444')
        fig_t.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#444')
        st.plotly_chart(fig_t, use_container_width=True)

        # Gráfico FFT (Expansível para economizar espaço)
        with st.expander("📊 Ver Análise Espectral (FFT)"):
            time_diff = df_sensor['data_final'].diff().median().total_seconds()
            if time_diff > 0:
                fx, ax = calculate_fft(df_sensor['x'], time_diff)
                fy, ay = calculate_fft(df_sensor['y'], time_diff)
                dfft = pd.DataFrame({'Hz': np.concatenate([fx, fy]), 'Amp': np.concatenate([ax, ay]), 
                                     'Eixo': ['X']*len(fx) + ['Y']*len(fy)})
                
                fig_fft = px.line(dfft, x='Hz', y='Amp', color='Eixo', height=300,
                                  color_discrete_sequence=["#00f2c3", "#ff6b6b"])
                fig_fft.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
                fig_fft.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#444')
                fig_fft.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#444')
                st.plotly_chart(fig_fft, use_container_width=True)
            else:
                st.warning("Dados insuficientes para FFT.")

# ==================================================
# SIDEBAR
# ==================================================
with st.sidebar:
    st.title("⚙️ Painel")
    pagina = st.radio("Navegação:", ["Dashboard (Tempo Real)", "Análises (Histórico)", "Configurações"])
    st.markdown("---")

# ==================================================
# PÁGINA 1: DASHBOARD (Tempo Real - Focado)
# ==================================================
if pagina == "Dashboard (Tempo Real)":
    c_tit, c_btn = st.columns([4,1])
    with c_tit: st.title("🚀 Tempo Real")
    with c_btn: 
        st.write("")
        if st.button("🔄"): st.rerun()

    agora = datetime.now()
    inicio = agora - timedelta(minutes=10)

    # 1. Busca TUDO
    with st.spinner("Atualizando sensores..."):
        df_geral = buscar_dados_api(inicio, agora)

    if df_geral is not None and not df_geral.empty:
        sensores = df_geral['id_sensor'].unique()
        
        # Seletor Principal
        if 'sensor_escolhido' not in st.session_state:
            st.session_state.sensor_escolhido = sensores[0]
        
        # Garante que a escolha ainda existe
        idx = 0
        if st.session_state.sensor_escolhido in sensores:
            idx = list(sensores).index(st.session_state.sensor_escolhido)
            
        escolha = st.selectbox("Selecione o Rolamento para Focar:", sensores, index=idx)
        st.session_state.sensor_escolhido = escolha
        
        # Filtra e desenha SÓ O ESCOLHIDO
        df_focado = df_geral[df_geral['id_sensor'] == escolha]
        desenhar_card_sensor(df_focado, escolha)
        
    else:
        st.info("Aguardando dados... (Verifique se as ESPs estão ligadas)")

# ==================================================
# PÁGINA 2: ANÁLISES (Histórico - Cards Múltiplos)
# ==================================================
elif pagina == "Análises (Histórico)":
    st.title("🔍 Galeria de Análises")
    
    with st.container(border=True):
        st.subheader("Filtros")
        with st.form("filtro"):
            c1, c2 = st.columns(2)
            # Padrão: Últimas 24h
            padrao_ini = datetime.now() - timedelta(days=1)
            padrao_fim = datetime.now()
            
            with c1:
                d_ini = st.date_input("Início", padrao_ini)
                t_ini = st.time_input("Hora Início", padrao_ini.time())
            with c2:
                d_fim = st.date_input("Fim", padrao_fim)
                t_fim = st.time_input("Hora Fim", padrao_fim.time())
            
            submitted = st.form_submit_button("🔎 Buscar Todos os Rolamentos", type="primary")

    if submitted:
        dt_ini = datetime.combine(d_ini, t_ini)
        dt_fim = datetime.combine(d_fim, t_fim)
        
        st.markdown(f"**Resultados de:** `{dt_ini}` até `{dt_fim}`")
        
        # 1. Busca TUDO
        df_historico = buscar_dados_api(dt_ini, dt_fim)
        
        if df_historico is not None and not df_historico.empty:
            # 2. Descobre quantos sensores únicos existem
            lista_sensores = df_historico['id_sensor'].unique()
            st.success(f"Foram encontrados **{len(lista_sensores)}** sensores ativos neste período.")
            
            # 3. LOOP MÁGICO: Cria um Card para CADA sensor
            for sensor in lista_sensores:
                df_sensor = df_historico[df_historico['id_sensor'] == sensor]
                desenhar_card_sensor(df_sensor, sensor)
                st.markdown("<br>", unsafe_allow_html=True) # Espaço entre cards
        else:
            st.warning("Nenhum dado encontrado no período.")

# ==================================================
# PÁGINA 3: CONFIGURAÇÕES
# ==================================================
elif pagina == "Configurações":
    st.title("⚙️ Configurações")
    st.text_input("API Endpoint", value=API_BASE_URL, disabled=True)