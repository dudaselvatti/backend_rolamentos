from app.repositories.base_repo import IRepositorioMedicao
from app.models import Medicao
from datetime import datetime

# Esta classe TAMBÉM HERDA da mesma interface
class RepositorioMySQL(IRepositorioMedicao):
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        # ... aqui ocorreria a conexão real com o SQLAlchemy ou mysql-connector ...
        print(f"\n[MySQLRepo] Conectado em: {connection_string}\n")
        
    
    def salvar(self, medicao: Medicao):
        # Aqui entraria a lógica SQL (ex: INSERT INTO...)
        print(f"[MySQLRepo] SALVANDO: {medicao.id_sensor} no MySQL")
        pass # Simula o salvamento
            
    def buscar_por_periodo(self, inicio: datetime, fim: datetime) -> list[Medicao]:
        # Aqui entraria a lógica SQL (ex: SELECT * FROM ... WHERE)
        print(f"[MySQLRepo] BUSCANDO de {inicio} até {fim}")
        return [] # Retorna uma lista vazia por enquanto