from datetime import date
import re
from pydantic import BaseModel, Field, field_validator
from app.schemas.validacoes import normalizar_telefone

class PacienteDados(BaseModel):
    nome_paciente: str = Field(min_length=1, max_length=100)
    data_nascimento: date
    telefone: str = Field(min_length=1, max_length=14)
    email: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator("nome_paciente", "email", mode="before")
    @classmethod
    def remover_espacos(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("telefone", mode="before")
    @classmethod
    def validar_telefone(cls, valor):
        return normalizar_telefone(valor)

class PacienteCriacao(PacienteDados):
    cpf_paciente: str
    @field_validator("cpf_paciente")
    @classmethod
    def validar_cpf(cls, valor: str) -> str:
        if not re.fullmatch(r"(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})", valor):
            raise ValueError("CPF deve ter 11 dígitos, com ou sem pontuação")

        cpf = re.sub(r"[.-]", "", valor)
        if len(set(cpf)) == 1:
            raise ValueError("CPF inválido")

        for tamanho in (9, 10):
            soma = sum(int(digito) * peso for digito, peso in zip(cpf[:tamanho], range(tamanho + 1, 1, -1)))
            resto = soma % 11
            verificador = 0 if resto < 2 else 11 - resto
            if verificador != int(cpf[tamanho]):
                raise ValueError("CPF inválido")

        return cpf
