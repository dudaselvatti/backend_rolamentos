from fastapi import FastAPI
from app.routers import coleta  # Importamos nosso roteador

# Cria a instância principal da aplicação
app = FastAPI()

# "Pluga" o roteador de coleta na aplicação principal
# Tudo que definimos em 'coleta.py' agora
# funcionará sob o prefixo /v1
app.include_router(coleta.router, prefix="/v1")


@app.get("/")
def ler_raiz():
    return {"status": "API de Coleta de Rolamentos no Ar!"}