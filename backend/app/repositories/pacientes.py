def listar_pacientes(conexao):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT cpf_paciente, nome_paciente, data_nascimento,
                   telefone, email, ativo
            FROM pacientes
            """
        )
        return cursor.fetchall()
    finally:
        cursor.close()

def inserir_paciente(conexao, paciente):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO pacientes
                (cpf_paciente, nome_paciente, data_nascimento, telefone, email)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                paciente.cpf_paciente,
                paciente.nome_paciente,
                paciente.data_nascimento,
                paciente.telefone,
                paciente.email,
            ),
        )
    finally:
        cursor.close()

def buscar_paciente(conexao, cpf):
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT *
            FROM pacientes
            WHERE cpf_paciente = %s
            """,
            (cpf,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()