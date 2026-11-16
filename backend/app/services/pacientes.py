from mysql.connector import IntegrityError, errorcode
from app.database.conexao import criar_conexao
from app.repositories.pacientes import inserir_paciente, listar_pacientes, buscar_paciente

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
