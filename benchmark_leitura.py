import requests
import numpy as np
import time
from datetime import datetime, timedelta

# --- Configurações ---
API_URL = "http://127.0.0.1:8000/v1/api/dados"
NUM_REQUISICOES = 100 # Vamos testar a leitura 100 vezes

print(f"--- INICIANDO BENCHMARK DE LEITURA ({NUM_REQUISICOES} requisições) ---")
print(f"Alvo: {API_URL}")

# Período que vamos consultar (os dados que acabamos de gerar)
params = {
    "inicio": (datetime.now() - timedelta(hours=2)).isoformat(),
    "fim": datetime.now().isoformat()
}

latencias_ms = []

# Mede o tempo total
tempo_total_inicio = time.perf_counter()

for i in range(NUM_REQUISICOES):
    try:
        inicio_req = time.perf_counter()
        response = requests.get(API_URL, params=params)
        fim_req = time.perf_counter()
        
        duracao_ms = (fim_req - inicio_req) * 1000
        latencias_ms.append(duracao_ms)
        
        if response.status_code == 200:
            # response.json() converte os dados, o que também conta no tempo
            dados = response.json()
            print(f"Busca {i+1}/{NUM_REQUISICOES} (Latência: {duracao_ms:.2f} ms) - {len(dados)} pontos encontrados.")
        else:
            print(f"Erro ao buscar {i+1}: Status {response.status_code}")

    except requests.exceptions.ConnectionError:
        print("\nERRO: API não está rodando.")
        break
        
tempo_total_fim = time.perf_counter()
tempo_total_s = tempo_total_fim - tempo_total_inicio

# --- Exibe os Resultados ---
print("\n--- BENCHMARK DE LEITURA CONCLUÍDO ---")
print(f"Tempo Total: {tempo_total_s:.2f} segundos")
print(f"Buscas por Segundo (Throughput): {(NUM_REQUISICOES / tempo_total_s):.2f} req/s")
print("\nEstatísticas de Latência (tempo por GET):")
print(f"  - Média:   {np.mean(latencias_ms):.2f} ms")
print(f"  - Mediana: {np.median(latencias_ms):.2f} ms")
print(f"  - Mínima:  {np.min(latencias_ms):.2f} ms")
print(f"  - Máxima:  {np.max(latencias_ms):.2f} ms")
print("------------------------------------------")