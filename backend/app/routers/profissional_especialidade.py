from typing import Annotated
from fastapi import APIRouter, HTTPException, Path, status
from app.routers.profissionais import normalizar_uf
from app.services.profissional_especialidade import (
    EspecialidadeNaoEncontradaError,
    ProfissionalNaoEncontradoError,
    ReferenciaInexistenteError,
    VinculoComAgendamentosError,
    VinculoDuplicadoError,consultar_especialidades_do_profissional,criar_vinculo,remover_vinculo,)

router = APIRouter(prefix="/profissionais", tags=["Profissionais e especialidades"])
CodigoEspecialidade = Annotated[int, Path(ge=0, le=255)]

@router.get("/{crm}/{uf_crm}/especialidades")
def listar(crm: str, uf_crm: str):
    try:
        return consultar_especialidades_do_profissional(crm, normalizar_uf(uf_crm))
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        ) from erro

@router.post(
    "/{crm}/{uf_crm}/especialidades/{codigo_especialidade}",
    status_code=status.HTTP_201_CREATED,
)
def criar(crm: str, uf_crm: str, codigo_especialidade: CodigoEspecialidade):
    uf_crm = normalizar_uf(uf_crm)
    try:
        criar_vinculo(crm, uf_crm, codigo_especialidade)
    except ProfissionalNaoEncontradoError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        ) from erro
    except EspecialidadeNaoEncontradaError as erro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especialidade não encontrada.",
        ) from erro
    except ReferenciaInexistenteError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profissional ou especialidade não está mais disponível.",
        ) from erro
    except VinculoDuplicadoError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="O profissional já possui vínculo com esta especialidade.",
        ) from erro
    return {"crm": crm, "uf_crm": uf_crm, "codigo_especialidade": codigo_especialidade}

@router.delete(
    "/{crm}/{uf_crm}/especialidades/{codigo_especialidade}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remover(crm: str, uf_crm: str, codigo_especialidade: CodigoEspecialidade):
    try:
        removido = remover_vinculo(crm, normalizar_uf(uf_crm), codigo_especialidade)
    except VinculoComAgendamentosError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="O vínculo possui agendamentos e não pode ser excluído.",
        ) from erro
    if not removido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vínculo não encontrado.",
        )