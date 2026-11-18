def listar_especialidades_do_profissional(conexao, crm, uf_crm):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT p.nome_prof, e.codigo_especialidade, e.nome_especialidade, e.ativo
            FROM profissional_especialidade AS pe
            JOIN especialidades AS e
                ON e.codigo_especialidade = pe.codigo_especialidade
            JOIN profissionais AS p
                ON pe.crm = p.crm and pe.uf_crm = p.uf_crm
            WHERE pe.crm = %s AND pe.uf_crm = %s
            ORDER BY e.nome_especialidade
            """,
            (crm, uf_crm),
        )
        return cursor.fetchall()
    finally:
        cursor.close()

def inserir_vinculo(conexao, crm, uf_crm, codigo_especialidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO profissional_especialidade (crm, uf_crm, codigo_especialidade)
            VALUES (%s, %s, %s)
            """,
            (crm, uf_crm, codigo_especialidade),
        )
    finally:
        cursor.close()

def excluir_vinculo(conexao, crm, uf_crm, codigo_especialidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            DELETE FROM profissional_especialidade
            WHERE crm = %s AND uf_crm = %s AND codigo_especialidade = %s
            """,
            (crm, uf_crm, codigo_especialidade),
        )
        return cursor.rowcount
    finally:
        cursor.close()