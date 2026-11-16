-- Dados inteiramente fictícios. Aplicar uma única vez após a migração 001.
-- A senha é um marcador inválido: este operador não pode efetuar login.
START TRANSACTION;
INSERT INTO pacientes VALUES
('12345678909', 'Ana Oliveira Exemplo', '1990-01-15', '11900000001', 'ana@example.invalid', 1),
('98765432100', 'Bruno Santos Exemplo', '1985-06-20', '11900000002', 'bruno@example.invalid', 1);
INSERT INTO profissionais VALUES
('DEMO001', 'SP', 'Profissional Exemplo Alfa', '11900000003', NULL, 30, 1),
('DEMO002', 'SP', 'Profissional Exemplo Beta', '11900000004', NULL, 30, 1);
INSERT INTO especialidades VALUES (1, 'Clínica geral demonstrativa', 1), (2, 'Especialidade demonstrativa', 1);
INSERT INTO profissional_especialidade VALUES ('DEMO001', 'SP', 1), ('DEMO002', 'SP', 2);
INSERT INTO consultorios VALUES (1, 'Consultório demonstrativo A', 1), (2, 'Consultório demonstrativo B', 1);
INSERT INTO usuarios VALUES ('recepcao_demo', '!SEM_LOGIN_DEMONSTRACAO!', 1, 'Operador Exemplo');
INSERT INTO disponibilidade VALUES ('DEMO001', 'SP', 1, '08:00:00', '12:00:00'), ('DEMO002', 'SP', 1, '08:00:00', '12:00:00');
INSERT INTO bloqueios_profissionais VALUES ('DEMO001', 'SP', '2026-11-09 11:00:00', '2026-11-09 12:00:00', 'Ausência fictícia');
INSERT INTO agendamentos VALUES
(1, '12345678909', 'DEMO001', 'SP', 1, 1, '2026-11-09 08:00:00', '2026-11-09 08:30:00', 'agendado', 'recepcao_demo'),
(2, '98765432100', 'DEMO001', 'SP', 1, 1, '2026-11-09 08:30:00', '2026-11-09 09:00:00', 'confirmado', 'recepcao_demo'),
(3, '12345678909', 'DEMO002', 'SP', 2, 2, '2026-11-09 09:00:00', '2026-11-09 09:30:00', 'cancelado', 'recepcao_demo');
INSERT INTO historico_reagendamentos VALUES
(1, 1, '2026-11-09 09:00:00', '2026-11-09 09:30:00', '2026-11-09 08:30:00', '2026-11-09 09:00:00', '2026-11-05 09:00:00', 'recepcao_demo'),
(2, 1, '2026-11-09 08:30:00', '2026-11-09 09:00:00', '2026-11-09 08:00:00', '2026-11-09 08:30:00', '2026-11-05 09:10:00', 'recepcao_demo');
COMMIT;
