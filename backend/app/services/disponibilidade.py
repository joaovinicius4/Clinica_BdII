from mysql.connector import IntegrityError, errorcode
from app.database.conexao import criar_conexao
from app.repositories.disponibilidade import (alterar_disponibilidade, buscar_disponibilidade,
excluir_disponibilidade,inserir_disponibilidade, listar_disponibilidades,)
from app.repositories.profissionais import buscar_profissional

class DisponibilidadeDuplicadaError(Exception):
    pass
class ProfissionalNaoEncontradoError(Exception):
    pass
class ReferenciaInexistenteError(Exception):
    pass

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
        if buscar_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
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
        if buscar_disponibilidade(
            conexao, crm, uf_crm, dia_semana, hora_inicio
        ) is None:
            conexao.rollback()
            return None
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
