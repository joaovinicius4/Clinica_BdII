-- Aplicar após a migração 001, com o schema correto selecionado e sem escritas concorrentes.
-- Requer permissão para criar e executar rotinas. Não altera dados existentes.
-- Em caso de falha, pare, confira o estado das colunas e remova a rotina temporária
-- bdii_migracao_002 apenas após confirmar que ela pertence a esta migração.
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

DELIMITER //
CREATE PROCEDURE bdii_migracao_002()
BEGIN
    IF EXISTS (SELECT 1 FROM pacientes WHERE CHAR_LENGTH(nome_paciente) > 60 OR CHAR_LENGTH(email) > 60)
       OR EXISTS (SELECT 1 FROM profissionais WHERE CHAR_LENGTH(nome_prof) > 60 OR CHAR_LENGTH(email) > 60)
       OR EXISTS (SELECT 1 FROM consultorios WHERE CHAR_LENGTH(descricao) > 60)
       OR EXISTS (SELECT 1 FROM usuarios WHERE CHAR_LENGTH(nome_usuario) > 60)
       OR EXISTS (SELECT 1 FROM bloqueios_profissionais WHERE CHAR_LENGTH(motivo) > 60) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Migracao 002 cancelada: existem valores com mais de 60 caracteres.';
    END IF;

    ALTER TABLE pacientes MODIFY nome_paciente VARCHAR(60) NOT NULL, MODIFY email VARCHAR(60) NULL;
    ALTER TABLE profissionais MODIFY nome_prof VARCHAR(60) NOT NULL, MODIFY email VARCHAR(60) NULL;
    ALTER TABLE consultorios MODIFY descricao VARCHAR(60) NULL;
    ALTER TABLE usuarios MODIFY nome_usuario VARCHAR(60) NOT NULL;
    ALTER TABLE bloqueios_profissionais MODIFY motivo VARCHAR(60) NOT NULL;
END//
DELIMITER ;

CALL bdii_migracao_002();
DROP PROCEDURE bdii_migracao_002;
