from pydantic import BaseModel, Field, field_validator


class EspecialidadeDados(BaseModel):
    nome_especialidade: str = Field(min_length=1, max_length=60)

    @field_validator("nome_especialidade", mode="before")
    @classmethod
    def remover_espacos(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor


class EspecialidadeCriacao(EspecialidadeDados):
    codigo_especialidade: int = Field(ge=0, le=255, strict=True)
