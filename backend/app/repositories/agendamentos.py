def inserir_agendamento(conexao, agendamento, fim_consulta, login_criador):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO agendamentos
                (cpf_paciente, crm, uf_crm, codigo_especialidade,
                 numero_consultorio, inicio_consulta, fim_consulta, login_criador)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                agendamento.cpf_paciente,
                agendamento.crm,
                agendamento.uf_crm,
                agendamento.codigo_especialidade,
                agendamento.numero_consultorio,
                agendamento.inicio_consulta,
                fim_consulta,
                login_criador,
            ),
        )
        return cursor.lastrowid
    finally:
        cursor.close()

def listar_agendamentos(conexao):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT codigo_agendamento, cpf_paciente, crm, uf_crm,
                   codigo_especialidade, numero_consultorio, inicio_consulta,
                   fim_consulta, situacao, login_criador
            FROM agendamentos
            ORDER BY inicio_consulta, codigo_agendamento
            """
        )
        return cursor.fetchall()
    finally:
        cursor.close()

def buscar_agendamento(conexao, codigo_agendamento):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT codigo_agendamento, cpf_paciente, crm, uf_crm,
                   codigo_especialidade, numero_consultorio, inicio_consulta,
                   fim_consulta, situacao, login_criador
            FROM agendamentos
            WHERE codigo_agendamento = %s
            """,
            (codigo_agendamento,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()


def _buscar_com_bloqueio(conexao, sql, parametros):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(sql, parametros)
        return cursor.fetchone()
    finally:
        cursor.close()

def bloquear_paciente(conexao, cpf):
    return _buscar_com_bloqueio(
        conexao, "SELECT cpf_paciente, ativo FROM pacientes WHERE cpf_paciente = %s FOR UPDATE", (cpf,)
    )

def bloquear_consultorio(conexao, numero):
    return _buscar_com_bloqueio(
        conexao, "SELECT numero_consultorio, ativo FROM consultorios WHERE numero_consultorio = %s FOR UPDATE", (numero,)
    )

def bloquear_especialidade(conexao, codigo):
    return _buscar_com_bloqueio(
        conexao, "SELECT codigo_especialidade, ativo FROM especialidades WHERE codigo_especialidade = %s FOR UPDATE", (codigo,)
    )

def bloquear_vinculo(conexao, crm, uf_crm, codigo):
    return _buscar_com_bloqueio(
        conexao,
        "SELECT crm FROM profissional_especialidade WHERE crm = %s AND uf_crm = %s AND codigo_especialidade = %s FOR UPDATE",
        (crm, uf_crm, codigo),
    )

def buscar_conflito(conexao, agendamento, fim_consulta):
    return _buscar_com_bloqueio(
        conexao,
        """
        SELECT codigo_agendamento, cpf_paciente, crm, uf_crm, numero_consultorio
        FROM agendamentos
        WHERE situacao <> 'cancelado'
          AND inicio_consulta < %s AND fim_consulta > %s
          AND (cpf_paciente = %s OR (crm = %s AND uf_crm = %s)
               OR numero_consultorio = %s)
        ORDER BY codigo_agendamento
        LIMIT 1 FOR UPDATE
        """,
        (fim_consulta, agendamento.inicio_consulta, agendamento.cpf_paciente,
         agendamento.crm, agendamento.uf_crm, agendamento.numero_consultorio),
    )