import paho.mqtt.client as mqtt
import numpy as np
import time
import json
from datetime import datetime, timedelta

# --- Configurações ---
BROKER_ADDRESS = "broker.hivemq.com"
MQTT_TOPIC = "rolamentos/benchmark"
NUM_REQUISICOES = 500
ID_SENSOR_TESTE = "SENSOR_BENCHMARK_MQTT"

print(f"--- INICIANDO PUBLICADOR MQTT ({NUM_REQUISICOES} mensagens) ---")

# Gerar dados (mesma lógica do numpy)
timestamps = np.linspace((datetime.now() - timedelta(hours=1)).timestamp(), datetime.now().timestamp(), NUM_REQUISICOES)
t = np.linspace(0, 1, NUM_REQUISICOES)
dados_x = 0.5 * np.sin(2 * np.pi * 10 * t) + np.random.normal(0, 0.1, NUM_REQUISICOES)
dados_y = 0.5 * np.sin(2 * np.pi * 50 * t) + np.random.normal(0, 0.1, NUM_REQUISICOES)
dados_z = 9.81 + np.random.normal(0, 0.05, NUM_REQUISICOES)

# Conectar ao broker
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(BROKER_ADDRESS, 1883)
client.loop_start() # Inicia o loop em background

print(f"Conectado ao Broker. Enviando dados para '{MQTT_TOPIC}'...")

# Envia os dados
for i in range(NUM_REQUISICOES):
    dado_simulado = {
        "id_sensor": ID_SENSOR_TESTE,
        "x": dados_x[i],
        "y": dados_y[i],
        "z": dados_z[i],
        "timestamp_esp": datetime.fromtimestamp(timestamps[i]).isoformat()
    }
    
    # Converte o dict para uma string JSON
    payload = json.dumps(dado_simulado)
    
    # Publica no tópico
    client.publish(MQTT_TOPIC, payload)
    
    print(f"Publicado {i+1}/{NUM_REQUISICOES}")
    time.sleep(0.01) # Pequena pausa para não sobrecarregar

client.loop_stop()
client.disconnect()
print("\n--- ENVIO CONCLUÍDO ---")