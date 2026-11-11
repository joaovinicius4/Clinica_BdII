SELECT * FROM consultorios
WHERE numero_consultorio = 99;

INSERT INTO consultorios (numero_consultorio, descricao, ativo)
VALUES (99, 'Consultório de teste', 1);

SELECT * FROM consultorios
WHERE numero_consultorio = 99;

DELETE FROM consultorios
WHERE numero_consultorio = 99;

COMMIT;

SELECT * FROM consultorios
WHERE numero_consultorio = 99;



