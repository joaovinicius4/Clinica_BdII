from typing import Annotated
from fastapi import APIRouter, HTTPException, Path, status
from app.routers.profissionais import normalizar_uf
from app.schemas.disponibilidade import DisponibilidadeCriacao 
from app.services.disponibilidade import (DisponibilidadeComConsultasError,DisponibilidadeDuplicadaError,
DisponibilidadeSobrepostaError,ProfissionalNaoEncontradoError,ReferenciaInexistenteError,alterar_dados,
cadastrar_disponibilidade,consultar_disponibilidades,consultar_disponibilidade,excluir)


router = APIRouter(prefix="/disponibilidade", tags=["Disponibilidade"])
DiaSemana = Annotated[int, Path(ge=1, le=7)]
HoraInicio = Annotated[
    str, Path(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?$")
]

@router.get("/{crm}/{uf_crm}")
def listar(crm: str, uf_crm: str):
    try:
        return consultar_disponibilidades(crm, normalizar_uf(uf_crm))
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        ) from erro

@router.post("/{crm}/{uf_crm}", status_code=status.HTTP_201_CREATED)
def criar(crm: str, uf_crm: str, disponibilidade: DisponibilidadeCriacao):
    try:
        cadastrar_disponibilidade(crm, normalizar_uf(uf_crm), disponibilidade)
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        ) from erro
    except DisponibilidadeDuplicadaError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Essa disponibilidade para esse profissional já foi inserida",
        ) from erro
    except DisponibilidadeSobrepostaError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A faixa se sobrepõe a outra disponibilidade do profissional.",
        ) from erro
    except ReferenciaInexistenteError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="O profissional não está mais disponível.",
        ) from erro
    return disponibilidade

@router.get("/{crm}/{uf_crm}/{dia_semana}/{hora_inicio}")
def obter(crm: str, uf_crm: str, dia_semana: DiaSemana, hora_inicio: HoraInicio):
    uf_crm = normalizar_uf(uf_crm)
    if len(hora_inicio) == 5:
        hora_inicio += ":00"
    resultado = consultar_disponibilidade(crm, uf_crm, dia_semana, hora_inicio)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disponibilidade não encontrada para esse profissional.",
        )
    return resultado

@router.put("/{crm}/{uf_crm}/{dia_semana}/{hora_inicio}")
def alterar(crm: str, uf_crm: str, dia_semana: DiaSemana, hora_inicio: HoraInicio, disponibilidade: DisponibilidadeCriacao):
    uf_crm = normalizar_uf(uf_crm)
    if len(hora_inicio) == 5:
        hora_inicio += ":00"
    try:
        resultado = alterar_dados(crm, uf_crm, dia_semana, hora_inicio, disponibilidade)
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        ) from erro
    except DisponibilidadeDuplicadaError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Essa disponibilidade para esse profissional já foi inserida.",
        ) from erro
    except DisponibilidadeSobrepostaError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A faixa se sobrepõe a outra disponibilidade do profissional.",
        ) from erro
    except DisponibilidadeComConsultasError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(erro),
        ) from erro
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disponibilidade não encontrada para esse profissional",
        )
    return resultado

@router.delete("/{crm}/{uf_crm}/{dia_semana}/{hora_inicio}", status_code=status.HTTP_204_NO_CONTENT)
def remover(crm: str, uf_crm: str, dia_semana: DiaSemana, hora_inicio: HoraInicio):
    uf_crm = normalizar_uf(uf_crm)
    if len(hora_inicio) == 5:
        hora_inicio += ":00"
    try:
        removido = excluir(crm, uf_crm, dia_semana, hora_inicio)
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        ) from erro
    except DisponibilidadeComConsultasError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(erro),
        ) from erro
    if not removido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disponibilidade não encontrada para esse profissional.",
        )




    





