START TRANSACTION;

SELECT situacao AS antes
FROM agendamentos
WHERE codigo_agendamento = 1;

UPDATE agendamentos
SET situacao = 'agendado'
WHERE codigo_agendamento = 1;

SELECT situacao AS durante
FROM agendamentos
WHERE codigo_agendamento = 1;

ROLLBACK;

SELECT situacao AS depois
FROM agendamentos
WHERE codigo_agendamento = 1;