from abc import ABC, abstractmethod
from app.models import Medicao
from datetime import datetime

class IRepositorioMedicao(ABC):
    
    @abstractmethod
    def salvar(self, medicao: Medicao):
        """
        Salva uma nova medição no banco de dados.
        """
        pass
            
    @abstractmethod 
    def buscar_por_periodo(self, inicio: datetime, fim: datetime) -> list[Medicao]:
        """
        Busca todas as medições entre duas datas.
        Retorna uma lista de objetos 'Medicao'.
        """
        pass
