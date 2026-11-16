from app.repositories.profissionais import listar_profissionais
from app.database.conexao import criar_conexao

def consultar_profissionais():
    conexao = criar_conexao()
    try:
        return listar_profissionais(conexao)
    finally:
        conexao.close()


