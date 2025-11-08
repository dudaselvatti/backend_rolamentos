from fastapi import APIRouter, Depends  # <--- 1. Importe o 'Depends'
from app.models import Medicao
from app.repositories.base_repo import IRepositorioMedicao # <--- 2. Importe a Interface
from app.dependencies import get_repositorio # <--- 3. Importe nosso "provedor"

router = APIRouter()

@router.post("/api/dados")
def registrar_medicao(
    medicao: Medicao,
    repositorio: IRepositorioMedicao = Depends(get_repositorio) # <--- 4. A MÁGICA!
):
    
    # Explicação do que acontece acima:
    # 1. 'medicao: Medicao': O Pydantic valida o JSON do POST.
    # 2. 'repositorio: ... = Depends(get_repositorio)': O FastAPI
    #    chama a função 'get_repositorio' e coloca o resultado
    #    (a instância do MongoRepo ou MySQLRepo) na variável 'repositorio'.
    
    print(f"DADO RECEBIDO (via Roteador): {medicao.model_dump_json()}")
    
    # 5. AGORA USAMOS O REPOSITÓRIO!
    # O controlador não sabe se está salvando no Mongo ou MySQL.
    # Ele apenas chama o método 'salvar' do contrato (Interface).
    try:
        repositorio.salvar(medicao)
    except Exception as e:
        # Se o banco falhar, podemos tratar aqui
        print(f"ERRO AO SALVAR NO REPOSITÓRIO: {e}")
        return {"status": "Erro ao salvar", "detalhe": str(e)}

    return {"status": "Dado salvo com sucesso", "id_sensor": medicao.id_sensor}