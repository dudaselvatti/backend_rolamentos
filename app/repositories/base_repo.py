from abc import ABC, abstractmethod
from app.models import Medicao
from datetime import datetime

# Esta é a nossa "Interface" ou "Classe Abstrata"
# É o contrato que define o que CADA repositório DEVE implementar.
class IRepositorioMedicao(ABC):
    
    @abstractmethod
    def salvar(self, medicao: Medicao):
        """
        Salva uma nova medição no banco de dados.
        """
        # A palavra 'pass' aqui significa que a interface
        # não faz nada, só define a assinatura do método.
        pass
            
    @abstractmethod 
    def buscar_por_periodo(self, inicio: datetime, fim: datetime) -> list[Medicao]:
        """
        Busca todas as medições entre duas datas.
        Retorna uma lista de objetos 'Medicao'.
        """
        pass
    
    # Você poderia adicionar outros métodos aqui, como:
    # @abstractmethod
    # def contar_total(self) -> int:
    #     pass