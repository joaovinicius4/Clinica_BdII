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

def alterar_paciente(conexao, cpf, paciente):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            """
            UPDATE pacientes
            SET nome_paciente = %s,
                data_nascimento = %s,
                telefone = %s,
                email = %s
            WHERE cpf_paciente = %s
            """,
            (
                paciente.nome_paciente,
                paciente.data_nascimento,
                paciente.telefone,
                paciente.email,
                cpf,
            ),
        )
    finally:
        cursor.close()

def inativar_paciente(conexao, cpf):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE pacientes SET ativo = 0 WHERE cpf_paciente = %s",
            (cpf,),
        )
    finally:
        cursor.close()

def reativar_paciente(conexao, cpf):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "UPDATE pacientes SET ativo = 1 WHERE cpf_paciente = %s",
            (cpf,),
        )
    finally:
        cursor.close()

def excluir_paciente(conexao, cpf):
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "DELETE FROM pacientes WHERE cpf_paciente = %s",
            (cpf,),
        )
        return cursor.rowcount
    finally:
        cursor.close()