def listar_especialidades(conexao):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT codigo_especialidade, nome_especialidade, ativo FROM especialidades"
        )
        return cursor.fetchall()
    finally:
        cursor.close()

def buscar_especialidade(conexao, codigo_especialidade):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT codigo_especialidade, nome_especialidade, ativo
            FROM especialidades
            WHERE codigo_especialidade = %s
            """,
            (codigo_especialidade,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()

def inserir_especialidade(conexao, especialidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO especialidades (codigo_especialidade, nome_especialidade)
            VALUES (%s, %s)
            """,
            (especialidade.codigo_especialidade, especialidade.nome_especialidade),
        )
    finally:
        cursor.close()

def alterar_especialidade(conexao, codigo_especialidade, especialidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            UPDATE especialidades SET nome_especialidade = %s
            WHERE codigo_especialidade = %s
            """,
            (especialidade.nome_especialidade, codigo_especialidade),
        )
    finally:
        cursor.close()

def inativar_especialidade(conexao, codigo_especialidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE especialidades SET ativo = 0 WHERE codigo_especialidade = %s",
            (codigo_especialidade,),
        )
    finally:
        cursor.close()

def reativar_especialidade(conexao, codigo_especialidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE especialidades SET ativo = 1 WHERE codigo_especialidade = %s",
            (codigo_especialidade,),
        )
    finally:
        cursor.close()

def excluir_especialidade(conexao, codigo_especialidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "DELETE FROM especialidades WHERE codigo_especialidade = %s",
            (codigo_especialidade,),
        )
        return cursor.rowcount
    finally:
        cursor.close()