from mysql.connector import IntegrityError, errorcode
from app.database.conexao import criar_conexao
from app.repositories.consultorios import (alterar_consultorio,buscar_consultorio,excluir_consultorio,
inativar_consultorio,inserir_consultorio,listar_consultorios,reativar_consultorio,)

class ConsultorioDuplicadoError(Exception):
    pass
class ConsultorioComAgendamentosError(Exception):
    pass

def consultar_consultorios():
    conexao = criar_conexao()
    try:
        return listar_consultorios(conexao)
    finally:
        conexao.close()

def consultar_consultorio(numero_consultorio):
    conexao = criar_conexao()
    try:
        return buscar_consultorio(conexao, numero_consultorio)
    finally:
        conexao.close()

def cadastrar_consultorio(consultorio):
    conexao = criar_conexao()
    try:
        inserir_consultorio(conexao, consultorio)
        conexao.commit()
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise ConsultorioDuplicadoError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def alterar_dados(numero_consultorio, consultorio):
    conexao = criar_conexao()
    try:
        alterar_consultorio(conexao, numero_consultorio, consultorio)
        resultado = buscar_consultorio(conexao, numero_consultorio)
        if resultado is None:
            conexao.rollback()
            return None
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def inativar(numero_consultorio):
    conexao = criar_conexao()
    try:
        inativar_consultorio(conexao, numero_consultorio)
        resultado = buscar_consultorio(conexao, numero_consultorio)
        if resultado is None:
            conexao.rollback()
            return None
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def reativar(numero_consultorio):
    conexao = criar_conexao()
    try:
        reativar_consultorio(conexao, numero_consultorio)
        resultado = buscar_consultorio(conexao, numero_consultorio)
        if resultado is None:
            conexao.rollback()
            return None
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def excluir(numero_consultorio):
    conexao = criar_conexao()
    try:
        quantidade = excluir_consultorio(conexao, numero_consultorio)
        if quantidade == 0:
            conexao.rollback()
            return False
        conexao.commit()
        return True
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            raise ConsultorioComAgendamentosError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()