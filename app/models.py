from pydantic import BaseModel
from datetime import datetime

class Medicao(BaseModel):
    # O ID do sensor/rolamento
    id_sensor: str
    
    # Os dados do acelerômetro/vibração (R³)
    x: float
    y: float
    z: float
    
    # O timestamp que vem da própria ESP (opcional)
    timestamp_esp: datetime | None = None
