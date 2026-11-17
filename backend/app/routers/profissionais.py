from fastapi import APIRouter, HTTPException, status
from app.services.profissionais import consultar_profissionais, consultar_profissional, cadastrar_profissionais, alterar_dados, ProfissionalDuplicadoError
from app.schemas.profissionais import ProfissionalCriacao, ProfissionalDados, validar_uf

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

def normalizar_uf(uf_crm: str) -> str:
    try:
        return validar_uf(uf_crm)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(erro),
        ) from erro

@router.get("/{crm}/{uf_crm}")
def obter(crm: str, uf_crm: str):
    profissional = consultar_profissional(crm, normalizar_uf(uf_crm))
    if profissional is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        )
    return profissional

@router.put("/{crm}/{uf_crm}")
def atualizar(crm: str, uf_crm: str, profissionais: ProfissionalDados):
    uf_crm = normalizar_uf(uf_crm)
    resultado = alterar_dados(crm, uf_crm, profissionais)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profissional não encontrado.",
        )
    return resultado

