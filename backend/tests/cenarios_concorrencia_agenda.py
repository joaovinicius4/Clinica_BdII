"""Cenários adicionais: executados somente pelo teste de integração isolado."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event
from unittest.mock import patch


def executar(cursor, servidor, inicio, criar, paciente):
    from app.services import agendamentos as agenda
    from app.services import disponibilidade, bloqueios_profissionais, pacientes, profissionais, consultorios, especialidades
    from app.schemas.bloqueios_profissionais import BloqueioCriacao

    def novo_profissional(crm):
        cursor.execute("INSERT INTO profissionais VALUES (%s,'SP','Profissional fictício','11999999999',NULL,30,1)", (crm,))
        cursor.execute("INSERT INTO profissional_especialidade VALUES (%s,'SP',1)", (crm,))
        for dia in range(1, 8):
            cursor.execute("INSERT INTO disponibilidade VALUES (%s,'SP',%s,'00:00:00','24:00:00')", (crm, dia))
        servidor.commit()

    def contar(sql, parametros):
        servidor.commit()
        cursor.execute(sql, parametros)
        return cursor.fetchone()[0]

    def disputar(objeto_primeiro, funcao_primeiro, objeto_segundo, funcao_segundo, primeiro, segundo):
        gravou, tentativa, liberar = Event(), Event(), Event()
        original_primeiro = getattr(objeto_primeiro, funcao_primeiro)
        original_segundo = getattr(objeto_segundo, funcao_segundo)

        def pausar_antes_commit(*args, **kwargs):
            resultado = original_primeiro(*args, **kwargs)
            gravou.set()
            if not liberar.wait(15):
                raise TimeoutError('Transação de teste não foi liberada')
            return resultado

        def sinalizar_tentativa(*args, **kwargs):
            tentativa.set()
            return original_segundo(*args, **kwargs)

        def executar_acao(funcao):
            try:
                return ('ok', funcao())
            except Exception as erro:
                return ('erro', erro)

        with patch.object(objeto_primeiro, funcao_primeiro, side_effect=pausar_antes_commit), \
             patch.object(objeto_segundo, funcao_segundo, side_effect=sinalizar_tentativa), \
             ThreadPoolExecutor(max_workers=2) as executor:
            primeira = executor.submit(executar_acao, primeiro)
            try:
                assert gravou.wait(10), 'A primeira transação não chegou à gravação'
                segunda = executor.submit(executar_acao, segundo)
                assert tentativa.wait(10), 'A segunda transação não tentou obter o bloqueio'
                assert not segunda.done(), 'A segunda operação não aguardou o bloqueio'
            finally:
                liberar.set()
            return primeira.result(timeout=20), segunda.result(timeout=20)

    # Reserva confirmada antes da remoção: a remoção não pode retirar sua cobertura.
    novo_profissional('C')
    horario = inicio + timedelta(days=35)
    primeira, segunda = disputar(
        agenda, 'inserir_agendamento', disponibilidade, 'bloquear_profissional',
        lambda: agenda.cadastrar_agendamento(criar(paciente, 'C', 1, horario), 'teste'),
        lambda: disponibilidade.excluir('C', 'SP', horario.isoweekday(), '00:00:00'),
    )
    assert primeira[0] == 'ok' and isinstance(segunda[1], disponibilidade.DisponibilidadeComConsultasError), (primeira, segunda)
    assert contar('SELECT COUNT(*) FROM agendamentos WHERE crm=%s AND inicio_consulta=%s', ('C', horario)) == 1
    assert contar('SELECT COUNT(*) FROM disponibilidade WHERE crm=%s AND dia_semana=%s', ('C', horario.isoweekday())) == 1
    print('OK: reserva antes da remoção de disponibilidade')

    # Remoção confirmada antes da reserva: a reserva deve observar a faixa removida.
    novo_profissional('D')
    horario = inicio + timedelta(days=36)
    primeira, segunda = disputar(
        disponibilidade, 'excluir_disponibilidade', agenda, 'bloquear_profissional',
        lambda: disponibilidade.excluir('D', 'SP', horario.isoweekday(), '00:00:00'),
        lambda: agenda.cadastrar_agendamento(criar(paciente, 'D', 1, horario), 'teste'),
    )
    assert primeira[0] == 'ok' and isinstance(segunda[1], agenda.ProfissionalIndisponivelError), (primeira, segunda)
    assert contar('SELECT COUNT(*) FROM agendamentos WHERE crm=%s AND inicio_consulta=%s', ('D', horario)) == 0
    assert contar('SELECT COUNT(*) FROM disponibilidade WHERE crm=%s AND dia_semana=%s', ('D', horario.isoweekday())) == 0
    print('OK: remoção de disponibilidade antes da reserva')

    # Ambas as ordens de disputa entre bloqueio e agendamento.
    for crm, dias, reserva_primeiro in (('E', 37, True), ('F', 38, False)):
        novo_profissional(crm)
        horario = inicio + timedelta(days=dias)
        bloqueio = BloqueioCriacao(inicio_bloqueio=horario, fim_bloqueio=horario + timedelta(hours=1), motivo='Ausência fictícia')
        reserva = lambda: agenda.cadastrar_agendamento(criar(paciente, crm, 1, horario), 'teste')
        bloquear = lambda: bloqueios_profissionais.cadastrar_bloqueio(crm, 'SP', bloqueio)
        if reserva_primeiro:
            primeira, segunda = disputar(agenda, 'inserir_agendamento', bloqueios_profissionais, 'bloquear_profissional', reserva, bloquear)
            assert primeira[0] == 'ok' and isinstance(segunda[1], bloqueios_profissionais.BloqueioComConsultaError), (primeira, segunda)
        else:
            primeira, segunda = disputar(bloqueios_profissionais, 'inserir_bloqueio', agenda, 'bloquear_profissional', bloquear, reserva)
            assert primeira[0] == 'ok' and isinstance(segunda[1], agenda.ProfissionalIndisponivelError), (primeira, segunda)
        assert contar('SELECT COUNT(*) FROM agendamentos WHERE crm=%s AND inicio_consulta=%s', (crm, horario)) == int(reserva_primeiro)
        assert contar('SELECT COUNT(*) FROM bloqueios_profissionais WHERE crm=%s AND inicio_bloqueio=%s', (crm, horario)) == int(not reserva_primeiro)
        print('OK: disputa entre reserva e bloqueio; reserva primeiro:', reserva_primeiro)

    # Inativação de paciente aguardada pela reserva em transação diferente.
    novo_profissional('G')
    horario = inicio + timedelta(days=39)
    primeira, segunda = disputar(
        pacientes, 'inativar_paciente', agenda, 'bloquear_paciente',
        lambda: pacientes.inativar(paciente),
        lambda: agenda.cadastrar_agendamento(criar(paciente, 'G', 1, horario), 'teste'),
    )
    assert primeira[0] == 'ok' and isinstance(segunda[1], agenda.CadastroIndisponivelError), (primeira, segunda)
    assert contar('SELECT COUNT(*) FROM agendamentos WHERE crm=%s AND inicio_consulta=%s', ('G', horario)) == 0
    cursor.execute('UPDATE pacientes SET ativo=1 WHERE cpf_paciente=%s', (paciente,))
    servidor.commit()
    print('OK: inativação de paciente antes da reserva')

    for crm, dias, nome, servico, operacao, trava, desativar, restaurar, valor in (
        ('I', 40, 'profissional', profissionais, 'inativar_profissional', 'bloquear_profissional', lambda: profissionais.inativar('I', 'SP'), 'UPDATE profissionais SET ativo=1 WHERE crm=%s', 'I'),
        ('J', 41, 'consultório', consultorios, 'inativar_consultorio', 'bloquear_consultorio', lambda: consultorios.inativar(1), 'UPDATE consultorios SET ativo=1 WHERE numero_consultorio=%s', 1),
        ('K', 42, 'especialidade', especialidades, 'inativar_especialidade', 'bloquear_especialidade', lambda: especialidades.inativar(1), 'UPDATE especialidades SET ativo=1 WHERE codigo_especialidade=%s', 1),
    ):
        novo_profissional(crm)
        horario = inicio + timedelta(days=dias)
        primeira, segunda = disputar(servico, operacao, agenda, trava, desativar,
                                     lambda: agenda.cadastrar_agendamento(criar(paciente, crm, 1, horario), 'teste'))
        assert primeira[0] == 'ok' and isinstance(segunda[1], agenda.CadastroIndisponivelError), (nome, primeira, segunda)
        assert contar('SELECT COUNT(*) FROM agendamentos WHERE crm=%s AND inicio_consulta=%s', (crm, horario)) == 0
        cursor.execute(restaurar, (valor,))
        servidor.commit()
        print('OK: inativação de', nome, 'antes da reserva')

    # Limites de duração e cobertura contínua através da meia-noite.
    novo_profissional('H')
    horario = (inicio + timedelta(days=45)).replace(hour=23, minute=30)
    consulta = agenda.cadastrar_agendamento(criar(paciente, 'H', 1, horario, 1440), 'teste')
    assert consulta['fim_consulta'] == horario + timedelta(hours=24)
    seguinte = agenda.cadastrar_agendamento(criar(paciente, 'H', 1, consulta['fim_consulta'], 1), 'teste')
    assert seguinte['fim_consulta'] == consulta['fim_consulta'] + timedelta(minutes=1)
    print('OK: duração de 1 minuto e 24 horas, passagem da meia-noite e horários consecutivos')

    from pydantic import ValidationError
    for duracao in (0, 1441):
        try:
            criar(paciente, 'H', 1, horario, duracao)
        except ValidationError:
            pass
        else:
            raise AssertionError(f'Duração fora do limite aceita: {duracao}')
    novo_profissional('L')
    horario = (inicio + timedelta(days=50)).replace(hour=23, minute=30)
    dia_seguinte = (horario + timedelta(days=1)).isoweekday()
    cursor.execute("DELETE FROM disponibilidade WHERE crm='L' AND uf_crm='SP' AND dia_semana=%s", (dia_seguinte,))
    cursor.execute("INSERT INTO disponibilidade VALUES ('L','SP',%s,'00:15:00','24:00:00')", (dia_seguinte,))
    servidor.commit()
    try:
        agenda.cadastrar_agendamento(criar(paciente, 'L', 1, horario, 60), 'teste')
    except agenda.ProfissionalIndisponivelError:
        pass
    else:
        raise AssertionError('Aceitou consulta com lacuna de disponibilidade após meia-noite')
    assert contar('SELECT COUNT(*) FROM agendamentos WHERE crm=%s AND inicio_consulta=%s', ('L', horario)) == 0
    ate_meia_noite = agenda.cadastrar_agendamento(criar(paciente, 'L', 1, horario, 30), 'teste')
    assert ate_meia_noite['fim_consulta'] == horario + timedelta(minutes=30)
    print('OK: duração fora dos limites e lacuna de disponibilidade na passagem da meia-noite')
