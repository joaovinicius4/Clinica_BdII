from app.repositories.profissionais import (
    alterar_profissional, buscar_profissional, inserir_profissionais, listar_profissionais, inativar_profissional, reativar_profissional, excluir_profissional
)
from app.database.conexao import criar_conexao
from mysql.connector import IntegrityError, errorcode

class ProfissionalDuplicadoError(Exception):
    pass

def consultar_profissionais():
    conexao = criar_conexao()
    try:
        return listar_profissionais(conexao)
    finally:
        conexao.close()

def consultar_profissional(crm, uf_crm):
    conexao = criar_conexao()
    try:
        return buscar_profissional(conexao, crm, uf_crm)
    finally:
        conexao.close()

def cadastrar_profissionais(profissional):
    conexao = criar_conexao()
    try:
        inserir_profissionais(conexao, profissional)
        conexao.commit()
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise ProfissionalDuplicadoError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()  


def alterar_dados(crm, uf_crm, profissional):
    conexao = criar_conexao()
    try:
        alterar_profissional(conexao, crm, uf_crm, profissional)
        resultado = buscar_profissional(conexao, crm, uf_crm)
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

def inativar(crm, uf_crm):
    conexao = criar_conexao()
    try:
        inativar_profissional(conexao, crm, uf_crm)
        profissional = buscar_profissional(conexao, crm, uf_crm)

        if profissional is None:
            conexao.rollback()
            return None

        conexao.commit()
        return profissional
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def reativar(crm, uf_crm):
    conexao = criar_conexao()
    try:
        reativar_profissional(conexao, crm, uf_crm)
        profissional = buscar_profissional(conexao, crm, uf_crm)
        if profissional is None:
            conexao.rollback()
            return None

        conexao.commit()
        return profissional
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

class ProfissionalComVinculosError(Exception):
    pass

def excluir(crm, uf_crm):
    conexao = criar_conexao()
    try:
        quantidade = excluir_profissional(conexao, crm, uf_crm)
        if quantidade == 0:
            conexao.rollback()
            return False
        conexao.commit()
        return True
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            raise ProfissionalComVinculosError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


