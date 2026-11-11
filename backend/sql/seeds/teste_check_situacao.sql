START TRANSACTION;

UPDATE agendamentos
SET situacao = 'reagendado'
WHERE codigo_agendamento = 1;