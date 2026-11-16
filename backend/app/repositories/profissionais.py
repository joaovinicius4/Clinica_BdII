def listar_profissionais(conexao):
    cursor = conexao.cursor(dictionary = True)
    try:
        cursor.execute(
            """
                SELECT * FROM  profissionais;
            """
        )
        return cursor.fetchall()
    finally:
        cursor.close()
