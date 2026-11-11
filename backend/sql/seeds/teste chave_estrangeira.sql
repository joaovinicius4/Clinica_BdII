SELECT codigo_agendamento, numero_consultorio
FROM agendamentos
WHERE numero_consultorio = 1;

START TRANSACTION;

DELETE FROM consultorios
WHERE numero_consultorio = 1;

-- nao pode.