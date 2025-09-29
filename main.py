# main.py (versão HTTP)

import config
import uvicorn
from typing import Dict, Any

from core.processador_sinal import ProcessadorSinal
from infra.db_manager import DBManager
from api.endpoints import create_api_app

# --- INICIALIZAÇÃO DOS COMPONENTES ---

db_manager = DBManager(
    connection_string=config.MONGO_CONNECTION_STRING,
    db_name=config.MONGO_DATABASE_NAME,
    collection_name=config.MONGO_COLLECTION_NAME
)
processador = ProcessadorSinal()

# --- CONFIGURAÇÃO E EXECUÇÃO ---

# Cria a aplicação da API, passando os objetos que ela precisa
api_app = create_api_app(db_manager=db_manager, processador=processador)


if __name__ == "__main__":
    print("INFO: Iniciando aplicação de monitoramento (modo HTTP)...")
    
    # Inicia a API FastAPI com o servidor Uvicorn
    # A API agora escuta tanto os pedidos do dashboard quanto os do ESP32
    print(f"INFO: API iniciada. Acesse a documentação em http://{config.API_HOST}:{config.API_PORT}/docs")
    uvicorn.run(api_app, host=config.API_HOST, port=config.API_PORT)