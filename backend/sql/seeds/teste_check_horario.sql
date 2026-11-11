START TRANSACTION;

UPDATE agendamentos
SET fim_consulta = '2026-11-09 07:00:00'
WHERE codigo_agendamento = 1;

ROLLBACK;

SELECT inicio_consulta, fim_consulta
FROM agendamentos
WHERE codigo_agendamento = 1;