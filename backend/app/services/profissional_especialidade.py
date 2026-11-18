from mysql.connector import IntegrityError, errorcode
from app.database.conexao import criar_conexao
from app.repositories.especialidades import buscar_especialidade
from app.repositories.profissionais import buscar_profissional
from app.repositories.profissional_especialidade import (excluir_vinculo, inserir_vinculo, listar_especialidades_do_profissional)

class ProfissionalNaoEncontradoError(Exception):
    pass
class EspecialidadeNaoEncontradaError(Exception):
    pass
class ReferenciaInexistenteError(Exception):
    pass
class VinculoDuplicadoError(Exception):
    pass
class VinculoComAgendamentosError(Exception):
    pass

def consultar_especialidades_do_profissional(crm, uf_crm):
    conexao = criar_conexao()
    try:
        if buscar_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        return listar_especialidades_do_profissional(conexao, crm, uf_crm)
    finally:
        conexao.close()

def criar_vinculo(crm, uf_crm, codigo_especialidade):
    conexao = criar_conexao()
    try:
        if buscar_profissional(conexao, crm, uf_crm) is None:
            raise ProfissionalNaoEncontradoError()
        if buscar_especialidade(conexao, codigo_especialidade) is None:
            raise EspecialidadeNaoEncontradaError()
        inserir_vinculo(conexao, crm, uf_crm, codigo_especialidade)
        conexao.commit()
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise VinculoDuplicadoError() from erro
        if erro.errno == errorcode.ER_NO_REFERENCED_ROW_2:
            raise ReferenciaInexistenteError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def remover_vinculo(crm, uf_crm, codigo_especialidade):
    conexao = criar_conexao()
    try:
        quantidade = excluir_vinculo(conexao, crm, uf_crm, codigo_especialidade)
        if quantidade == 0:
            conexao.rollback()
            return False
        conexao.commit()
        return True
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_ROW_IS_REFERENCED_2:
            raise VinculoComAgendamentosError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()