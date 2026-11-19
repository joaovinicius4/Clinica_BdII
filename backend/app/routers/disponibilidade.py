from fastapi import APIRouter, HTTPException, status
from app.schemas.disponibilidade import DisponibilidadeCriacao 
from app.services.disponibilidade import (DisponibilidadeComConsultasError,DisponibilidadeDuplicadaError,
DisponibilidadeSobrepostaError,ProfissionalNaoEncontradoError,ReferenciaInexistenteError,alterar_dados,
cadastrar_disponibilidade,consultar_disponibilidades)


router = APIRouter(prefix="/disponibilidade", tags=["Disponibilidade"])

@router.get("/{crm}/{uf_crm}")
def listar(crm: str, uf_crm: str):
    try:
        return consultar_disponibilidades(crm, uf_crm)
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        ) from erro

@router.post("/{crm}/{uf_crm}", status_code=status.HTTP_201_CREATED)
def criar(crm: str, uf_crm: str, disponibilidade: DisponibilidadeCriacao):
    try:
        cadastrar_disponibilidade(crm, uf_crm, disponibilidade)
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

@router.put("/{crm}/{uf_crm}/{dia_semana}/{hora_inicio}")
def alterar(crm: str,uf_crm: str,dia_semana: int,hora_inicio: str, disponibilidade: DisponibilidadeCriacao):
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




    





