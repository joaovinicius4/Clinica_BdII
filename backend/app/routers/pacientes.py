from fastapi import APIRouter, HTTPException, status
from app.schemas.pacientes import PacienteCriacao, PacienteDados
from app.services.pacientes import PacienteDuplicadoError, alterar_dados, cadastrar_paciente, consultar_pacientes, consultar_paciente, inativar, reativar, excluir, PacienteComVinculosError

router = APIRouter(prefix="/pacientes", tags=["Pacientes"])

@router.get("")
def listar():
    return consultar_pacientes()

@router.post("", status_code=status.HTTP_201_CREATED)
def criar(paciente: PacienteCriacao):
    try:
        cadastrar_paciente(paciente)
    except PacienteDuplicadoError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um paciente com este CPF.",
        )
    return paciente

@router.get("/{cpf}")
def obter(cpf: str):
    paciente = consultar_paciente(cpf)

    if paciente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente não encontrado.",
        )
    return paciente

@router.put("/{cpf}")
def atualizar(cpf: str, paciente: PacienteDados):
    resultado = alterar_dados(cpf, paciente)

    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente não encontrado.",
        )
    return resultado

@router.patch("/{cpf}/inativar")
def inativar_cadastro(cpf: str):
    paciente = inativar(cpf)
    if paciente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente não encontrado.",
        )
    return paciente

@router.patch("/{cpf}/reativar")
def reativar_cadastro(cpf: str):
    paciente = reativar(cpf)
    if paciente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente não encontrado.",
        )
    return paciente

@router.delete("/{cpf}", status_code=status.HTTP_204_NO_CONTENT)
def remover(cpf: str):
    try:
        removido = excluir(cpf)
    except PacienteComVinculosError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Paciente possui vínculos e não pode ser excluído. Inative o cadastro.",
        )

    if not removido:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente não encontrado.",
        )