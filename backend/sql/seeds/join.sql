SELECT
    a.codigo_agendamento,
    p.nome_paciente,
    m.nome_prof,
    e.nome_especialidade,
    a.numero_consultorio,
    a.inicio_consulta,
    a.fim_consulta,
    a.situacao
FROM agendamentos a
JOIN pacientes p
    ON p.cpf_paciente = a.cpf_paciente
JOIN profissionais m
    ON m.crm = a.crm
   AND m.uf_crm = a.uf_crm
JOIN especialidades e
    ON e.codigo_especialidade = a.codigo_especialidade
WHERE a.situacao <> 'cancelado'
ORDER BY a.inicio_consulta;