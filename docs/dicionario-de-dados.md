# Dicionário de dados

Fonte executável: `backend/sql/migrations/001_estrutura_inicial.sql`. Todos os campos são obrigatórios salvo os indicados como NULL. Chaves naturais foram preservadas. Duração em minutos; datas e horas no horário local da clínica (America/Sao_Paulo), sem conversão implícita. Dia da semana: 1 segunda-feira a 7 domingo.


## pacientes

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| cpf_paciente | CHAR(11) | não | — |
| nome_paciente | VARCHAR(100) | não | — |
| data_nascimento | DATE | não | — |
| telefone | VARCHAR(14) | não | — |
| email | VARCHAR(100) | sim | — |
| ativo | TINYINT(1) | não | DEFAULT 1 |

PK: `cpf_paciente`.

- CHECK `ativo`: `ativo IN (0, 1)`.

## profissionais

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| crm | VARCHAR(10) | não | — |
| uf_crm | CHAR(2) | não | — |
| nome_prof | VARCHAR(100) | não | — |
| telefone | VARCHAR(14) | não | — |
| email | VARCHAR(100) | sim | — |
| duracao_consulta | TINYINT UNSIGNED | não | — |
| ativo | TINYINT(1) | não | DEFAULT 1 |

PK: `crm`, `uf_crm`.

A aplicação deverá validar `uf_crm` como sigla de UF brasileira; a interface deverá oferecer uma lista com nome e sigla. Essa validação ainda será implementada.

- CHECK `ativo`: `ativo IN (0, 1)`.
- CHECK `duracao`: `duracao_consulta > 0`.

## especialidades

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| codigo_especialidade | TINYINT UNSIGNED | não | — |
| nome_especialidade | VARCHAR(60) | não | — |
| ativo | TINYINT(1) | não | DEFAULT 1 |

PK: `codigo_especialidade`.

- CHECK `ativo`: `ativo IN (0, 1)`.
- Nome da especialidade é UNIQUE; código é informado no cadastro (sem AUTO_INCREMENT).

## profissional_especialidade

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| crm | VARCHAR(10) | não | — |
| uf_crm | CHAR(2) | não | — |
| codigo_especialidade | TINYINT UNSIGNED | não | — |

PK: `crm`, `uf_crm`, `codigo_especialidade`.

- FK (`crm` , `uf_crm`) → profissionais (`crm` , `uf_crm`), UPDATE/DELETE RESTRICT.
- FK (`codigo_especialidade`) → especialidades (`codigo_especialidade`), UPDATE/DELETE RESTRICT.

## consultorios

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| numero_consultorio | TINYINT UNSIGNED | não | — |
| descricao | VARCHAR(100) | sim | — |
| ativo | TINYINT(1) | não | DEFAULT 1 |

PK: `numero_consultorio`.

- CHECK `ativo`: `ativo IN (0, 1)`.

## usuarios

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| login | VARCHAR(50) | não | — |
| senha_hash | VARCHAR(255) | não | — |
| ativo | TINYINT(1) | não | DEFAULT 1 |
| nome_usuario | VARCHAR(100) | não | — |

PK: `login`.

- CHECK `ativo`: `ativo IN (0, 1)`.

## disponibilidade

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| crm | VARCHAR(10) | não | — |
| uf_crm | CHAR(2) | não | — |
| dia_semana | TINYINT | não | — |
| hora_inicio | TIME | não | — |
| hora_fim | TIME | não | — |

PK: `crm`, `uf_crm`, `dia_semana`, `hora_inicio`.

- FK (`crm` , `uf_crm`) → profissionais (`crm` , `uf_crm`), UPDATE/DELETE RESTRICT.
- CHECK `dia`: `dia_semana BETWEEN 1 AND 7`.
- CHECK `intervalo`: `hora_inicio >= '00:00:00' AND hora_fim <= '24:00:00' AND hora_inicio < hora_fim`.

## bloqueios_profissionais

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| crm | VARCHAR(10) | não | — |
| uf_crm | CHAR(2) | não | — |
| inicio_bloqueio | DATETIME | não | — |
| fim_bloqueio | DATETIME | não | — |
| motivo | VARCHAR(100) | não | — |

