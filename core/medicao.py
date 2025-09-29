import datetime

class Medicao:
    """
    Representa uma única medição coletada do sensor.
    Esta classe serve como um modelo de dados para a aplicação.
    """
    def __init__(self, id_sensor: str, temperatura: float, dados_vibracao: list):
        self.timestamp = datetime.datetime.now(datetime.timezone.utc)
        self.id_sensor = id_sensor
        self.temperatura = temperatura
        self.dados_vibracao_brutos = dados_vibracao
        self.resultado_fft = None  # Será preenchido pelo ProcessadorSinal

    def to_dict(self) -> dict:
        """Converte o objeto para um dicionário, ideal para salvar no MongoDB."""
        return {
            "timestamp": self.timestamp,
            "id_sensor": self.id_sensor,
            "temperatura": self.temperatura,
            "dados_vibracao_brutos": self.dados_vibracao_brutos,
            "resultado_fft": self.resultado_fft
        }

    def __repr__(self) -> str:
        """Representação em string do objeto, útil para debug."""
        return f"<Medicao sensor='{self.id_sensor}' temp='{self.temperatura}°C' time='{self.timestamp}'>"