def listar_usuarios(conexao):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute("SELECT login, nome_usuario, ativo FROM usuarios ORDER BY login")
        return cursor.fetchall()
    finally:
        cursor.close()


def bloquear_usuarios(conexao):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute("SELECT login, ativo, senha_hash FROM usuarios ORDER BY login FOR UPDATE")
        return cursor.fetchall()
    finally:
        cursor.close()


def bloquear_credenciais_usuarios(conexao):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute("SELECT login, senha_hash FROM usuarios ORDER BY login FOR UPDATE")
        return cursor.fetchall()
    finally:
        cursor.close()


def buscar_usuario(conexao, login):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT login, nome_usuario, ativo FROM usuarios WHERE login = %s",
            (login,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def buscar_usuario_para_autenticacao(conexao, login):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT login, nome_usuario, senha_hash, ativo FROM usuarios WHERE login = %s",
            (login,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def bloquear_usuario_para_autenticacao(conexao, login):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT login, nome_usuario, senha_hash, ativo FROM usuarios WHERE login = %s FOR UPDATE",
            (login,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def inserir_usuario(conexao, login, nome_usuario, senha_hash):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (login, nome_usuario, senha_hash) VALUES (%s, %s, %s)",
            (login, nome_usuario, senha_hash),
        )
    finally:
        cursor.close()


def alterar_nome_usuario(conexao, login, nome_usuario):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE usuarios SET nome_usuario = %s WHERE login = %s",
            (nome_usuario, login),
        )
    finally:
        cursor.close()


def alterar_senha_usuario(conexao, login, senha_hash):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE usuarios SET senha_hash = %s WHERE login = %s",
            (senha_hash, login),
        )
    finally:
        cursor.close()


def alterar_situacao_usuario(conexao, login, ativo):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE usuarios SET ativo = %s WHERE login = %s",
            (ativo, login),
        )
    finally:
        cursor.close()