PK: `crm`, `uf_crm`, `inicio_bloqueio`.

- FK (`crm` , `uf_crm`) → profissionais (`crm` , `uf_crm`), UPDATE/DELETE RESTRICT.
- CHECK `intervalo`: `inicio_bloqueio < fim_bloqueio`.

## agendamentos

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| codigo_agendamento | SMALLINT UNSIGNED | não | AUTO_INCREMENT |
| cpf_paciente | CHAR(11) | não | — |
| crm | VARCHAR(10) | não | — |
| uf_crm | CHAR(2) | não | — |
| codigo_especialidade | TINYINT UNSIGNED | não | — |
| numero_consultorio | TINYINT UNSIGNED | não | — |
| inicio_consulta | DATETIME | não | — |
| fim_consulta | DATETIME | não | — |
| situacao | VARCHAR(10) | não | DEFAULT 'agendado' |
| login_criador | VARCHAR(50) | não | — |

PK: `codigo_agendamento`.

- FK (`cpf_paciente`) → pacientes (`cpf_paciente`), UPDATE/DELETE RESTRICT.
- FK (`crm` , `uf_crm` , `codigo_especialidade`) → profissional_especialidade (`crm` , `uf_crm` , `codigo_especialidade`), UPDATE/DELETE RESTRICT.
- FK (`numero_consultorio`) → consultorios (`numero_consultorio`), UPDATE/DELETE RESTRICT.
- FK (`login_criador`) → usuarios (`login`), UPDATE/DELETE RESTRICT.
- CHECK `intervalo`: `inicio_consulta < fim_consulta`.
- CHECK `situacao`: `situacao IN ('agendado', 'confirmado', 'realizado', 'cancelado', 'falta')`.

## historico_reagendamentos

| Campo | Tipo | Nulo | Padrão |
|---|---|---|---|
| codigo_historico | SMALLINT UNSIGNED | não | AUTO_INCREMENT |
| codigo_agendamento | SMALLINT UNSIGNED | não | — |
| inicio_anterior | DATETIME | não | — |
| fim_anterior | DATETIME | não | — |
| inicio_novo | DATETIME | não | — |
| fim_novo | DATETIME | não | — |
| alterado_em | DATETIME | não | — |
| login_operador | VARCHAR(50) | não | — |

PK: `codigo_historico`.

- FK (`codigo_agendamento`) → agendamentos (`codigo_agendamento`), UPDATE/DELETE RESTRICT.
- FK (`login_operador`) → usuarios (`login`), UPDATE/DELETE RESTRICT.
- CHECK `anterior`: `inicio_anterior < fim_anterior`.
- CHECK `novo`: `inicio_novo < fim_novo`.
- CHECK `mudanca`: `inicio_anterior <> inicio_novo OR fim_anterior <> fim_novo`.

## Relações e limites

- Profissional e especialidade: N:N por profissional_especialidade; cada agendamento referencia exatamente uma associação válida.
- Paciente, consultório, operador e associação profissional/especialidade: 1:N com agendamentos.
- Agendamento: 1:N com histórico; profissional: 1:N com disponibilidade e bloqueios.
- SMALLINT UNSIGNED dos códigos suporta até 65.535 valores; monitorar crescimento e ampliar com nova migração se necessário. TINYINT UNSIGNED suporta até 255; duração máxima representável é 255 minutos.
- CPF e telefone são armazenados sem pontuação. A aplicação validará o formato, os dígitos verificadores do CPF e rejeitará sequências de onze dígitos iguais, sem consulta externa; a validação não confirma existência ou titularidade. Os CPFs fictícios atuais do seed precisam ser revisados antes dos testes da API. As chaves não validam documentos.
- Login segue a collation sem distinção de maiúsculas/acentos. Senha é exclusivamente hash; o seed contém um marcador que não permite autenticação.
- Consultas atravessando a meia-noite exigirão disponibilidade apropriada por dia no serviço. Faixas semanais do banco representam um único dia; 24:00 só pode ser limite final.
- O diagrama é a referência visual das relações. CHECKs e índices adicionais são mantidos na migração; reexportar o Workbench não substitui a migração.
