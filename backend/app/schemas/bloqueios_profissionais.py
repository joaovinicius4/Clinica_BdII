from datetime import datetime
from pydantic import BaseModel, Field, field_validator, model_validator

class BloqueioCriacao(BaseModel):
    inicio_bloqueio: datetime
    fim_bloqueio: datetime
    motivo: str = Field(min_length=1, max_length=60)

    @field_validator("inicio_bloqueio", "fim_bloqueio")
    @classmethod
    def validar_data_local(cls, valor):
        if valor.utcoffset() is not None or valor.microsecond:
            raise ValueError("Use data e hora local sem fuso e sem frações de segundo")
        return valor

    @model_validator(mode="after")
    def validar_intervalo(self):
        if self.inicio_bloqueio >= self.fim_bloqueio:
            raise ValueError("O início deve ser anterior ao fim do bloqueio")
        return self
