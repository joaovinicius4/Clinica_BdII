from fastapi import APIRouter, Depends, HTTPException, Path, status
from typing import Annotated
from app.core.sessoes import usuario_atual
from app.schemas.agendamentos import AgendamentoCriacao, AgendamentoResposta, ReagendamentoCriacao, HistoricoReagendamentoResposta
from app.schemas.usuarios import UsuarioResposta
from app.services.agendamentos import (
    CadastroIndisponivelError,
    ConflitoAgendamentoError,
    HorarioInvalidoError,
    ProfissionalIndisponivelError,
    VinculoInexistenteError,
    AgendamentoNaoEncontradoError, TransicaoInvalidaError,
    alterar_situacao, reagendar, consultar_agendamento, consultar_historico,
    cadastrar_agendamento,
    consultar_agendamentos,
)


router = APIRouter(prefix="/agendamentos", tags=["Agendamentos"])
CodigoAgendamento = Annotated[int, Path(ge=1, le=65535)]


@router.get("", response_model=list[AgendamentoResposta])
def listar():
    return consultar_agendamentos()


@router.post("", response_model=AgendamentoResposta, status_code=status.HTTP_201_CREATED)
def criar(agendamento: AgendamentoCriacao, usuario: UsuarioResposta = Depends(usuario_atual)):
    try:
        return cadastrar_agendamento(agendamento, usuario.login)
    except HorarioInvalidoError as erro:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(erro)) from erro
    except (CadastroIndisponivelError, VinculoInexistenteError,
            ProfissionalIndisponivelError, ConflitoAgendamentoError) as erro:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(erro)) from erro


@router.get("/{codigo}", response_model=AgendamentoResposta)
def obter(codigo: CodigoAgendamento):
    resultado = consultar_agendamento(codigo)
    if resultado is None:
        raise HTTPException(status_code=404, detail="Agendamento não encontrado.")
    return resultado


@router.get("/{codigo}/historico", response_model=list[HistoricoReagendamentoResposta])
def historico(codigo: CodigoAgendamento):
    try:
        return consultar_historico(codigo)
    except AgendamentoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro


def _mudar_situacao(codigo, situacao):
    try:
        return alterar_situacao(codigo, situacao)
    except AgendamentoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except (TransicaoInvalidaError, CadastroIndisponivelError, ConflitoAgendamentoError) as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro


@router.patch("/{codigo}/confirmar", response_model=AgendamentoResposta)
def confirmar(codigo: CodigoAgendamento):
    return _mudar_situacao(codigo, 'confirmado')


@router.patch("/{codigo}/cancelar", response_model=AgendamentoResposta)
def cancelar(codigo: CodigoAgendamento):
    return _mudar_situacao(codigo, 'cancelado')


@router.patch("/{codigo}/realizar", response_model=AgendamentoResposta)
def realizar(codigo: CodigoAgendamento):
    return _mudar_situacao(codigo, 'realizado')


@router.patch("/{codigo}/falta", response_model=AgendamentoResposta)
def registrar_falta(codigo: CodigoAgendamento):
    return _mudar_situacao(codigo, 'falta')


@router.patch("/{codigo}/reagendar", response_model=AgendamentoResposta)
def reagendar_consulta(codigo: CodigoAgendamento, dados: ReagendamentoCriacao,
                      usuario: UsuarioResposta = Depends(usuario_atual)):
    try:
        return reagendar(codigo, dados.inicio_consulta, usuario.login)
    except AgendamentoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    except HorarioInvalidoError as erro:
        raise HTTPException(status_code=422, detail=str(erro)) from erro
    except (TransicaoInvalidaError, CadastroIndisponivelError, VinculoInexistenteError,
            ProfissionalIndisponivelError, ConflitoAgendamentoError) as erro:
        raise HTTPException(status_code=409, detail=str(erro)) from erro
