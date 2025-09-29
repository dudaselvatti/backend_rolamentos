# api/endpoints.py (versão HTTP)

from fastapi import FastAPI, HTTPException
from typing import List, Dict, Any

# Importamos também o Processador e a Medicao
from infra.db_manager import DBManager
from core.processador_sinal import ProcessadorSinal
from core.medicao import Medicao

def create_api_app(db_manager: DBManager, processador: ProcessadorSinal):
    """Cria a aplicação FastAPI e seus endpoints."""
    app = FastAPI(title="API de Monitoramento de Rolamentos")

    @app.get("/", tags=["Health Check"])
    def read_root():
        return {"status": "API online"}

    # --- ENDPOINT DE COLETA DE DADOS (A GRANDE MUDANÇA) ---
    @app.post("/api/coleta", status_code=201, tags=["Coleta"])
    def post_nova_medicao(dados_recebidos: Dict[str, Any]):
        """
        Recebe os dados de um sensor (ESP32) via HTTP POST,
        processa e salva no banco de dados.
        """
        try:
            # 1. Cria o objeto de dados a partir do JSON recebido
            medicao = Medicao(
                id_sensor=dados_recebidos.get("id_sensor", "desconhecido"),
                temperatura=dados_recebidos.get("temperatura"),
                dados_vibracao=dados_recebidos.get("vibracao")
            )
            
            # 2. Usa o Processador para enriquecer o objeto com a FFT
            medicao.resultado_fft = processador.calcular_fft(medicao.dados_vibracao_brutos)
            
            # 3. Usa o DBManager para salvar o objeto completo e processado
            db_manager.salvar(medicao)
            
            return {"status": "sucesso", "mensagem": "Dados recebidos e processados."}
            
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Erro no processamento dos dados: {e}")


    # --- ENDPOINT PARA O DASHBOARD ---
    @app.get("/api/historico", response_model=List[Dict[str, Any]], tags=["Medições"])
    def get_historico():
        """
        Endpoint que o dashboard vai chamar para buscar o histórico de medições.
        """
        try:
            dados = db_manager.buscar_historico(limite=500)
            return dados
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    return app