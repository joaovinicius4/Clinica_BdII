from datetime import datetime
from pydantic import BaseModel, Field, model_validator

class BloqueioCriacao(BaseModel):
    inicio_bloqueio: datetime
    fim_bloqueio: datetime
    motivo: str = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def validar_intervalo(self):
        if self.inicio_bloqueio >= self.fim_bloqueio:
            raise ValueError("O início deve ser anterior ao fim do bloqueio")
        return self