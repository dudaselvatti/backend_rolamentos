from pydantic import BaseModel
from datetime import datetime

class Medicao(BaseModel):
    id_sensor: str
    
    x: float
    y: float
    z: float

    timestamp_esp: datetime | None = None

    timestamp_servidor: datetime | None = None
