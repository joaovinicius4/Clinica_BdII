from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from app.database.conexao import criar_conexao
from app.repositories.agendamentos import (
    bloquear_consultorio, bloquear_especialidade, bloquear_paciente,
    bloquear_vinculo, buscar_agendamento, buscar_conflito, inserir_agendamento,
    listar_agendamentos,
)
from app.repositories.bloqueios_profissionais import buscar_sobreposicao_bloqueio
from app.repositories.disponibilidade import listar_disponibilidades
from app.repositories.profissionais import bloquear_profissional, buscar_profissional
from app.services.disponibilidade import _consulta_coberta

class AgendamentoInvalidoError(Exception):
    pass
class CadastroIndisponivelError(AgendamentoInvalidoError):
    pass
class VinculoInexistenteError(AgendamentoInvalidoError):
    pass
class HorarioInvalidoError(AgendamentoInvalidoError):
    pass
class ProfissionalIndisponivelError(AgendamentoInvalidoError):
    pass
class ConflitoAgendamentoError(AgendamentoInvalidoError):
    pass

def _exigir_ativo(registro, nome):
    if registro is None or not registro["ativo"]:
        raise CadastroIndisponivelError(f"{nome} inexistente ou inativo.")

def cadastrar_agendamento(agendamento, login_criador):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        # Ordem compartilhada para todos os futuros caminhos de reserva.
        profissional = bloquear_profissional(conexao, agendamento.crm, agendamento.uf_crm)
        _exigir_ativo(profissional, "Profissional")
        _exigir_ativo(bloquear_paciente(conexao, agendamento.cpf_paciente), "Paciente")
        _exigir_ativo(bloquear_consultorio(conexao, agendamento.numero_consultorio), "Consultório")
        _exigir_ativo(bloquear_especialidade(conexao, agendamento.codigo_especialidade), "Especialidade")
        if bloquear_vinculo(conexao, agendamento.crm, agendamento.uf_crm, agendamento.codigo_especialidade) is None:
            raise VinculoInexistenteError("Especialidade não vinculada ao profissional.")

        agora = datetime.now(ZoneInfo("America/Sao_Paulo")).replace(tzinfo=None)
        if agendamento.inicio_consulta <= agora:
            raise HorarioInvalidoError("O início da consulta deve estar no futuro.")

        profissional = buscar_profissional(conexao, agendamento.crm, agendamento.uf_crm)
        duracao = agendamento.duracao_minutos
        if duracao is None:
            duracao = profissional["duracao_consulta"]
        try:
            fim = agendamento.inicio_consulta + timedelta(minutes=duracao)
        except OverflowError as erro:
            raise HorarioInvalidoError("O término da consulta está fora do intervalo permitido.") from erro

        faixas = listar_disponibilidades(conexao, agendamento.crm, agendamento.uf_crm)
        intervalo = {"inicio_consulta": agendamento.inicio_consulta, "fim_consulta": fim}
        if not _consulta_coberta(intervalo, faixas):
            raise ProfissionalIndisponivelError("Consulta fora da disponibilidade do profissional.")
        if buscar_sobreposicao_bloqueio(conexao, agendamento.crm, agendamento.uf_crm, agendamento.inicio_consulta, fim) is not None:
            raise ProfissionalIndisponivelError("Consulta sobreposta a um bloqueio do profissional.")
        if buscar_conflito(conexao, agendamento, fim) is not None:
            raise ConflitoAgendamentoError("Paciente, profissional ou consultório já possui consulta no período.")

        codigo = inserir_agendamento(conexao, agendamento, fim, login_criador)
        resultado = buscar_agendamento(conexao, codigo)
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def consultar_agendamentos():
    conexao = criar_conexao()
    try:
        return listar_agendamentos(conexao)
    finally:
        conexao.close()
