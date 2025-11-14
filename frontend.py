import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np
from scipy.fft import fft, fftfreq

# --- Configuração ---
API_BASE_URL = "http://127.0.0.1:8000/v1" 

st.set_page_config(layout="wide")
st.title("📈 Dashboard de Monitoramento e Análise de Vibração")

# --- Função de Helper para o FFT ---
def calculate_fft(data_series, time_spacing):
    """
    Calcula o FFT de um sinal e retorna (frequência, amplitude)
    """
    N = len(data_series)
    if N == 0 or time_spacing == 0 or np.isnan(time_spacing):
        return np.array([]), np.array([])
        
    y = np.array(data_series)
    yf = fft(y)
    amplitude = 2.0/N * np.abs(yf[0:N//2])
    xf = fftfreq(N, time_spacing)[:N//2]
    positive_mask = xf >= 0
    return xf[positive_mask], amplitude[positive_mask]

# --- Barra Lateral (Sidebar) ---
st.sidebar.header("Filtro de Período")

# (Usando o código com 'session_state' que sabemos que funciona na sua versão)
if 'data_fim' not in st.session_state:
    st.session_state.data_fim = datetime.now()
if 'data_inicio' not in st.session_state:
    st.session_state.data_inicio = datetime.now() - timedelta(hours=2)

def atualizar_data_inicio():
    st.session_state.data_inicio = datetime.combine(
        st.session_state.widget_data_inicio, 
        st.session_state.widget_hora_inicio
    )
def atualizar_data_fim():
    st.session_state.data_fim = datetime.combine(
        st.session_state.widget_data_fim, 
        st.session_state.widget_hora_fim
    )

st.sidebar.date_input("Data de Início", st.session_state.data_inicio.date(),
    key="widget_data_inicio", on_change=atualizar_data_inicio)
st.sidebar.time_input("Hora de Início", st.session_state.data_inicio.time(),
    key="widget_hora_inicio", on_change=atualizar_data_inicio)
st.sidebar.date_input("Data de Fim", st.session_state.data_fim.date(),
    key="widget_data_fim", on_change=atualizar_data_fim)
st.sidebar.time_input("Hora de Fim", st.session_state.data_fim.time(),
    key="widget_hora_fim", on_change=atualizar_data_fim)

# --- Botão para Buscar Dados ---
if st.sidebar.button("Buscar Dados e Analisar"):
    
    data_inicio_completa = st.session_state.data_inicio
    data_fim_completa = st.session_state.data_fim
    
    st.subheader(f"Análise de {data_inicio_completa.strftime('%d/%m/%Y %H:%M:%S')} a {data_fim_completa.strftime('%d/%m/%Y %H:%M:%S')}")

    params = {
        "inicio": data_inicio_completa.isoformat(),
        "fim": data_fim_completa.isoformat()
    }

    try:
        response = requests.get(f"{API_BASE_URL}/api/dados", params=params)
        response.raise_for_status() 
        dados = response.json()

        if dados:
            df = pd.DataFrame(dados)
            
            # --- MUDANÇA 1 ---
            # Vamos usar o 'timestamp_esp' (do sensor) como nosso tempo principal
            df['timestamp_esp'] = pd.to_datetime(df['timestamp_esp'], format='mixed')
            
            # --- MUDANÇA 2 ---
            # Ordenar pelo tempo do sensor
            df = df.sort_values(by='timestamp_esp') 
            df.dropna(subset=['x', 'y', 'z'], inplace=True) # Remove linhas com dados nulos

            st.write(f"Total de medições encontradas: **{len(df)}**")
            
            # --- 1. Gráfico de Vibração (Domínio do Tempo) ---
            st.markdown("---")
            st.subheader("Gráfico de Vibração (Domínio do Tempo)")
            
            fig_tempo = px.line(
                df,
                # --- MUDANÇA 3 ---
                x='timestamp_esp', # Usar o tempo do sensor no eixo X
                y=['x', 'y', 'z'], # Vamos plotar os 3 eixos
                title='Vibração (Eixos X, Y, Z) ao Longo do Tempo',
                labels={'timestamp_esp': 'Tempo (Sensor)', 'value': 'Amplitude'},
                height=400
            )
            fig_tempo.update_layout(hovermode="x unified")
            st.plotly_chart(fig_tempo, use_container_width=True)

            # --- 2. Gráfico FFT (Domínio da Frequência) ---
            st.markdown("---")
            st.subheader("Análise de Frequência (FFT)")
            
            # --- MUDANÇA 4 ---
            # Calcular o diff no tempo do sensor
            time_diff_seconds = df['timestamp_esp'].diff().median().total_seconds()
            
            if time_diff_seconds > 0:
                st.write(f"Intervalo médio de amostragem detectado: {time_diff_seconds:.4f} segundos")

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
                    title='Análise de Frequência (FFT)',
                    labels={'Frequência (Hz)': 'Frequência (Hz)', 'Amplitude': 'Amplitude da Vibração'},
                    height=500
                )
                st.plotly_chart(fig_fft, use_container_width=True)
                st.info(
                    "**O que é isso?** O FFT mostra *quais* frequências estão vibrando.\n"
                    "* Picos em frequências baixas (ex: 10Hz) são normais (vibração do motor).\n"
                    "* Picos em frequências altas (ex: 50Hz) podem indicar uma **falha** (desbalanceamento, problema no rolamento)."
                )
            else:
                st.warning(f"Não foi possível calcular o FFT. Poucos dados ou intervalo de tempo inválido (diff: {time_diff_seconds}s).")

            # --- 3. Dados Brutos ---
            st.markdown("---")
            st.subheader("Dados Brutos")
            st.dataframe(df)

        else:
            st.warning("Nenhum dado encontrado para o período selecionado.")

    except requests.exceptions.RequestException as e:
        st.error(f"Erro ao conectar à API: {e}.")
    except Exception as e:
        st.error(f"Ocorreu um erro: {e}")