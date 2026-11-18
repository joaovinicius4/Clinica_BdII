from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app.schemas.especialidades import EspecialidadeCriacao, EspecialidadeDados
from app.services.especialidades import (
    EspecialidadeComVinculosError,
    EspecialidadeDuplicadaError,
    alterar_dados,
    cadastrar_especialidade,
    consultar_especialidade,
    consultar_especialidades,
    excluir,
    inativar,
    reativar,
)

router = APIRouter(prefix="/especialidades", tags=["Especialidades"])
CodigoEspecialidade = Annotated[int, Path(ge=0, le=255)]


@router.get("")
def listar():
    return consultar_especialidades()


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(especialidade: EspecialidadeCriacao):
    try:
        cadastrar_especialidade(especialidade)
    except EspecialidadeDuplicadaError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma especialidade com este código ou nome.",
        ) from erro
    return especialidade


@router.get("/{codigo_especialidade}")
def obter(codigo_especialidade: CodigoEspecialidade):
    resultado = consultar_especialidade(codigo_especialidade)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especialidade não encontrada.",
        )
    return resultado


@router.put("/{codigo_especialidade}")
def atualizar(codigo_especialidade: CodigoEspecialidade, especialidade: EspecialidadeDados):
    try:
        resultado = alterar_dados(codigo_especialidade, especialidade)
    except EspecialidadeDuplicadaError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma especialidade com este nome.",
        ) from erro
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especialidade não encontrada.",
        )
    return resultado


@router.patch("/{codigo_especialidade}/inativar")
def inativar_cadastro(codigo_especialidade: CodigoEspecialidade):
    resultado = inativar(codigo_especialidade)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especialidade não encontrada.",
        )
    return resultado


@router.patch("/{codigo_especialidade}/reativar")
def reativar_cadastro(codigo_especialidade: CodigoEspecialidade):
    resultado = reativar(codigo_especialidade)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especialidade não encontrada.",
        )
    return resultado


@router.delete("/{codigo_especialidade}", status_code=status.HTTP_204_NO_CONTENT)
def remover(codigo_especialidade: CodigoEspecialidade):
    try:
        removido = excluir(codigo_especialidade)
    except EspecialidadeComVinculosError as erro:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Especialidade possui vínculos e não pode ser excluída. Inative o cadastro.",
        ) from erro
    if not removido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Especialidade não encontrada.",
        )
