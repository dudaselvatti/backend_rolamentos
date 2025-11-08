from app.repositories.base_repo import IRepositorioMedicao
from app.repositories.mongo_repo import RepositorioMongo
from app.repositories.mysql_repo import RepositorioMySQL

# --- O "INTERRUPTOR" DO SEU BENCHMARK ---
# Altere esta variável para "MONGO" ou "MYSQL" para trocar o banco
DB_PARA_USAR = "MONGO" 
# -----------------------------------------

# (No futuro, você vai carregar isso de um arquivo .env ou config.py)
MONGO_CONN_STR = "mongodb://localhost:27017/rolamentos_db"
MYSQL_CONN_STR = "mysql+pymysql://user:pass@localhost/rolamentos_db"


# --- CRIADOR DE INSTÂNCIA (SINGLETON) ---
# Nós criamos a instância do repositório UMA VEZ
# e a reutilizamos em todas as requisições.
# Isso evita reconectar ao banco a cada POST da ESP.

repositorio_global: IRepositorioMedicao

if DB_PARA_USAR == "MONGO":
    repositorio_global = RepositorioMongo(connection_string=MONGO_CONN_STR)
elif DB_PARA_USAR == "MYSQL":
    repositorio_global = RepositorioMySQL(connection_string=MYSQL_CONN_STR)
else:
    raise ValueError("Configuração 'DB_PARA_USAR' inválida.")


def get_repositorio() -> IRepositorioMedicao:
    """
    Esta é a nossa função de "dependência".
    O FastAPI vai chamar esta função e "injetar"
    o que ela retornar (o 'repositorio_global')
    no nosso endpoint.
    """
    return repositorio_global