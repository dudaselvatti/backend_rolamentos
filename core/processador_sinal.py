from scipy.fft import fft
import numpy as np

class ProcessadorSinal:
    """
    Encapsula toda a lógica de processamento de sinais.
    Não se comunica com o mundo externo, apenas realiza cálculos.
    """
    @staticmethod
    def calcular_fft(dados_vibracao: list) -> dict:
        """
        Calcula a Transformada Rápida de Fourier (FFT) dos dados de vibração.
        Esta é uma implementação básica. A versão real pode incluir janelamento, etc.
        """
        if not dados_vibracao:
            return {}

        # Supondo uma taxa de amostragem de 1000 Hz para o exemplo
        taxa_amostragem = 1000
        N = len(dados_vibracao)
        
        # Calcula a FFT
        yf = fft(dados_vibracao)
        xf = np.fft.fftfreq(N, 1 / taxa_amostragem)[:N//2]
        
        # Retorna as frequências e suas amplitudes
        amplitudes = 2.0/N * np.abs(yf[0:N//2])
        
        # Retorna um dicionário para fácil armazenamento
        return {"frequencias": xf.tolist(), "amplitudes": amplitudes.tolist()}