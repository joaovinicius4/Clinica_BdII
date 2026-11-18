from typing import Annotated
from fastapi import APIRouter, HTTPException, Path, status
from app.schemas.consultorios import ConsultorioCriacao, ConsultorioDados
from app.services.consultorios import (ConsultorioComAgendamentosError,ConsultorioDuplicadoError,alterar_dados,
cadastrar_consultorio,consultar_consultorio,consultar_consultorios,excluir,inativar,reativar)


router = APIRouter(prefix="/consultorios", tags=["consultórios"])
NumeroConsultorio = Annotated[int, Path(ge=0, le=255)]

@router.get("")
def listar():
    return consultar_consultorios()

@router.post("", status_code=status.HTTP_201_CREATED)
def criar(consultorio: ConsultorioCriacao):
    try:
        cadastrar_consultorio(consultorio)
    except ConsultorioDuplicadoError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um consultório com esse número.",
        ) from erro
    return consultorio

@router.get("/{numero_consultorio}")
def obter(numero_consultorio: NumeroConsultorio):
    consultorio = consultar_consultorio(numero_consultorio)

    if consultorio is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultório não encontrado.",
        )
    return consultorio

@router.put("/{numero_consultorio}")
def atualizar(numero_consultorio: NumeroConsultorio, consultorio: ConsultorioDados):
    resultado = alterar_dados(numero_consultorio, consultorio)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultório não encontrado.",
        )
    return resultado

@router.patch("/{numero_consultorio}/inativar")
def inativar_cadastro(numero_consultorio: NumeroConsultorio):
    resultado = inativar(numero_consultorio)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultório não encontrado.",
        )
    return resultado

@router.patch("/{numero_consultorio}/reativar")
def reativar_cadastro(numero_consultorio: NumeroConsultorio):
    resultado = reativar(numero_consultorio)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultório não encontrado.",
        )
    return resultado

@router.delete("/{numero_consultorio}", status_code=status.HTTP_204_NO_CONTENT)
def remover(numero_consultorio: NumeroConsultorio):
    try:
        removido = excluir(numero_consultorio)
    except ConsultorioComAgendamentosError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Consultório possui agendamentos e não pode ser excluído. Inative o cadastro.",
        ) from erro
    if not removido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consultório não encontrado.",
        )