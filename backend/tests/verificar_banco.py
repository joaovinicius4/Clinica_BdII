"""Integração com mysql CLI. Cria schema novo bdii_test_*; nunca limpa banco existente."""
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
schema = os.environ.get('BDII_TEST_DATABASE', '')
if not re.fullmatch(r'bdii_test_[a-z0-9_]+', schema):
    sys.exit('Defina BDII_TEST_DATABASE com prefixo bdii_test_. Nenhum SQL executado.')
command = [os.environ.get('MYSQL_CLI', 'mysql'), '--no-defaults', '--protocol=TCP',
           '--host=' + os.environ.get('BDII_TEST_HOST', '127.0.0.1'),
           '--port=' + os.environ.get('BDII_TEST_PORT', '13316'),
           '--user=' + os.environ.get('BDII_TEST_USER', 'root'),
           '--default-character-set=utf8mb4', '--batch', '--skip-column-names']
# mysql CLI aceita MYSQL_PWD no ambiente; nunca registrar seu conteúdo.
def run(sql, expected=None, database=True):
    result = subprocess.run(command + (['--database=' + schema] if database else []),
                            input=sql, text=True, encoding='utf-8', capture_output=True)
    if expected:
        assert result.returncode and f'ERROR {expected} ' in result.stderr, result.stderr
    else:
        assert result.returncode == 0, result.stderr
    return result.stdout.strip()

print('Destino exclusivo:', command[3:6], schema)
assert run('SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name = ' + repr(schema), database=False) == '0', 'Schema existente: teste recusado.'
run(f'CREATE DATABASE `{schema}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;', database=False)
for file in ['migrations/001_estrutura_inicial.sql', 'seeds/001_demonstracao.sql']:
    run((ROOT / 'backend/sql' / file).read_text(encoding='utf-8'))
assert run('SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()') == '10'
assert run("SELECT COUNT(*) FROM information_schema.table_constraints WHERE constraint_schema=DATABASE() AND constraint_type='CHECK' AND enforced='YES'") == '14'
tests = []
for table in ['pacientes', 'profissionais', 'especialidades', 'consultorios', 'usuarios']:
    tests.append((table + ': ativo inválido', f'UPDATE {table} SET ativo=2 LIMIT 1', 3819))
tests += [
 ('duração zero', 'UPDATE profissionais SET duracao_consulta=0 LIMIT 1', 3819),
 ('dia inválido', 'UPDATE disponibilidade SET dia_semana=8 LIMIT 1', 3819),
 ('hora negativa', "UPDATE disponibilidade SET hora_inicio='-01:00:00' LIMIT 1", 3819),
 ('hora além do dia', "UPDATE disponibilidade SET hora_fim='25:00:00' LIMIT 1", 3819),
 ('faixa vazia', 'UPDATE disponibilidade SET hora_fim=hora_inicio LIMIT 1', 3819),
 ('bloqueio invertido', 'UPDATE bloqueios_profissionais SET fim_bloqueio=inicio_bloqueio LIMIT 1', 3819),
 ('consulta vazia', 'UPDATE agendamentos SET fim_consulta=inicio_consulta WHERE codigo_agendamento=1', 3819),
 ('situação inválida', "UPDATE agendamentos SET situacao='invalido' WHERE codigo_agendamento=1", 3819),
 ('histórico anterior inválido', 'UPDATE historico_reagendamentos SET fim_anterior=inicio_anterior WHERE codigo_historico=1', 3819),
 ('histórico novo inválido', 'UPDATE historico_reagendamentos SET fim_novo=inicio_novo WHERE codigo_historico=1', 3819),
 ('histórico sem mudança', 'UPDATE historico_reagendamentos SET inicio_novo=inicio_anterior, fim_novo=fim_anterior WHERE codigo_historico=1', 3819),
 ('paciente inexistente', "UPDATE agendamentos SET cpf_paciente='99999999999' WHERE codigo_agendamento=1", 1452),
 ('especialidade sem vínculo', 'UPDATE agendamentos SET codigo_especialidade=2 WHERE codigo_agendamento=1', 1452),
 ('sala inexistente', 'UPDATE agendamentos SET numero_consultorio=99 WHERE codigo_agendamento=1', 1452),
 ('operador inexistente', "UPDATE historico_reagendamentos SET login_operador='inexistente' WHERE codigo_historico=1", 1452),
 ('exclusão com vínculo', "DELETE FROM pacientes WHERE cpf_paciente='00000000001'", 1451),
 ('PK duplicada', "INSERT INTO consultorios VALUES (1, 'Duplicado', 1)", 1062),
 ('nome único', "INSERT INTO especialidades VALUES (3, 'Clínica geral demonstrativa', 1)", 1062),
]
for label, sql, error in tests:
    run('START TRANSACTION; ' + sql + '; ROLLBACK;', expected=error)
    print('OK:', label)
assert run('SELECT COUNT(*) FROM historico_reagendamentos WHERE codigo_agendamento=1') == '2'
print('OK: múltiplos históricos por consulta')
# A falha na segunda escrita encerra a conexão sem COMMIT: InnoDB desfaz a primeira.
before = run('SELECT inicio_consulta FROM agendamentos WHERE codigo_agendamento=1')
run("START TRANSACTION; UPDATE agendamentos SET inicio_consulta='2026-11-09 07:30:00' WHERE codigo_agendamento=1; INSERT INTO historico_reagendamentos VALUES (99,1,'2026-11-09 08:00:00','2026-11-09 08:30:00','2026-11-09 07:30:00','2026-11-09 08:30:00','2026-11-05 10:00:00','inexistente'); COMMIT;", expected=1452)
assert run('SELECT inicio_consulta FROM agendamentos WHERE codigo_agendamento=1') == before
assert run('SELECT COUNT(*) FROM historico_reagendamentos WHERE codigo_historico=99') == '0'
print('OK: rollback da alteração quando histórico falha (transação SQL)')
run((ROOT / 'backend/sql/exemplos.sql').read_text(encoding='utf-8'))
assert run('SELECT COUNT(*) FROM consultorios WHERE numero_consultorio=99') == '0'
print('OK: exemplos JOIN e CRUD com rollback')
print('PASSOU. Schema preservado para inspeção:', schema)
