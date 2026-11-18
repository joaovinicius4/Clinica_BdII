from mysql.connector import IntegrityError, errorcode

from app.database.conexao import criar_conexao
from app.repositories.especialidades import (alterar_especialidade,buscar_especialidade,excluir_especialidade,
inativar_especialidade,inserir_especialidade,listar_especialidades,reativar_especialidade,)

class EspecialidadeDuplicadaError(Exception):
    pass
class EspecialidadeComVinculosError(Exception):
    pass

def consultar_especialidades():
    conexao = criar_conexao()
    try:
        return listar_especialidades(conexao)
    finally:
        conexao.close()

def consultar_especialidade(codigo_especialidade):
    conexao = criar_conexao()
    try:
        return buscar_especialidade(conexao, codigo_especialidade)
    finally:
        conexao.close()

def cadastrar_especialidade(especialidade):
    conexao = criar_conexao()
    try:
        inserir_especialidade(conexao, especialidade)
        conexao.commit()
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise EspecialidadeDuplicadaError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def alterar_dados(codigo_especialidade, especialidade):
    conexao = criar_conexao()
    try:
        alterar_especialidade(conexao, codigo_especialidade, especialidade)
        resultado = buscar_especialidade(conexao, codigo_especialidade)
        if resultado is None:
            conexao.rollback()
            return None
        conexao.commit()
        return resultado
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise EspecialidadeDuplicadaError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def inativar(codigo_especialidade):
    conexao = criar_conexao()
    try:
        inativar_especialidade(conexao, codigo_especialidade)
        resultado = buscar_especialidade(conexao, codigo_especialidade)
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

def reativar(codigo_especialidade):
    conexao = criar_conexao()
    try:
        reativar_especialidade(conexao, codigo_especialidade)
        resultado = buscar_especialidade(conexao, codigo_especialidade)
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

def excluir(codigo_especialidade):
    conexao = criar_conexao()
    try:
        quantidade = excluir_especialidade(conexao, codigo_especialidade)
        if quantidade == 0:
            conexao.rollback()
            return False
        conexao.commit()
        return True
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            raise EspecialidadeComVinculosError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
