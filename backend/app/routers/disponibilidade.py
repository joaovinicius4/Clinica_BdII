from fastapi import APIRouter, HTTPException, status
from app.schemas.disponibilidade import DisponibilidadeCriacao 
from app.services.disponibilidade import (consultar_disponibilidades, cadastrar_disponibilidade, 
DisponibilidadeDuplicadaError, alterar_dados)


router = APIRouter(prefix="/disponibilidade", tags=["Disponibilidade"])

@router.get("/{crm}/{uf_crm}")
def listar(crm: str, uf_crm: str):
    return consultar_disponibilidades(crm, uf_crm)

@router.post("/{crm}/{uf_crm}", status_code=status.HTTP_201_CREATED)
def criar(crm: str, uf_crm: str, disponibilidade: DisponibilidadeCriacao):
    try:
        cadastrar_disponibilidade(crm, uf_crm, disponibilidade)
    except DisponibilidadeDuplicadaError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Essa disponibilidade para esse profissional já foi inserida",
        )
    return disponibilidade

@router.put("/{crm}/{uf_crm}/{dia_semana}/{hora_inicio}")
def alterar(crm: str,uf_crm: str,dia_semana: int,hora_inicio: str, disponibilidade: DisponibilidadeCriacao):
    resultado = alterar_dados(crm, uf_crm, dia_semana, hora_inicio, disponibilidade)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disponibilidade não encontrada para esse profissional",
        )
    return resultado




    





