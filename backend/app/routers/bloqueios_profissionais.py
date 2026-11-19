from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from app.routers.profissionais import normalizar_uf
from app.schemas.bloqueios_profissionais import BloqueioCriacao
from app.services.bloqueios_profissionais import (consultar_bloqueios, consultar_bloqueio,
cadastrar_bloqueio, alterar_dados, excluir, ProfissionalNaoEncontradoError,
BloqueioDuplicadoError, BloqueioSobrepostoError, BloqueioComConsultaError)

router = APIRouter(prefix="/profissionais/{crm}/{uf_crm}/bloqueios", tags=["Bloqueios de profissionais"])

def validar_inicio(inicio_bloqueio: datetime):
    if inicio_bloqueio.utcoffset() is not None or inicio_bloqueio.microsecond:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Use data e hora local sem fuso e sem frações de segundo.",
        )
    return inicio_bloqueio

@router.get("")
def listar(crm: str, uf_crm: str):
    try:
        return consultar_bloqueios(crm, normalizar_uf(uf_crm))
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail="Profissional não encontrado.") from erro

@router.post("", status_code=status.HTTP_201_CREATED)
def criar(crm: str, uf_crm: str, bloqueio: BloqueioCriacao):
    try:
        cadastrar_bloqueio(crm, normalizar_uf(uf_crm), bloqueio)
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail="Profissional não encontrado.") from erro
    except BloqueioDuplicadoError as erro:
        raise HTTPException(status_code=409, detail="Já existe um bloqueio com esse início.") from erro
    except BloqueioSobrepostoError as erro:
        raise HTTPException(status_code=409, detail="O bloqueio se sobrepõe a outro bloqueio.") from erro
    except BloqueioComConsultaError as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro
    return bloqueio

@router.get("/{inicio_bloqueio}")
def obter(crm: str, uf_crm: str, inicio_bloqueio: datetime):
    resultado = consultar_bloqueio(crm, normalizar_uf(uf_crm), validar_inicio(inicio_bloqueio))
    if resultado is None:
        raise HTTPException(status_code=404, detail="Bloqueio não encontrado.")
    return resultado

@router.put("/{inicio_bloqueio}")
def atualizar(crm: str, uf_crm: str, inicio_bloqueio: datetime, bloqueio: BloqueioCriacao):
    try:
        resultado = alterar_dados(crm, normalizar_uf(uf_crm), validar_inicio(inicio_bloqueio), bloqueio)
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail="Profissional não encontrado.") from erro
    except BloqueioDuplicadoError as erro:
        raise HTTPException(status_code=409, detail="Já existe um bloqueio com esse início.") from erro
    except BloqueioSobrepostoError as erro:
        raise HTTPException(status_code=409, detail="O bloqueio se sobrepõe a outro bloqueio.") from erro
    except BloqueioComConsultaError as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro
    if resultado is None:
        raise HTTPException(status_code=404, detail="Bloqueio não encontrado.")
    return resultado

@router.delete("/{inicio_bloqueio}", status_code=status.HTTP_204_NO_CONTENT)
def remover(crm: str, uf_crm: str, inicio_bloqueio: datetime):
    try:
        removido = excluir(crm, normalizar_uf(uf_crm), validar_inicio(inicio_bloqueio))
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail="Profissional não encontrado.") from erro
    if not removido:
        raise HTTPException(status_code=404, detail="Bloqueio não encontrado.")