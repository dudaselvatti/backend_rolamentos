from app.repositories.base_repo import IRepositorioMedicao
from app.models import Medicao
from datetime import datetime

# Imports do SQLAlchemy
from sqlalchemy import create_engine, Column, String, Float, DateTime, func, Integer
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.exc import SQLAlchemyError

# --- 1. Definir a "Base" para nossos modelos ---
class Base(DeclarativeBase):
    pass

# --- 2. Definir o Modelo da Tabela (como a tabela será) ---
# Esta classe é o "Molde" da tabela no MySQL
class MedicaoDB(Base):
    __tablename__ = "medicoes"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    id_sensor = Column(String(50), index=True)
    x = Column(Float)
    y = Column(Float)
    z = Column(Float)
    timestamp_esp = Column(DateTime, nullable=True)
    timestamp_servidor = Column(DateTime, default=func.now(), index=True)

    # Função para converter de volta para o modelo Pydantic
    def to_pydantic_model(self) -> Medicao:
        return Medicao(
            id_sensor=self.id_sensor,
            x=self.x,
            y=self.y,
            z=self.z,
            timestamp_esp=self.timestamp_esp,
            timestamp_servidor=self.timestamp_servidor
        )

# --- 3. A Classe do Repositório ---
class RepositorioMySQL(IRepositorioMedicao):
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        try:
            # 1. Cria o "motor" de conexão
            self.engine = create_engine(connection_string)
            
            # 2. CRIA A TABELA (se ela não existir)
            Base.metadata.create_all(self.engine)
            
            # 3. Cria uma "fábrica" de sessões para conversar com o banco
            self.SessionFactory = sessionmaker(bind=self.engine)
            
            print(f"\n[MySQLRepo] Conectado com sucesso ao MySQL em: {connection_string}\n")

        except SQLAlchemyError as e:
            print(f"\n[MySQLRepo] ERRO: Falha ao conectar no MySQL. Verifique a string/servidor.")
            raise e
        
    
    def salvar(self, medicao: Medicao):
        """
        Salva a medição da ESP no MySQL.
        """
        try:
            # 1. Cria um objeto do "Molde" da tabela
            nova_medicao_db = MedicaoDB(
                id_sensor=medicao.id_sensor,
                x=medicao.x,
                y=medicao.y,
                z=medicao.z,
                timestamp_esp=medicao.timestamp_esp
                # O timestamp_servidor é adicionado automaticamente pelo 'default=func.now()'
            )
            
            # 2. Abre uma sessão, adiciona o objeto e "commita"
            with self.SessionFactory() as session:
                session.add(nova_medicao_db)
                session.commit()
                
            print(f"[MySQLRepo] SALVANDO: {medicao.id_sensor} no MySQL")

        except SQLAlchemyError as e:
            print(f"[MySQLRepo] ERRO ao salvar no MySQL: {e}")
            # raise e
        
            
    def buscar_por_periodo(self, inicio: datetime, fim: datetime) -> list[Medicao]:
        """
        Busca medições por período (para os gráficos).
        """
        try:
            with self.SessionFactory() as session:
                # 1. Faz a query (SELECT)
                resultados_db = session.query(MedicaoDB).filter(
                    MedicaoDB.timestamp_servidor.between(inicio, fim)
                ).all()
                
                # 2. Converte os resultados de volta para o modelo Pydantic
                resultados_pydantic = [medicao.to_pydantic_model() for medicao in resultados_db]
                
                print(f"[MySQLRepo] BUSCANDO de {inicio} até {fim}. Encontrados: {len(resultados_pydantic)}")
                return resultados_pydantic

        except SQLAlchemyError as e:
            print(f"[MySQLRepo] ERRO ao buscar no MySQL: {e}")
            return []