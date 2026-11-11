-- Migração 001: aplicar uma única vez em schema vazio selecionado. MySQL >= 8.0.16.
-- Sem CREATE DATABASE, USE, DROP ou desativação de integridade.
SET NAMES utf8mb4;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

CREATE TABLE `pacientes` (
  `cpf_paciente` CHAR(11) NOT NULL,
  `nome_paciente` VARCHAR(100) NOT NULL,
  `data_nascimento` DATE NOT NULL,
  `telefone` VARCHAR(14) NOT NULL,
  `email` VARCHAR(100) NULL,
  `ativo` TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`cpf_paciente`),
  CONSTRAINT chk_pacientes_ativo CHECK (ativo IN (0, 1))) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `profissionais` (
  `crm` VARCHAR(10) NOT NULL,
  `uf_crm` CHAR(2) NOT NULL,
  `nome_prof` VARCHAR(100) NOT NULL,
  `telefone` VARCHAR(14) NOT NULL,
  `email` VARCHAR(100) NULL,
  `duracao_consulta` TINYINT UNSIGNED NOT NULL,
  `ativo` TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`crm`, `uf_crm`),
  CONSTRAINT chk_profissionais_ativo CHECK (ativo IN (0, 1)),
  CONSTRAINT chk_profissionais_duracao CHECK (duracao_consulta > 0)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `especialidades` (
  `codigo_especialidade` TINYINT UNSIGNED NOT NULL,
  `nome_especialidade` VARCHAR(60) NOT NULL,
  `ativo` TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`codigo_especialidade`),
  UNIQUE INDEX `nome_especialidade_UNIQUE` (`nome_especialidade` ASC) VISIBLE,
  CONSTRAINT chk_especialidades_ativo CHECK (ativo IN (0, 1))) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `profissional_especialidade` (
  `crm` VARCHAR(10) NOT NULL,
  `uf_crm` CHAR(2) NOT NULL,
  `codigo_especialidade` TINYINT UNSIGNED NOT NULL,
  PRIMARY KEY (`crm`, `uf_crm`, `codigo_especialidade`),
  INDEX `fk_prof_esp_especialidade_idx` (`codigo_especialidade` ASC) VISIBLE,
  CONSTRAINT `fk_prof_esp_profissional`
    FOREIGN KEY (`crm` , `uf_crm`)
    REFERENCES `profissionais` (`crm` , `uf_crm`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  CONSTRAINT `fk_prof_esp_especialidade`
    FOREIGN KEY (`codigo_especialidade`)
    REFERENCES `especialidades` (`codigo_especialidade`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `consultorios` (
  `numero_consultorio` TINYINT UNSIGNED NOT NULL,
  `descricao` VARCHAR(100) NULL,
  `ativo` TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`numero_consultorio`),
  CONSTRAINT chk_consultorios_ativo CHECK (ativo IN (0, 1))) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `usuarios` (
  `login` VARCHAR(50) NOT NULL,
  `senha_hash` VARCHAR(255) NOT NULL,
  `ativo` TINYINT(1) NOT NULL DEFAULT 1,
  `nome_usuario` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`login`),
  CONSTRAINT chk_usuarios_ativo CHECK (ativo IN (0, 1))) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `disponibilidade` (
  `crm` VARCHAR(10) NOT NULL,
  `uf_crm` CHAR(2) NOT NULL,
  `dia_semana` TINYINT NOT NULL,
  `hora_inicio` TIME NOT NULL,
  `hora_fim` TIME NOT NULL,
  PRIMARY KEY (`crm`, `uf_crm`, `dia_semana`, `hora_inicio`),
  CONSTRAINT `fk_disponibilidade_prof`
    FOREIGN KEY (`crm` , `uf_crm`)
    REFERENCES `profissionais` (`crm` , `uf_crm`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  CONSTRAINT chk_disponibilidade_dia CHECK (dia_semana BETWEEN 1 AND 7),
  CONSTRAINT chk_disponibilidade_intervalo CHECK (hora_inicio >= '00:00:00' AND hora_fim <= '24:00:00' AND hora_inicio < hora_fim)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `bloqueios_profissionais` (
  `crm` VARCHAR(10) NOT NULL,
  `uf_crm` CHAR(2) NOT NULL,
  `inicio_bloqueio` DATETIME NOT NULL,
  `fim_bloqueio` DATETIME NOT NULL,
  `motivo` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`crm`, `uf_crm`, `inicio_bloqueio`),
  CONSTRAINT `fk_bloqueios_profissionais`
    FOREIGN KEY (`crm` , `uf_crm`)
    REFERENCES `profissionais` (`crm` , `uf_crm`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  CONSTRAINT chk_bloqueios_profissionais_intervalo CHECK (inicio_bloqueio < fim_bloqueio)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `agendamentos` (
  `codigo_agendamento` SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `cpf_paciente` CHAR(11) NOT NULL,
  `crm` VARCHAR(10) NOT NULL,
  `uf_crm` CHAR(2) NOT NULL,
  `codigo_especialidade` TINYINT UNSIGNED NOT NULL,
  `numero_consultorio` TINYINT UNSIGNED NOT NULL,
  `inicio_consulta` DATETIME NOT NULL,
  `fim_consulta` DATETIME NOT NULL,
  `situacao` VARCHAR(10) NOT NULL DEFAULT 'agendado',
  `login_criador` VARCHAR(50) NOT NULL,
  PRIMARY KEY (`codigo_agendamento`),
  INDEX `fk_prof_esp_idx` (`crm` ASC, `uf_crm` ASC, `codigo_especialidade` ASC) VISIBLE,
  INDEX `fk_agendamento_usuario_idx` (`login_criador` ASC) VISIBLE,
  CONSTRAINT `fk_agendamento_paciente`
    FOREIGN KEY (`cpf_paciente`)
    REFERENCES `pacientes` (`cpf_paciente`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  CONSTRAINT `fk_prof_esp`
    FOREIGN KEY (`crm` , `uf_crm` , `codigo_especialidade`)
    REFERENCES `profissional_especialidade` (`crm` , `uf_crm` , `codigo_especialidade`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  CONSTRAINT `fk_agendamento_consultorio`
    FOREIGN KEY (`numero_consultorio`)
    REFERENCES `consultorios` (`numero_consultorio`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  CONSTRAINT `fk_agendamento_usuario`
    FOREIGN KEY (`login_criador`)
    REFERENCES `usuarios` (`login`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  INDEX idx_agenda_paciente (cpf_paciente, inicio_consulta, fim_consulta),
  INDEX idx_agenda_profissional (crm, uf_crm, inicio_consulta, fim_consulta),
  INDEX idx_agenda_sala (numero_consultorio, inicio_consulta, fim_consulta),
  CONSTRAINT chk_agendamentos_intervalo CHECK (inicio_consulta < fim_consulta),
  CONSTRAINT chk_agendamentos_situacao CHECK (situacao IN ('agendado', 'confirmado', 'realizado', 'cancelado', 'falta'))) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `historico_reagendamentos` (
  `codigo_historico` SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `codigo_agendamento` SMALLINT UNSIGNED NOT NULL,
  `inicio_anterior` DATETIME NOT NULL,
  `fim_anterior` DATETIME NOT NULL,
  `inicio_novo` DATETIME NOT NULL,
  `fim_novo` DATETIME NOT NULL,
  `alterado_em` DATETIME NOT NULL,
  `login_operador` VARCHAR(50) NOT NULL,
  PRIMARY KEY (`codigo_historico`),
  INDEX `fk_login_operador_idx` (`login_operador` ASC) VISIBLE,
  CONSTRAINT `fk_historico_agendamento`
    FOREIGN KEY (`codigo_agendamento`)
    REFERENCES `agendamentos` (`codigo_agendamento`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  CONSTRAINT `fk_login_operador`
    FOREIGN KEY (`login_operador`)
    REFERENCES `usuarios` (`login`)
    ON DELETE RESTRICT
    ON UPDATE RESTRICT,
  INDEX idx_historico_agendamento (codigo_agendamento, alterado_em, codigo_historico),
  CONSTRAINT chk_historico_reagendamentos_anterior CHECK (inicio_anterior < fim_anterior),
  CONSTRAINT chk_historico_reagendamentos_novo CHECK (inicio_novo < fim_novo),
  CONSTRAINT chk_historico_reagendamentos_mudanca CHECK (inicio_anterior <> inicio_novo OR fim_anterior <> fim_novo)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
