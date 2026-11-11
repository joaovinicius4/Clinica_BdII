USE clinica_agendamento;

SELECT
    TABLE_NAME AS tabela,
    CONSTRAINT_NAME AS chave_estrangeira,
    REFERENCED_TABLE_NAME AS tabela_referenciada,
    UPDATE_RULE AS regra_atualizacao,
    DELETE_RULE AS regra_exclusao
FROM information_schema.REFERENTIAL_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = DATABASE()
ORDER BY TABLE_NAME, CONSTRAINT_NAME;