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

def inserir_profissionais(conexao, profissional):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO profissionais
                (crm, uf_crm, nome_prof, telefone, email, duracao_consulta)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                profissional.crm,
                profissional.uf_crm,
                profissional.nome_prof,
                profissional.telefone,
                profissional.email,
                profissional.duracao_consulta,
            ),
        )
    finally:
        cursor.close()

