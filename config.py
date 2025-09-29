# config.py (versão HTTP)

# --- Configurações do Banco de Dados (MongoDB) ---
MONGO_CONNECTION_STRING = "mongodb://localhost:27017/"
MONGO_DATABASE_NAME = "monitoramento_db"
MONGO_COLLECTION_NAME = "medicoes"

# --- Configurações da API (FastAPI) ---
API_HOST = "0.0.0.0"
API_PORT = 8000