"""Integração isolada: exige MySQL temporário próprio, sem alterar bases existentes."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import os
from pathlib import Path
import sys
from threading import Barrier
from uuid import uuid4

import mysql.connector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

HOST, PORT = "127.0.0.1", 13327
DATA_DIR = (Path(__file__).resolve().parents[2] / "tmp" / "mysql-agenda-validacao").resolve()
SCHEMA = "bdii_test_agenda_" + uuid4().hex[:12]


def main():
    servidor = mysql.connector.connect(host=HOST, port=PORT, user="root", password="")
    cursor = servidor.cursor()
    cursor.execute("SELECT @@port, @@datadir")
    porta, diretorio = cursor.fetchone()
    if porta != PORT or Path(diretorio).resolve() != DATA_DIR:
        raise RuntimeError("Servidor não corresponde à instância exclusiva de testes.")
    print(f"Servidor confirmado: {HOST}:{porta}; dados: {diretorio}; banco novo: {SCHEMA}")
    cursor.execute(f"CREATE DATABASE `{SCHEMA}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci")
    cursor.execute(f"USE `{SCHEMA}`")
    migration = Path(__file__).resolve().parents[1] / "sql/migrations/001_estrutura_inicial.sql"
    cursor.execute(migration.read_text(encoding="utf-8"))
    while cursor.nextset():
        pass
    comandos = [
        "INSERT INTO pacientes VALUES ('12345678909','Paciente Teste A','1990-01-01','11999999999',NULL,1),('98765432100','Paciente Teste B','1990-01-01','11999999999',NULL,1)",
        "INSERT INTO profissionais VALUES ('A','SP','Profissional A','11999999999',NULL,30,1),('B','SP','Profissional B','11999999999',NULL,30,1)",
        "INSERT INTO especialidades VALUES (1,'Especialidade teste',1)",
        "INSERT INTO profissional_especialidade VALUES ('A','SP',1),('B','SP',1)",
        "INSERT INTO consultorios VALUES (1,'Sala A',1),(2,'Sala B',1)",
        "INSERT INTO usuarios VALUES ('teste','!sem_login!',1,'Operador teste')",
    ]
    for comando in comandos:
        cursor.execute(comando)
    for crm in ("A", "B"):
        for dia in range(1, 8):
            cursor.execute("INSERT INTO disponibilidade VALUES (%s,'SP',%s,'00:00:00','24:00:00')", (crm, dia))
    servidor.commit()
    os.environ.update(BDII_DB_HOST=HOST, BDII_DB_PORT=str(PORT), BDII_DB_USER="root", BDII_DB_PASSWORD="", BDII_DB_NAME=SCHEMA)
    from app.schemas.agendamentos import AgendamentoCriacao
    from app.services.agendamentos import cadastrar_agendamento, ConflitoAgendamentoError, HorarioInvalidoError, ProfissionalIndisponivelError, CadastroIndisponivelError, VinculoInexistenteError

    inicio = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0) + timedelta(days=40)
    def criar(cpf, crm, sala, horario, duracao=None):
        return AgendamentoCriacao(cpf_paciente=cpf, crm=crm, uf_crm="SP", codigo_especialidade=1, numero_consultorio=sala, inicio_consulta=horario, duracao_minutos=duracao)
    a, b = "12345678909", "98765432100"
    primeiro = cadastrar_agendamento(criar(a, "A", 1, inicio), "teste")
    assert primeiro["fim_consulta"] == inicio + timedelta(minutes=30)
    longo = cadastrar_agendamento(criar(a, "A", 1, inicio + timedelta(minutes=30), 420), "teste")
    assert longo["fim_consulta"] == inicio + timedelta(minutes=450)
    print("OK: duração padrão, duração personalizada e horários consecutivos")

    for campo, segundo in [("paciente", criar(a, "B", 2, inicio)), ("profissional", criar(b, "A", 2, inicio)), ("consultório", criar(b, "B", 1, inicio))]:
        try:
            cadastrar_agendamento(segundo, "teste")
        except ConflitoAgendamentoError:
            print("OK: conflito de", campo)
        else:
            raise AssertionError("Conflito não detectado: " + campo)
    cursor.execute("UPDATE agendamentos SET situacao='cancelado' WHERE codigo_agendamento=%s", (primeiro["codigo_agendamento"],))
    servidor.commit()
    cadastrar_agendamento(criar(a, "A", 1, inicio), "teste")
    print("OK: horário cancelado pode ser reutilizado")
    try:
        cadastrar_agendamento(criar(a, "A", 1, datetime(2020, 1, 1)), "teste")
    except HorarioInvalidoError:
        print("OK: data passada rejeitada")
    else:
        raise AssertionError("Data passada aceita")
    cursor.execute("UPDATE pacientes SET ativo=0 WHERE cpf_paciente=%s", (a,))
    servidor.commit()
    try:
        cadastrar_agendamento(criar(a, "A", 1, inicio + timedelta(days=1)), "teste")
    except CadastroIndisponivelError:
        print("OK: paciente inativo rejeitado")
    else:
        raise AssertionError("Paciente inativo aceito")
    cursor.execute("UPDATE pacientes SET ativo=1 WHERE cpf_paciente=%s", (a,))
    for tabela, chave, valor, nome in [("profissionais", "crm", "A", "profissional"), ("consultorios", "numero_consultorio", 1, "consultório"), ("especialidades", "codigo_especialidade", 1, "especialidade")]:
        cursor.execute(f"UPDATE {tabela} SET ativo=0 WHERE {chave}=%s", (valor,))
        servidor.commit()
        try:
            cadastrar_agendamento(criar(a, "A", 1, inicio + timedelta(days=1)), "teste")
        except CadastroIndisponivelError:
            print("OK:", nome, "inativo rejeitado")
        else:
            raise AssertionError(nome + " inativo aceito")
        cursor.execute(f"UPDATE {tabela} SET ativo=1 WHERE {chave}=%s", (valor,))
        servidor.commit()
    cursor.execute("INSERT INTO especialidades VALUES (2,'Sem vínculo',1)")
    servidor.commit()
    sem_vinculo = criar(a, "A", 1, inicio + timedelta(days=1)).model_copy(update={"codigo_especialidade": 2})
    try:
        cadastrar_agendamento(sem_vinculo, "teste")
    except VinculoInexistenteError:
        print("OK: especialidade sem vínculo rejeitada")
    else:
        raise AssertionError("Especialidade sem vínculo aceita")
    dia_sem_faixa = (inicio + timedelta(days=1)).isoweekday()
    cursor.execute("DELETE FROM disponibilidade WHERE crm='A' AND uf_crm='SP' AND dia_semana=%s", (dia_sem_faixa,))
    servidor.commit()
    try:
        cadastrar_agendamento(criar(a, "A", 1, inicio + timedelta(days=1)), "teste")
    except ProfissionalIndisponivelError:
        print("OK: ausência de disponibilidade rejeitada")
    else:
        raise AssertionError("Consulta sem disponibilidade aceita")
    cursor.execute("INSERT INTO disponibilidade VALUES ('A','SP',%s,'00:00:00','24:00:00')", (dia_sem_faixa,))
    servidor.commit()
    horario_falha = inicio + timedelta(days=7)
    try:
        cadastrar_agendamento(criar(a, "A", 1, horario_falha), "usuario_inexistente")
    except mysql.connector.IntegrityError:
        servidor.commit()
        cursor.execute("SELECT COUNT(*) FROM agendamentos WHERE inicio_consulta=%s", (horario_falha,))
        assert cursor.fetchone()[0] == 0
        print("OK: falha na gravação não deixa agendamento parcial")
    else:
        raise AssertionError("Usuário inexistente aceito")
    bloqueio_inicio = inicio + timedelta(days=2)
    cursor.execute("INSERT INTO bloqueios_profissionais VALUES ('A','SP',%s,%s,'Teste')", (bloqueio_inicio, bloqueio_inicio + timedelta(hours=1)))
    servidor.commit()
    try:
        cadastrar_agendamento(criar(a, "A", 1, bloqueio_inicio), "teste")
    except ProfissionalIndisponivelError:
        print("OK: bloqueio excepcional respeitado")
    else:
        raise AssertionError("Bloqueio ignorado")

    casos = [
        ("paciente", (a, "A", 1), (a, "B", 2)),
        ("profissional", (a, "A", 1), (b, "A", 2)),
        ("consultório", (a, "A", 1), (b, "B", 1)),
    ]
    for indice, (campo, x, y) in enumerate(casos):
        horario = inicio + timedelta(days=3 + indice)
        barreira = Barrier(2, timeout=15)
        def executar(dados):
            barreira.wait()
            try:
                cadastrar_agendamento(criar(*dados, horario), "teste")
                return "criado"
            except ConflitoAgendamentoError:
                return "conflito"
        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = list(executor.map(executar, (x, y)))
        assert sorted(resultados) == ["conflito", "criado"], (campo, resultados)
        # Fecha a leitura anterior para observar os commits das outras conexões.
        servidor.commit()
        cursor.execute("SELECT COUNT(*) FROM agendamentos WHERE inicio_consulta=%s", (horario,))
        assert cursor.fetchone()[0] == 1
        print("OK: reservas simultâneas —", campo)
    cursor.close()
    servidor.close()
    print("PASSOU; banco de testes preservado:", SCHEMA)


if __name__ == "__main__":
    main()
