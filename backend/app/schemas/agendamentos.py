from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.schemas.pacientes import PacienteCriacao
from app.schemas.profissionais import validar_uf


class AgendamentoCriacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cpf_paciente: str
    crm: str = Field(min_length=1, max_length=10)
    uf_crm: str
    codigo_especialidade: int = Field(ge=0, le=255, strict=True)
    numero_consultorio: int = Field(ge=0, le=255, strict=True)
    inicio_consulta: datetime
    duracao_minutos: int | None = Field(default=None, ge=1, le=1440, strict=True)

    @field_validator("cpf_paciente")
    @classmethod
    def validar_cpf(cls, valor: str) -> str:
        return PacienteCriacao.validar_cpf(valor)

    @field_validator("crm", mode="before")
    @classmethod
    def limpar_crm(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("uf_crm")
    @classmethod
    def validar_uf_crm(cls, valor: str) -> str:
        return validar_uf(valor)

    @field_validator("inicio_consulta")
    @classmethod
    def validar_data_local(cls, valor: datetime) -> datetime:
        if valor.utcoffset() is not None or valor.microsecond:
            raise ValueError("Use data e hora local sem fuso e sem frações de segundo")
        return valor

class AgendamentoResposta(BaseModel):
    codigo_agendamento: int
    cpf_paciente: str
    crm: str
    uf_crm: str
    codigo_especialidade: int
    numero_consultorio: int
    inicio_consulta: datetime
    fim_consulta: datetime
    situacao: Literal["agendado", "confirmado", "realizado", "cancelado", "falta"]
    login_criador: str

class ReagendamentoCriacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    inicio_consulta: datetime

    @field_validator("inicio_consulta")
    @classmethod
    def validar_data_local(cls, valor: datetime) -> datetime:
        if valor.utcoffset() is not None or valor.microsecond:
            raise ValueError("Use data e hora local sem fuso e sem frações de segundo")
        return valor


class HistoricoReagendamentoResposta(BaseModel):
    codigo_historico: int
    codigo_agendamento: int
    inicio_anterior: datetime
    fim_anterior: datetime
    inicio_novo: datetime
    fim_novo: datetime
    alterado_em: datetime
    login_operador: str
