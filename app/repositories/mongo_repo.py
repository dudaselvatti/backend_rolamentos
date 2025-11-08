from app.repositories.base_repo import IRepositorioMedicao
from app.models import Medicao
from datetime import datetime

# Esta classe HERDA da nossa interface
class RepositorioMongo(IRepositorioMedicao):
    
    # O __init__ é onde nos conectaríamos ao banco
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        # ... aqui ocorreria a conexão real com o pymongo ...
        print(f"\n[MongoRepo] Conectado em: {connection_string}\n")
        
    
    def salvar(self, medicao: Medicao):
        # Aqui entraria a lógica do Pymongo (ex: db.collection.insert_one)
        print(f"[MongoRepo] SALVANDO: {medicao.id_sensor} no MongoDB")
        pass # Simula o salvamento
            
    def buscar_por_periodo(self, inicio: datetime, fim: datetime) -> list[Medicao]:
        # Aqui entraria a lógica do Pymongo (ex: db.collection.find)
        print(f"[MongoRepo] BUSCANDO de {inicio} até {fim}")
        return [] # Retorna uma lista vazia por enquanto