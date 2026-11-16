from mysql.connector import IntegrityError, errorcode
from app.database.conexao import criar_conexao
from app.repositories.pacientes import alterar_paciente, buscar_paciente, inserir_paciente, listar_pacientes, inativar_paciente, reativar_paciente, excluir_paciente
class PacienteDuplicadoError(Exception):
    pass

def consultar_pacientes():
    conexao = criar_conexao()
    try:
        return listar_pacientes(conexao)
    finally:
        conexao.close()

def cadastrar_paciente(paciente):
    conexao = criar_conexao()
    try:
        inserir_paciente(conexao, paciente)
        conexao.commit()
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise PacienteDuplicadoError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
        
def consultar_paciente(cpf):
    conexao = criar_conexao()
    try:
        return buscar_paciente(conexao, cpf)
    finally:
        conexao.close()

def alterar_dados(cpf, paciente):
    conexao = criar_conexao()
    try:
        alterar_paciente(conexao, cpf, paciente)
        resultado = buscar_paciente(conexao, cpf)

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

def inativar(cpf):
    conexao = criar_conexao()
    try:
        inativar_paciente(conexao, cpf)
        paciente = buscar_paciente(conexao, cpf)

        if paciente is None:
            conexao.rollback()
            return None

        conexao.commit()
        return paciente
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def reativar(cpf):
    conexao = criar_conexao()
    try:
        reativar_paciente(conexao, cpf)
        paciente = buscar_paciente(conexao, cpf)
        if paciente is None:
            conexao.rollback()
            return None

        conexao.commit()
        return paciente
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

class PacienteComVinculosError(Exception):
    pass


def excluir(cpf):
    conexao = criar_conexao()
    try:
        quantidade = excluir_paciente(conexao, cpf)
        if quantidade == 0:
            conexao.rollback()
            return False

        conexao.commit()
        return True
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            raise PacienteComVinculosError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()