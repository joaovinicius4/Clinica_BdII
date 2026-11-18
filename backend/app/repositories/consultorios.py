def listar_consultorios(conexao):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute("SELECT numero_consultorio, descricao, ativo FROM consultorios")
        return cursor.fetchall()
    finally:
        cursor.close()

def buscar_consultorio(conexao, numero_consultorio):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT numero_consultorio, descricao, ativo FROM consultorios WHERE numero_consultorio = %s",
            (numero_consultorio,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()

def inserir_consultorio(conexao, consultorio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO consultorios (numero_consultorio, descricao) VALUES (%s, %s)",
            (consultorio.numero_consultorio, consultorio.descricao),
        )
    finally:
        cursor.close()

def alterar_consultorio(conexao, numero_consultorio, consultorio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE consultorios SET descricao = %s WHERE numero_consultorio = %s",
            (consultorio.descricao, numero_consultorio),
        )
    finally:
        cursor.close()

def inativar_consultorio(conexao, numero_consultorio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE consultorios SET ativo = 0 WHERE numero_consultorio = %s",
            (numero_consultorio,),
        )
    finally:
        cursor.close()

def reativar_consultorio(conexao, numero_consultorio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE consultorios SET ativo = 1 WHERE numero_consultorio = %s",
            (numero_consultorio,),
        )
    finally:
        cursor.close()

def excluir_consultorio(conexao, numero_consultorio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "DELETE FROM consultorios WHERE numero_consultorio = %s",
            (numero_consultorio,),
        )
        return cursor.rowcount
    finally:
        cursor.close()