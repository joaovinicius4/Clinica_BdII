def bloquear_profissional(conexao, crm, uf_crm):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT crm, uf_crm, ativo FROM profissionais "
            "WHERE crm = %s AND uf_crm = %s FOR UPDATE",
            (crm, uf_crm),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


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

def buscar_profissional(conexao, crm, uf_crm):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT * FROM profissionais WHERE crm = %s AND uf_crm = %s",
            (crm, uf_crm),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def alterar_profissional(conexao, crm, uf_crm, profissional):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            UPDATE profissionais
            SET nome_prof = %s,
                telefone = %s,
                email = %s,
                duracao_consulta = %s
            WHERE crm = %s AND uf_crm = %s
            """,
            (
                profissional.nome_prof,
                profissional.telefone,
                profissional.email,
                profissional.duracao_consulta,
                crm,
                uf_crm,
            ),
        )
    finally:
        cursor.close()


def inativar_profissional(conexao, crm, uf_crm):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE profissionais SET ativo = 0 WHERE crm = %s AND uf_crm = %s",
            (crm, uf_crm),
        )
    finally:
        cursor.close()


def reativar_profissional(conexao, crm, uf_crm):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE profissionais SET ativo = 1 WHERE crm = %s AND uf_crm = %s",
            (crm, uf_crm),
        )
    finally:
        cursor.close()


def excluir_profissional(conexao, crm, uf_crm):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "DELETE FROM profissionais WHERE crm = %s AND uf_crm = %s",
            (crm, uf_crm),
        )
        return cursor.rowcount
    finally:
        cursor.close()

