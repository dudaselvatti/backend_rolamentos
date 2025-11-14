import requests
import numpy as np
import time
from datetime import datetime, timedelta

# --- Configurações ---
API_URL = "http://127.0.0.1:8000/v1/api/dados"
NUM_REQUISICOES = 2000  # Quantos pontos vamos testar
ID_SENSOR_TESTE = "SENSOR_BENCHMARK"

print(f"--- INICIANDO BENCHMARK DE ESCRITA ({NUM_REQUISICOES} requisições) ---")
print(f"Alvo: {API_URL}")

# Lista para guardar o tempo (latência) de cada requisição
latencias_ms = []

# Gerar todos os dados de uma vez (para não medir a geração de dados)
timestamps = np.linspace((datetime.now() - timedelta(hours=1)).timestamp(), datetime.now().timestamp(), NUM_REQUISICOES)
t = np.linspace(0, 1, NUM_REQUISICOES)
dados_x = 0.5 * np.sin(2 * np.pi * 10 * t) + np.random.normal(0, 0.1, NUM_REQUISICOES)
dados_y = 0.5 * np.sin(2 * np.pi * 50 * t) + np.random.normal(0, 0.1, NUM_REQUISICOES)
dados_z = 9.81 + np.random.normal(0, 0.05, NUM_REQUISICOES)

# Mede o tempo total da operação
tempo_total_inicio = time.perf_counter()

for i in range(NUM_REQUISICOES):
    dado_simulado = {
        "id_sensor": ID_SENSOR_TESTE,
        "x": dados_x[i],
        "y": dados_y[i],
        "z": dados_z[i],
        "timestamp_esp": datetime.fromtimestamp(timestamps[i]).isoformat()
    }
    
    try:
        # Mede o tempo ANTES e DEPOIS da requisição
        inicio_req = time.perf_counter()
        response = requests.post(API_URL, json=dado_simulado)
        fim_req = time.perf_counter()
        
        # Calcula a duração em milissegundos
        duracao_ms = (fim_req - inicio_req) * 1000
        latencias_ms.append(duracao_ms)
        
        if response.status_code == 200:
            print(f"Enviado {i+1}/{NUM_REQUISICOES} (Latência: {duracao_ms:.2f} ms)")
        else:
            print(f"Erro ao enviar {i+1}: Status {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("\nERRO: API não está rodando.")
        break

tempo_total_fim = time.perf_counter()
tempo_total_s = tempo_total_fim - tempo_total_inicio

# --- Exibe os Resultados ---
print("\n--- BENCHMARK DE ESCRITA CONCLUÍDO ---")
print(f"Tempo Total: {tempo_total_s:.2f} segundos")
print(f"Requisições por Segundo (Throughput): {(NUM_REQUISICOES / tempo_total_s):.2f} req/s")
print("\nEstatísticas de Latência (tempo por POST):")
print(f"  - Média:   {np.mean(latencias_ms):.2f} ms")
print(f"  - Mediana: {np.median(latencias_ms):.2f} ms")
print(f"  - Mínima:  {np.min(latencias_ms):.2f} ms")
print(f"  - Máxima:  {np.max(latencias_ms):.2f} ms")
print("------------------------------------------")