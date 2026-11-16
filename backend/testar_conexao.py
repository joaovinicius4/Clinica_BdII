from backend.app.database.conexao import criar_conexao

conexao = criar_conexao()
try:
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT DATABASE(), @@port, VERSION()")
        banco, porta, versao = cursor.fetchone()

        print(f"Banco conectado: {banco}")
        print(f"Porta: {porta}")
        print(f"Versão do MySQL: {versao}")
    finally:
        cursor.close()
finally:
    conexao.close()
    