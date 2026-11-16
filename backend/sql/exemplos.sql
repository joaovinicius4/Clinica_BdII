-- Executar após a migração e o seed, com o schema de demonstração selecionado.
-- Agenda com JOIN: traz os nomes em vez de apenas os códigos.
SELECT a.codigo_agendamento, p.nome_paciente, m.nome_prof,
       e.nome_especialidade, a.numero_consultorio, a.inicio_consulta, a.situacao
FROM agendamentos a
JOIN pacientes p ON p.cpf_paciente = a.cpf_paciente
JOIN profissionais m ON m.crm = a.crm AND m.uf_crm = a.uf_crm
JOIN especialidades e ON e.codigo_especialidade = a.codigo_especialidade
WHERE a.inicio_consulta >= '2026-11-09' AND a.inicio_consulta < '2026-11-10'
ORDER BY a.inicio_consulta;

-- Histórico: uma consulta pode ter várias alterações.
SELECT * FROM historico_reagendamentos
WHERE codigo_agendamento = 1 ORDER BY alterado_em, codigo_historico;

-- CRUD demonstrativo sem persistir: ROLLBACK desfaz INSERT, UPDATE e DELETE.
START TRANSACTION;
INSERT INTO consultorios (numero_consultorio, descricao) VALUES (99, 'Sala fictícia temporária');
SELECT * FROM consultorios WHERE numero_consultorio = 99;
UPDATE consultorios SET descricao = 'Descrição alterada' WHERE numero_consultorio = 99;
DELETE FROM consultorios WHERE numero_consultorio = 99;
ROLLBACK;

-- Predicado de sobreposição: início existente < fim novo E fim existente > início novo.
-- Horários consecutivos não conflitam. Esta consulta isolada NÃO protege concorrência.
SELECT codigo_agendamento FROM agendamentos
WHERE situacao <> 'cancelado'
  AND inicio_consulta < '2026-11-09 08:30:00'
  AND fim_consulta > '2026-11-09 08:00:00'
  AND (cpf_paciente = '12345678909'
       OR (crm = 'DEMO001' AND uf_crm = 'SP') OR numero_consultorio = 1);
