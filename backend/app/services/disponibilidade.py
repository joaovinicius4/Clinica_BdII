from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
from mysql.connector import IntegrityError, errorcode
from app.database.conexao import criar_conexao
from app.repositories.disponibilidade import (alterar_disponibilidade, buscar_disponibilidade, buscar_sobreposicao,
excluir_disponibilidade,inserir_disponibilidade, listar_consultas_futuras,
listar_disponibilidades)
from app.repositories.profissionais import bloquear_profissional, buscar_profissional

class DisponibilidadeDuplicadaError(Exception):
    pass
class DisponibilidadeSobrepostaError(Exception):
    pass
class ProfissionalNaoEncontradoError(Exception):
    pass
class ReferenciaInexistenteError(Exception):
    pass

class DisponibilidadeComConsultasError(Exception):
    def __init__(self, codigo_agendamento):
        self.codigo_agendamento = codigo_agendamento
        super().__init__(
            f"A mudança deixa o agendamento {codigo_agendamento} sem disponibilidade. "
            "Reagende ou cancele a consulta antes de alterar a faixa."
        )

def _horario_na_data(dia, horario):
    horas, minutos, segundos = map(int, horario.split(":"))
    return datetime.combine(dia, time.min) + timedelta(
        hours=horas, minutes=minutos, seconds=segundos
    )

def _consulta_coberta(consulta, faixas):
    """Recebe faixas ordenadas e verifica cobertura contínua, inclusive meia-noite."""
    coberto_ate = consulta["inicio_consulta"]
    fim = consulta["fim_consulta"]
    dia = coberto_ate.date()
    while coberto_ate < fim:
        fim_dia = datetime.combine(dia, time.min) + timedelta(days=1)
        limite = min(fim, fim_dia)
        for faixa in faixas:
            if faixa["dia_semana"] != dia.isoweekday():
                continue
            inicio_faixa = _horario_na_data(dia, faixa["hora_inicio"])
            fim_faixa = _horario_na_data(dia, faixa["hora_fim"])
            if inicio_faixa > coberto_ate:
                break
            if fim_faixa > coberto_ate:
                coberto_ate = fim_faixa
            if coberto_ate >= limite:
                break
        if coberto_ate < limite:
            return False
        dia += timedelta(days=1)
    return True

def _proteger_consultas_futuras(
    conexao, crm, uf_crm, faixa_anterior, nova_faixa=None
):
    # Chamado depois do bloqueio do profissional, na mesma transação.
    agora = datetime.now(ZoneInfo("America/Sao_Paulo")).replace(tzinfo=None)
    consultas = listar_consultas_futuras(conexao, crm, uf_crm, agora)
    faixas_atuais = listar_disponibilidades(conexao, crm, uf_crm)
    faixas_propostas = [
        faixa for faixa in faixas_atuais
        if (faixa["dia_semana"], faixa["hora_inicio"])
        != (faixa_anterior["dia_semana"], faixa_anterior["hora_inicio"])
    ]
    if nova_faixa is not None:
        faixas_propostas.append({
            "dia_semana": nova_faixa.dia_semana,
            "hora_inicio": nova_faixa.hora_inicio,
            "hora_fim": nova_faixa.hora_fim,
        })
    faixas_propostas.sort(key=lambda faixa: (faixa["dia_semana"], faixa["hora_inicio"]))
    for consulta in consultas:
        # Inconsistências anteriores e independentes não bloqueiam esta operação.
        if (_consulta_coberta(consulta, faixas_atuais)
                and not _consulta_coberta(consulta, faixas_propostas)):
            raise DisponibilidadeComConsultasError(consulta["codigo_agendamento"])

def consultar_disponibilidades(crm, uf_crm):
    conexao = criar_conexao()
    try:
        if buscar_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        return listar_disponibilidades(conexao, crm, uf_crm)
    finally:
        conexao.close()

def consultar_disponibilidade(crm, uf_crm, dia_semana, hora_inicio):
    conexao = criar_conexao()
    try:
        return buscar_disponibilidade(conexao, crm, uf_crm, dia_semana, hora_inicio)
    finally:
        conexao.close()

def cadastrar_disponibilidade(crm, uf_crm, disponibilidade):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        if bloquear_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        if buscar_disponibilidade(
            conexao, crm, uf_crm,
            disponibilidade.dia_semana, disponibilidade.hora_inicio,
        ) is not None:
            raise DisponibilidadeDuplicadaError()
        if buscar_sobreposicao(conexao, crm, uf_crm, disponibilidade) is not None:
            raise DisponibilidadeSobrepostaError()
        inserir_disponibilidade(conexao, crm, uf_crm, disponibilidade)
        conexao.commit()
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise DisponibilidadeDuplicadaError() from erro
        if erro.errno == errorcode.ER_NO_REFERENCED_ROW_2:
            raise ReferenciaInexistenteError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def alterar_dados(crm, uf_crm, dia_semana, hora_inicio, disponibilidade):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        if bloquear_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        faixa_anterior = buscar_disponibilidade(
            conexao, crm, uf_crm, dia_semana, hora_inicio
        )
        if faixa_anterior is None:
            conexao.rollback()
            return None
        if buscar_sobreposicao(
            conexao, crm, uf_crm, disponibilidade,
            faixa_ignorada=(dia_semana, hora_inicio),
        ) is not None:
            raise DisponibilidadeSobrepostaError()
        _proteger_consultas_futuras(
            conexao, crm, uf_crm, faixa_anterior, disponibilidade
        )
        alterar_disponibilidade(
            conexao, crm, uf_crm, dia_semana, hora_inicio, disponibilidade
        )
        resultado = buscar_disponibilidade(
            conexao, crm, uf_crm,
            disponibilidade.dia_semana, disponibilidade.hora_inicio,
        )
        if resultado is None:
            conexao.rollback()
            return None
        conexao.commit()
        return resultado
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise DisponibilidadeDuplicadaError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def excluir(crm, uf_crm, dia_semana, hora_inicio):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        if bloquear_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        faixa_anterior = buscar_disponibilidade(
            conexao, crm, uf_crm, dia_semana, hora_inicio
        )
        if faixa_anterior is None:
            conexao.rollback()
            return False
        _proteger_consultas_futuras(conexao, crm, uf_crm, faixa_anterior)
        quantidade = excluir_disponibilidade(
            conexao, crm, uf_crm, dia_semana, hora_inicio
        )
        if quantidade == 0:
            conexao.rollback()
            return False
        conexao.commit()
        return True
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()