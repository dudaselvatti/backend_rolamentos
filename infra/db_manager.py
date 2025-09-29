from pymongo import MongoClient, DESCENDING
from typing import List, Dict, Any
from core.medicao import Medicao

class DBManager:
    """Gerencia toda a comunicação com o banco de dados MongoDB."""
    def __init__(self, connection_string: str, db_name: str, collection_name: str):
        self.client = MongoClient(connection_string)
        self.db = self.client[db_name]
        self.collection = self.db[collection_name]
        print("Conectado ao Banco de Dados MongoDB.")

    def salvar(self, medicao_obj: Medicao):
        """Salva um objeto Medicao no banco de dados."""
        self.collection.insert_one(medicao_obj.to_dict())
        print(f"INFO: Dados salvos no DB para o sensor {medicao_obj.id_sensor}")

    def buscar_historico(self, limite: int = 100) -> List[Dict[str, Any]]:
        """Busca as últimas 'limite' medições do banco."""
        cursor = self.collection.find({}, {'_id': 0}).sort("timestamp", DESCENDING).limit(limite)
        return list(cursor)