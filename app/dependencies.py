from app.repositories.base_repo import IRepositorioMedicao
from app.repositories.mongo_repo import RepositorioMongo
from app.repositories.mysql_repo import RepositorioMySQL

# --- O "INTERRUPTOR" DO SEU BENCHMARK ---
DB_PARA_USAR = "MONGO"  # Opções: "MONGO" ou "MYSQL"
# -----------------------------------------

# ATUALIZE AQUI: Esta é a SUA string de conexão com a SUA senha
## MONGO_CONN_STR = "mongodb+srv://app_rolamentos:senha123@teste.w0mqw2a.mongodb.net/?appName=Teste"
MONGO_CONN_STR = "mongodb://localhost:27017/"
MYSQL_CONN_STR = "mysql+pymysql://root:@localhost/rolamentos_db" # <--- 2. ATUALIZE AQUI

# --- CRIADOR DE INSTÂNCIA (SINGLETON) ---
repositorio_global: IRepositorioMedicao

if DB_PARA_USAR == "MONGO":
    # Ajustamos para passar a string E o nome do banco
    repositorio_global = RepositorioMongo(
        connection_string=MONGO_CONN_STR, 
        db_name="rolamentos_db" # O nome do banco que será criado no seu cluster
    )
elif DB_PARA_USAR == "MYSQL":
    repositorio_global = RepositorioMySQL(connection_string=MYSQL_CONN_STR)
else:
    raise ValueError("Configuração 'DB_PARA_USAR' inválida.")


def get_repositorio() -> IRepositorioMedicao:
    return repositorio_global