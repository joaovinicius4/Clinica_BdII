UPDATE consultorios
SET ativo = 2
WHERE numero_consultorio = 1;

SELECT numero_consultorio, ativo
FROM consultorios
WHERE numero_consultorio = 1;

-- valida check