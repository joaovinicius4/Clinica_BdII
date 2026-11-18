from pydantic import BaseModel, Field, field_validator


class ConsultorioDados(BaseModel):
    descricao: str | None = Field(default=None, max_length=100)

    @field_validator("descricao", mode="before")
    @classmethod
    def remover_espacos(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor


class ConsultorioCriacao(ConsultorioDados):
    numero_consultorio: int = Field(ge=0, le=255, strict=True)
