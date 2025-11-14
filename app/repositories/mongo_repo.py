from app.repositories.base_repo import IRepositorioMedicao
from app.models import Medicao
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError

class RepositorioMongo(IRepositorioMedicao):
    
    def __init__(self, connection_string: str, db_name: str = "rolamentos_db"):
        self.connection_string = connection_string
        
        try:
            # 1. Tenta conectar ao MongoDB
            self.client = MongoClient(connection_string, serverSelectionTimeoutMS=5000)
            
            # 2. Testa a conexão
            self.client.admin.command('ping')
            
            # 3. Define o banco de dados e a coleção (tabela)
            self.db = self.client[db_name]
            self.collection = self.db["medicoes"]
            
            print(f"\n[MongoRepo] Conectado com sucesso ao MongoDB em: {connection_string}\n")
            
        except ConnectionFailure as e:
            print(f"\n[MongoRepo] ERRO: Falha ao conectar no MongoDB. Verifique a string/servidor.")
            raise e
        
    
    def salvar(self, medicao: Medicao):
        """
        Salva a medição da ESP no MongoDB.
        """
        try:
            # 1. Converte o modelo Pydantic para um dicionário
            dados_para_salvar = medicao.model_dump()
            
            # 2. Adiciona o timestamp do SERVIDOR (crucial para o benchmark)
            dados_para_salvar["timestamp_servidor"] = datetime.now()
            
            # 3. Insere o documento no banco
            self.collection.insert_one(dados_para_salvar)
            
            print(f"[MongoRepo] SALVANDO: {medicao.id_sensor} no MongoDB")

        except PyMongoError as e:
            print(f"[MongoRepo] ERRO ao salvar no MongoDB: {e}")
            # Você pode querer relançar o erro para o controlador saber
            # raise e 
        
            
    def buscar_por_periodo(self, inicio: datetime, fim: datetime) -> list[Medicao]:
        """
        Busca medições por período (para os gráficos).
        """
        try:
            # Lógica do Pymongo para 'find' entre datas
            cursor = self.collection.find({
                "timestamp_servidor": {  # Vamos buscar pela data do servidor
                    "$gte": inicio,
                    "$lte": fim
                }
            })
            
            # Converte os resultados de volta para objetos Medicao
            # (Ignoramos o _id e timestamp_servidor para caber no modelo)
            resultados = []
            for doc in cursor:
                doc.pop('_id', None)
                resultados.append(Medicao(**doc))
                
            print(f"[MongoRepo] BUSCANDO de {inicio} até {fim}. Encontrados: {len(resultados)}")
            return resultados

        except PyMongoError as e:
            print(f"[MongoRepo] ERRO ao buscar no MongoDB: {e}")
            return [] # Retorna uma lista vazia em caso de erro