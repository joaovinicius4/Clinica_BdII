from mysql.connector import IntegrityError, errorcode
from app.database.conexao import criar_conexao
from app.repositories.bloqueios_profissionais import (listar_bloqueios, buscar_bloqueio,
buscar_sobreposicao_bloqueio, buscar_consulta_conflitante, inserir_bloqueio,
alterar_bloqueio, excluir_bloqueio)
from app.repositories.profissionais import buscar_profissional, bloquear_profissional

class ProfissionalNaoEncontradoError(Exception):
    pass
class BloqueioDuplicadoError(Exception):
    pass
class BloqueioSobrepostoError(Exception):
    pass

class BloqueioComConsultaError(Exception):
    def __init__(self, codigo_agendamento):
        self.codigo_agendamento = codigo_agendamento
        super().__init__(f"O bloqueio conflita com o agendamento {codigo_agendamento}.")

def consultar_bloqueios(crm, uf_crm):
    conexao = criar_conexao()
    try:
        if buscar_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        return listar_bloqueios(conexao, crm, uf_crm)
    finally:
        conexao.close()

def consultar_bloqueio(crm, uf_crm, inicio_bloqueio):
    conexao = criar_conexao()
    try:
        return buscar_bloqueio(conexao, crm, uf_crm, inicio_bloqueio)
    finally:
        conexao.close()

def _validar_conflitos(conexao, crm, uf_crm, bloqueio, inicio_ignorado=None):
    if buscar_sobreposicao_bloqueio(
        conexao, crm, uf_crm, bloqueio.inicio_bloqueio, bloqueio.fim_bloqueio, inicio_ignorado
    ) is not None:
        raise BloqueioSobrepostoError()
    consulta = buscar_consulta_conflitante(
        conexao, crm, uf_crm, bloqueio.inicio_bloqueio, bloqueio.fim_bloqueio
    )
    if consulta is not None:
        raise BloqueioComConsultaError(consulta["codigo_agendamento"])

def cadastrar_bloqueio(crm, uf_crm, bloqueio):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        if bloquear_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        _validar_conflitos(conexao, crm, uf_crm, bloqueio)
        inserir_bloqueio(conexao, crm, uf_crm, bloqueio)
        conexao.commit()
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise BloqueioDuplicadoError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def alterar_dados(crm, uf_crm, inicio_anterior, bloqueio):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        if bloquear_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        if buscar_bloqueio(conexao, crm, uf_crm, inicio_anterior) is None:
            conexao.rollback()
            return None
        _validar_conflitos(conexao, crm, uf_crm, bloqueio, inicio_anterior)
        alterar_bloqueio(conexao, crm, uf_crm, inicio_anterior, bloqueio)
        resultado = buscar_bloqueio(conexao, crm, uf_crm, bloqueio.inicio_bloqueio)
        conexao.commit()
        return resultado
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise BloqueioDuplicadoError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def excluir(crm, uf_crm, inicio_bloqueio):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        if bloquear_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        if excluir_bloqueio(conexao, crm, uf_crm, inicio_bloqueio) == 0:
            conexao.rollback()
            return False
        conexao.commit()
        return True
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()