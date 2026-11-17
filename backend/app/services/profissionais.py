from app.repositories.profissionais import (
    alterar_profissional, buscar_profissional, inserir_profissionais, listar_profissionais,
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



