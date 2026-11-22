def listar_consultas_futuras(conexao, crm, uf_crm, agora):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT codigo_agendamento, inicio_consulta, fim_consulta
            FROM agendamentos
            WHERE crm = %s AND uf_crm = %s
              AND situacao IN ('agendado', 'confirmado')
              AND fim_consulta > %s
            ORDER BY inicio_consulta, codigo_agendamento
            FOR UPDATE
            """,
            (crm, uf_crm, agora),
        )
        return cursor.fetchall()
    finally:
        cursor.close()


def listar_disponibilidades(conexao, crm, uf_crm):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                crm,
                uf_crm,
                dia_semana,
                TIME_FORMAT(hora_inicio, '%H:%i:%S') AS hora_inicio,
                TIME_FORMAT(hora_fim, '%H:%i:%S') AS hora_fim
            FROM disponibilidade
            WHERE crm = %s AND uf_crm = %s
            ORDER BY dia_semana, hora_inicio
            """,
            (crm, uf_crm)
        )
        return cursor.fetchall()
    finally:
        cursor.close()

def buscar_sobreposicao(
    conexao, crm, uf_crm, disponibilidade, faixa_ignorada=None
):
    cursor = conexao.cursor(dictionary=True)
    try:
        sql = """
            SELECT dia_semana,
                TIME_FORMAT(hora_inicio, '%H:%i:%S') AS hora_inicio,
                TIME_FORMAT(hora_fim, '%H:%i:%S') AS hora_fim
            FROM disponibilidade
            WHERE crm = %s AND uf_crm = %s AND dia_semana = %s
              AND hora_inicio < %s AND hora_fim > %s
        """
        parametros = (
            crm, uf_crm, disponibilidade.dia_semana,
            disponibilidade.hora_fim, disponibilidade.hora_inicio,
        )
        if faixa_ignorada is not None:
            sql += " AND NOT (dia_semana = %s AND hora_inicio = %s)"
            parametros += faixa_ignorada
        # Leitura corrente depois de adquirir o bloqueio do profissional.
        sql += " LIMIT 1 FOR UPDATE"
        cursor.execute(sql, parametros)
        return cursor.fetchone()
    finally:
        cursor.close()


def inserir_disponibilidade(conexao, crm, uf_crm, disponibilidade):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO disponibilidade
                (crm, uf_crm, dia_semana, hora_inicio, hora_fim)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (crm, uf_crm, disponibilidade.dia_semana, disponibilidade.hora_inicio, disponibilidade.hora_fim)
        )    
    finally:
        cursor.close()

def buscar_disponibilidade(conexao, crm, uf_crm, dia_semana, hora_inicio):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT crm, uf_crm, dia_semana,
                TIME_FORMAT(hora_inicio, '%H:%i:%S') AS hora_inicio,
                TIME_FORMAT(hora_fim, '%H:%i:%S') AS hora_fim
            FROM disponibilidade
            WHERE crm = %s AND uf_crm = %s
              AND dia_semana = %s AND hora_inicio = %s
            """,
            (crm, uf_crm, dia_semana, hora_inicio),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def alterar_disponibilidade(
    conexao, crm, uf_crm, dia_semana, hora_inicio, disponibilidade
):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            UPDATE disponibilidade
            SET dia_semana = %s, hora_inicio = %s, hora_fim = %s
            WHERE crm = %s AND uf_crm = %s
              AND dia_semana = %s AND hora_inicio = %s
            """,
            (
                disponibilidade.dia_semana,
                disponibilidade.hora_inicio,
                disponibilidade.hora_fim,
                crm, uf_crm, dia_semana, hora_inicio,
            ),
        )
    finally:
        cursor.close()


def excluir_disponibilidade(
    conexao, crm, uf_crm, dia_semana, hora_inicio
):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            DELETE FROM disponibilidade
            WHERE crm = %s
              AND uf_crm = %s
              AND dia_semana = %s
              AND hora_inicio = %s
            """,
            (crm, uf_crm, dia_semana, hora_inicio),
        )
        return cursor.rowcount
    finally:
        cursor.close()
