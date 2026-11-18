from pydantic import BaseModel, Field, field_validator
from app.schemas.validacoes import normalizar_telefone


UFS_VALIDAS = frozenset({
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO",
    "MA", "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI",
    "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
})


def validar_uf(valor: str) -> str:
    uf = valor.strip().upper()
    if uf not in UFS_VALIDAS:
        raise ValueError("UF deve ser uma sigla brasileira válida")
    return uf


class ProfissionalDados(BaseModel):
    nome_prof: str = Field(min_length=1, max_length=100)
    telefone: str = Field(min_length=1, max_length=14)
    email: str | None = Field(default=None, min_length=1, max_length=100)
    duracao_consulta: int = Field(ge=1, le=255, strict=True)

    @field_validator("nome_prof", "email", mode="before")
    @classmethod
    def remover_espacos(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("telefone", mode="before")
    @classmethod
    def validar_telefone(cls, valor):
        return normalizar_telefone(valor)


class ProfissionalCriacao(ProfissionalDados):
    crm: str = Field(min_length=1, max_length=10)
    uf_crm: str

    @field_validator("crm", mode="before")
    @classmethod
    def limpar_crm(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("uf_crm")
    @classmethod
    def validar_uf_crm(cls, valor: str) -> str:
        return validar_uf(valor)
