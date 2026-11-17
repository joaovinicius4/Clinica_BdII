from fastapi import APIRouter, HTTPException, status
from app.services.profissionais import consultar_profissionais, cadastrar_profissionais, ProfissionalDuplicadoError
from app.schemas.profissionais import ProfissionalCriacao

router = APIRouter(prefix="/profissionais", tags=["Profissionais"])

@router.get("")
def listar():
    return consultar_profissionais()

@router.post("", status_code=status.HTTP_201_CREATED)
def criar(profissional: ProfissionalCriacao):
    try:
        cadastrar_profissionais(profissional)
    except ProfissionalDuplicadoError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um profissional com este CRM e UF.",
        )
    return profissional
