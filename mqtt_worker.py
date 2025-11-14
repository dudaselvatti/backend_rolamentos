import paho.mqtt.client as mqtt
import json
import time
import numpy as np

# Importa NOSSAS próprias ferramentas de banco de dados
from app.dependencies import get_repositorio
from app.models import Medicao

# --- Configurações ---
BROKER_ADDRESS = "broker.hivemq.com"  # Um broker MQTT público e gratuito
MQTT_TOPIC = "rolamentos/benchmark"
latencias_salvar_ms = []

print("--- INICIANDO MQTT WORKER ---")

# Pega o repositório (Mongo ou MySQL)
# A API NÃO precisa estar rodando para isto funcionar!
# Apenas o banco (XAMPP ou Atlas) precisa estar acessível.
try:
    repositorio = get_repositorio()
    print(f"Worker conectado ao repositório: {type(repositorio).__name__}")
except Exception as e:
    print(f"ERRO CRÍTICO: Não foi possível conectar ao banco de dados: {e}")
    exit()

# Função: O que fazer quando conectamos ao broker
def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print(f"Conectado ao Broker MQTT em '{BROKER_ADDRESS}'")
        # "Ouvir" o tópico
        client.subscribe(MQTT_TOPIC)
        print(f"Inscrito no tópico: '{MQTT_TOPIC}'")
    else:
        print(f"Falha ao conectar ao Broker, código: {rc}")

# Função: O que fazer quando uma MENSAGEM CHEGA
def on_message(client, userdata, msg):
    try:
        # 1. Decodifica a mensagem (vem como bytes)
        payload = msg.payload.decode("utf-8")
        dados_json = json.loads(payload)
        
        # 2. Valida os dados usando nosso modelo Pydantic
        medicao = Medicao(**dados_json)
        
        # 3. --- O BENCHMARK DE ESCRITA COMEÇA AQUI ---
        inicio_save = time.perf_counter()
        
        repositorio.salvar(medicao)
        
        fim_save = time.perf_counter()
        duracao_ms = (fim_save - inicio_save) * 1000
        latencias_salvar_ms.append(duracao_ms)
        # --- FIM DO BENCHMARK ---

        print(f"Dado salvo! (Latência DB: {duracao_ms:.2f} ms)")

    except json.JSONDecodeError:
        print("Erro: Mensagem MQTT não era um JSON válido.")
    except Exception as e:
        print(f"Erro ao processar mensagem: {e}")

# Configura o cliente MQTT
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

# Conecta ao broker
try:
    client.connect(BROKER_ADDRESS, 1883)
except Exception as e:
    print(f"ERRO: Não foi possível conectar ao broker. Verifique a internet. {e}")
    exit()

# Loop principal: Mantém o script rodando para sempre, ouvindo
try:
    client.loop_forever()
except KeyboardInterrupt:
    print("\nDesconectando do MQTT...")
    client.disconnect()
    
    # --- Exibe os Resultados Finais ---
    if latencias_salvar_ms:
        print("\n--- BENCHMARK DE ESCRITA (MQTT) CONCLUÍDO ---")
        print("\nEstatísticas de Latência de SALVAMENTO (puro DB):")
        print(f"  - Média:   {np.mean(latencias_salvar_ms):.2f} ms")
        print(f"  - Mediana: {np.median(latencias_salvar_ms):.2f} ms")
        print(f"  - Mínima:  {np.min(latencias_salvar_ms):.2f} ms")
        print(f"  - Máxima:  {np.max(latencias_salvar_ms):.2f} ms")
        print("------------------------------------------")