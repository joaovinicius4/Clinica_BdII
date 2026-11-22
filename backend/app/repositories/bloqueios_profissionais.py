def listar_bloqueios(conexao, crm, uf_crm):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT crm, uf_crm, inicio_bloqueio, fim_bloqueio, motivo
            FROM bloqueios_profissionais
            WHERE crm = %s AND uf_crm = %s
            ORDER BY inicio_bloqueio
            """,
            (crm, uf_crm),
        )
        return cursor.fetchall()
    finally:
        cursor.close()


def buscar_consulta_conflitante(conexao, crm, uf_crm, inicio_bloqueio, fim_bloqueio):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT codigo_agendamento, inicio_consulta, fim_consulta
            FROM agendamentos
            WHERE crm = %s AND uf_crm = %s
              AND situacao IN ('agendado', 'confirmado')
              AND inicio_consulta < %s AND fim_consulta > %s
            ORDER BY inicio_consulta, codigo_agendamento
            LIMIT 1 FOR UPDATE
            """,
            (crm, uf_crm, fim_bloqueio, inicio_bloqueio),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def buscar_bloqueio(conexao, crm, uf_crm, inicio_bloqueio):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT crm, uf_crm, inicio_bloqueio, fim_bloqueio, motivo
            FROM bloqueios_profissionais
            WHERE crm = %s AND uf_crm = %s AND inicio_bloqueio = %s
            """,
            (crm, uf_crm, inicio_bloqueio),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def buscar_sobreposicao_bloqueio(conexao, crm, uf_crm, inicio, fim, inicio_ignorado=None):
    cursor = conexao.cursor(dictionary=True)
    try:
        sql = """
            SELECT inicio_bloqueio, fim_bloqueio
            FROM bloqueios_profissionais
            WHERE crm = %s AND uf_crm = %s
              AND inicio_bloqueio < %s AND fim_bloqueio > %s
        """
        parametros = (crm, uf_crm, fim, inicio)
        if inicio_ignorado is not None:
            sql += " AND inicio_bloqueio <> %s"
            parametros += (inicio_ignorado,)
        sql += " LIMIT 1 FOR UPDATE"
        cursor.execute(sql, parametros)
        return cursor.fetchone()
    finally:
        cursor.close()


def inserir_bloqueio(conexao, crm, uf_crm, bloqueio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO bloqueios_profissionais
                (crm, uf_crm, inicio_bloqueio, fim_bloqueio, motivo)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (crm, uf_crm, bloqueio.inicio_bloqueio, bloqueio.fim_bloqueio, bloqueio.motivo),
        )
    finally:
        cursor.close()


def alterar_bloqueio(conexao, crm, uf_crm, inicio_anterior, bloqueio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            UPDATE bloqueios_profissionais
            SET inicio_bloqueio = %s, fim_bloqueio = %s, motivo = %s
            WHERE crm = %s AND uf_crm = %s AND inicio_bloqueio = %s
            """,
            (bloqueio.inicio_bloqueio, bloqueio.fim_bloqueio, bloqueio.motivo,
             crm, uf_crm, inicio_anterior),
        )
    finally:
        cursor.close()


def excluir_bloqueio(conexao, crm, uf_crm, inicio_bloqueio):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            DELETE FROM bloqueios_profissionais
            WHERE crm = %s AND uf_crm = %s AND inicio_bloqueio = %s
            """,
            (crm, uf_crm, inicio_bloqueio),
        )
        return cursor.rowcount
    finally:
        cursor.close()
