import re

from pydantic import BaseModel, Field, field_validator, model_validator


class DisponibilidadeCriacao(BaseModel):
    dia_semana: int = Field(ge=1, le=7, strict=True)
    hora_inicio: str
    hora_fim: str

    @field_validator("hora_inicio", "hora_fim")
    @classmethod
    def validar_horario(cls, valor: str) -> str:
        valor = valor.strip()
        if not re.fullmatch(
            r"(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?"
            r"|24:00(?::00)?",
            valor,
        ):
            raise ValueError("Use HH:MM ou HH:MM:SS, até 24:00")
        return valor if len(valor) == 8 else f"{valor}:00"

    @model_validator(mode="after")
    def validar_intervalo(self):
        if self.hora_inicio >= self.hora_fim:
            raise ValueError("A hora de início deve ser anterior à hora de fim")
        return self
