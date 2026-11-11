-- Conferência de leitura: não cria, altera ou exclui registros.
USE clinica_agendamento;

-- Confere em qual servidor e banco estamos.
SELECT @@hostname AS servidor, @@port AS porta,
       VERSION() AS versao, DATABASE() AS banco;

-- Esperado: 10 tabelas, todas InnoDB.
SELECT TABLE_NAME AS tabela, ENGINE AS mecanismo
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;

SELECT COUNT(*) AS total_tabelas
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_TYPE = 'BASE TABLE';

-- Esperado: 14 CHECKs, todos com enforced = YES.
SELECT t.TABLE_NAME AS tabela, t.CONSTRAINT_NAME AS restricao,
       c.CHECK_CLAUSE AS regra, t.ENFORCED AS enforced
FROM information_schema.TABLE_CONSTRAINTS t
JOIN information_schema.CHECK_CONSTRAINTS c
    ON c.CONSTRAINT_SCHEMA = t.CONSTRAINT_SCHEMA
   AND c.CONSTRAINT_NAME = t.CONSTRAINT_NAME
WHERE t.CONSTRAINT_SCHEMA = DATABASE()
  AND t.CONSTRAINT_TYPE = 'CHECK'
ORDER BY t.TABLE_NAME, t.CONSTRAINT_NAME;

SELECT COUNT(*) AS total_checks,
       COALESCE(SUM(ENFORCED = 'YES'), 0) AS checks_ativos
FROM information_schema.TABLE_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = DATABASE()
  AND CONSTRAINT_TYPE = 'CHECK';

-- Esperado após o seed: 2 pacientes, 3 agendamentos e 2 históricos.
SELECT
    (SELECT COUNT(*) FROM pacientes) AS pacientes,
    (SELECT COUNT(*) FROM agendamentos) AS agendamentos,
    (SELECT COUNT(*) FROM historico_reagendamentos) AS historicos;
