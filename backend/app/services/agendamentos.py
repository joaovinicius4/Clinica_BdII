from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo
from app.database.conexao import criar_conexao
from app.repositories.agendamentos import (
    bloquear_consultorio, bloquear_especialidade, bloquear_paciente,
    bloquear_vinculo, buscar_agendamento, buscar_conflito, inserir_agendamento,
    listar_agendamentos, bloquear_agendamento, atualizar_situacao,
    atualizar_horario, inserir_historico, listar_historico,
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
class AgendamentoNaoEncontradoError(Exception):
    pass
class TransicaoInvalidaError(AgendamentoInvalidoError):
    pass

def _agora():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).replace(tzinfo=None, microsecond=0)

def _buscar_profissional_e_bloquear(conexao, codigo):
    anterior = buscar_agendamento(conexao, codigo)
    if anterior is None:
        raise AgendamentoNaoEncontradoError("Agendamento não encontrado.")
    if bloquear_profissional(conexao, anterior['crm'], anterior['uf_crm']) is None:
        raise CadastroIndisponivelError("Profissional inexistente.")
    return anterior


def _conferir_mesmo_profissional(anterior, atual):
    if atual is None:
        raise AgendamentoNaoEncontradoError("Agendamento não encontrado.")
    if (anterior['crm'], anterior['uf_crm']) != (atual['crm'], atual['uf_crm']):
        raise ConflitoAgendamentoError("O profissional do agendamento foi alterado; tente novamente.")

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


def consultar_agendamento(codigo):
    conexao = criar_conexao()
    try:
        return buscar_agendamento(conexao, codigo)
    finally:
        conexao.close()


def consultar_historico(codigo):
    conexao = criar_conexao()
    try:
        if buscar_agendamento(conexao, codigo) is None:
            raise AgendamentoNaoEncontradoError("Agendamento não encontrado.")
        return listar_historico(conexao, codigo)
    finally:
        conexao.close()


def alterar_situacao(codigo, nova_situacao):
    permitidas = {
        'agendado': {'confirmado', 'cancelado', 'realizado', 'falta'},
        'confirmado': {'cancelado', 'realizado', 'falta'},
    }
    conexao = criar_conexao()
    try:
        conexao.start_transaction(isolation_level='READ COMMITTED')
        anterior = _buscar_profissional_e_bloquear(conexao, codigo)
        atual = bloquear_agendamento(conexao, codigo)
        _conferir_mesmo_profissional(anterior, atual)
        if nova_situacao not in permitidas.get(atual['situacao'], set()):
            raise TransicaoInvalidaError("Esta mudança de situação não é permitida.")
        agora = _agora()
        if nova_situacao in ('confirmado', 'cancelado') and agora >= atual['inicio_consulta']:
            raise TransicaoInvalidaError("A consulta já começou.")
        if nova_situacao in ('realizado', 'falta') and agora < atual['inicio_consulta']:
            raise TransicaoInvalidaError("A consulta ainda não começou.")
        atualizar_situacao(conexao, codigo, nova_situacao)
        resultado = buscar_agendamento(conexao, codigo)
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def reagendar(codigo, novo_inicio, login_operador):
    conexao = criar_conexao()
    try:
        conexao.start_transaction(isolation_level='READ COMMITTED')
        anterior = _buscar_profissional_e_bloquear(conexao, codigo)
        _exigir_ativo(bloquear_paciente(conexao, anterior['cpf_paciente']), "Paciente")
        _exigir_ativo(bloquear_consultorio(conexao, anterior['numero_consultorio']), "Consultório")
        _exigir_ativo(bloquear_especialidade(conexao, anterior['codigo_especialidade']), "Especialidade")
        if bloquear_vinculo(conexao, anterior['crm'], anterior['uf_crm'], anterior['codigo_especialidade']) is None:
            raise VinculoInexistenteError("Especialidade não vinculada ao profissional.")
        atual = bloquear_agendamento(conexao, codigo)
        _conferir_mesmo_profissional(anterior, atual)
        if any(anterior[campo] != atual[campo] for campo in ('cpf_paciente', 'numero_consultorio', 'codigo_especialidade')):
            raise ConflitoAgendamentoError("Dados do agendamento foram alterados; tente novamente.")
        agora = _agora()
        if atual['situacao'] not in ('agendado', 'confirmado') or agora >= atual['inicio_consulta']:
            raise TransicaoInvalidaError("Esta consulta não pode mais ser reagendada.")
        if novo_inicio <= agora or novo_inicio == atual['inicio_consulta']:
            raise HorarioInvalidoError("Informe um novo início futuro diferente do atual.")
        try:
            fim = novo_inicio + (atual['fim_consulta'] - atual['inicio_consulta'])
        except OverflowError as erro:
            raise HorarioInvalidoError("O término está fora do intervalo permitido.") from erro
        dados = SimpleNamespace(**atual)
        dados.inicio_consulta = novo_inicio
        intervalo = {'inicio_consulta': novo_inicio, 'fim_consulta': fim}
        if not _consulta_coberta(intervalo, listar_disponibilidades(conexao, atual['crm'], atual['uf_crm'])):
            raise ProfissionalIndisponivelError("Consulta fora da disponibilidade do profissional.")
        if buscar_sobreposicao_bloqueio(conexao, atual['crm'], atual['uf_crm'], novo_inicio, fim) is not None:
            raise ProfissionalIndisponivelError("Consulta sobreposta a um bloqueio do profissional.")
        if buscar_conflito(conexao, dados, fim, codigo) is not None:
            raise ConflitoAgendamentoError("Paciente, profissional ou consultório já possui consulta no período.")
        atualizar_horario(conexao, codigo, novo_inicio, fim)
        inserir_historico(conexao, atual, novo_inicio, fim, agora, login_operador)
        resultado = buscar_agendamento(conexao, codigo)
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
