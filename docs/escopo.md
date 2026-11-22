# Escopo e decisões

## Objetivo

Organizar os agendamentos de uma clínica médica com várias especialidades e uma única unidade. A recepção opera o sistema por meio de contas individuais.

O projeto será desenvolvido do zero. O projeto antigo de agendamento não será utilizado como base.

## Tecnologias

- Backend: Python com FastAPI.
- Banco de dados: MySQL.
- Ferramenta de acesso e administração: MySQL Workbench.
- Frontend: React com TypeScript e Vite.
- Arquitetura: backend monolítico modular em camadas, com frontend separado e SQL explícito nos repositórios. Ver [arquitetura](arquitetura.md).
- Ambiente local: o usuário informa já ter utilizado MySQL na porta 3306 pelo Workbench e pelo terminal. A conexão ainda precisa ser verificada.

## Funcionalidades aprovadas

- Login individual dos operadores da recepção.
- Cadastro e manutenção de pacientes, profissionais, especialidades e consultórios.
- Associação de várias especialidades a um profissional.
- Duração padrão de consulta por profissional.
- Configuração de disponibilidade semanal dos profissionais.
- Bloqueios excepcionais, como férias e ausências.
- Agendamento, confirmação, reagendamento e cancelamento de consultas.
- Registro de consulta realizada ou falta.
- Histórico de reagendamentos com identificação do operador.
- Relatórios com filtros por período e demais critérios pertinentes.

## Regras de negócio aprovadas

Ao criar um agendamento, a duração cadastrada para o profissional é o valor padrão, mas a recepção pode informar uma duração diferente para aquela consulta. O horário de término é calculado somando essa duração ao início. Alterações posteriores na duração padrão do profissional não modificam os horários dos agendamentos já existentes. Disponibilidade, bloqueios e conflitos devem ser verificados para todo o intervalo da consulta.

A duração informada deve ser de 1 a 1.440 minutos (24 horas), inclusive.

Um novo agendamento deve ter horário de início posterior ao momento da criação, considerando o horário local da clínica, `America/Sao_Paulo`.

Ao reagendar, o novo horário de início também deve ser posterior ao momento da alteração, considerando o mesmo fuso horário.

Transições de situação permitidas:

- `agendado` pode passar para `confirmado`, `cancelado`, `realizado` ou `falta`.
- `confirmado` pode passar para `cancelado`, `realizado` ou `falta`.
- `cancelado`, `realizado` e `falta` são situações finais, sem transições para outras situações.

Uma consulta só pode ser marcada como `realizado` ou `falta` a partir do seu horário de início, considerando o horário local da clínica.

A confirmação e o cancelamento são permitidos somente antes do início da consulta, considerando o horário local da clínica.

Após cancelamento ou falta, uma consulta em outra data é registrada como um novo agendamento. O registro anterior mantém sua situação para preservar o histórico e apoiar os relatórios.

O reagendamento da mesma consulta é permitido nas situações `agendado` e `confirmado`, antes do início da consulta original. Ao reagendar uma consulta confirmada, sua situação volta para `agendado`, para que o novo horário seja confirmado.

No reagendamento, o novo término é calculado preservando a duração da consulta existente, inclusive quando diferente do padrão do profissional. O histórico preserva os horários anteriores e os novos.

1. Cada agendamento identifica paciente, profissional, especialidade e consultório.
2. A especialidade escolhida deve estar vinculada ao profissional.
3. O intervalo completo da consulta deve respeitar a disponibilidade do profissional e seus bloqueios.
4. Não pode haver sobreposição de consultas para o mesmo paciente, profissional ou consultório.
5. Horários consecutivos são permitidos: uma consulta pode começar quando outra termina.
6. Consultas canceladas liberam o horário.
7. As situações previstas são: agendado, confirmado, realizado, cancelado e falta.
8. Reagendamento é uma alteração de horário, não uma situação da consulta.
9. O histórico de reagendamentos preserva início e fim anteriores e novos, momento da alteração e operador responsável.
10. Cadastros com histórico são inativados. A exclusão definitiva fica restrita a registros sem vínculos.
11. No cadastro de pacientes, a API deve validar o CPF por cálculo dos dígitos verificadores, rejeitando sequências de onze dígitos iguais. O CPF é armazenado com onze dígitos, sem pontuação; não é necessário consultar uma API externa. A validação matemática não confirma a existência ou a titularidade do documento.
12. Quando um cadastro ou filtro solicitar estado, a interface deve oferecer uma lista de UFs válidas, exibindo o nome completo e a sigla (por exemplo, São Paulo — SP). A API deve aceitar apenas siglas válidas e o valor armazenado deve ser padronizado. Isso inclui a UF do CRM do profissional.
13. Quando houver campo de município, a interface deve oferecer opções padronizadas correspondentes à UF escolhida, em vez de aceitar nome livre. A API deve validar a relação entre município e UF. Definir uma fonte confiável e identificadores estáveis antes de implementar; a pesquisa por texto pode ajudar a encontrar uma opção, mas o valor final deve ser selecionado da lista.

## Disponibilidade semanal

As faixas de um mesmo profissional no mesmo dia da semana não podem se sobrepor. Faixas consecutivas são permitidas. A alteração desconsidera a própria faixa na busca de conflitos. Os horários são normalizados como `HH:MM:SS`, com `24:00:00` permitido apenas como fim. A transação bloqueia o profissional antes de verificar e gravar a disponibilidade; todos os caminhos de escrita da disponibilidade devem seguir esse protocolo.

Alterar ou excluir uma faixa é impedido quando a mudança retira a cobertura completa de uma consulta agendada ou confirmada cujo fim ainda não passou, incluindo consultas em andamento. O instante de referência usa America/Sao_Paulo. A cobertura considera a união das faixas consecutivas, inclusive na passagem pela meia-noite; intervalos com lacunas não cobrem a consulta. Consultas canceladas, realizadas ou com falta não impedem a mudança. Consultas que já estavam sem cobertura não bloqueiam uma operação independente; esta proteção impede a perda de cobertura existente, sem reparar inconsistências anteriores.

A verificação ocorre antes da escrita, na mesma conexão e transação, após bloquear o profissional, e faz leitura corrente com bloqueio dos agendamentos considerados. Em conflito, o serviço lança `DisponibilidadeComConsultasError`, informa o código da consulta e desfaz a transação. Os futuros serviços de agendamento, reagendamento e alteração de situação devem adquirir primeiro o mesmo bloqueio do profissional para coordenar suas escritas com a disponibilidade. Implementação presente no serviço; testes e tradução do erro em resposta HTTP ainda pendentes.

## Estrutura inicial do banco

Esta lista é uma proposta lógica. Campos, tipos, chaves e restrições serão detalhados na modelagem.

| Tabela | Responsabilidade |
|---|---|
| pacientes | Identificação e contato dos pacientes |
| profissionais | Dados dos médicos e duração padrão das consultas |
| especialidades | Especialidades oferecidas |
| profissional_especialidade | Associação entre profissionais e especialidades |
| disponibilidade | Dias e faixas de horário semanais de cada profissional |
| bloqueios_profissionais | Intervalos excepcionais de indisponibilidade |
| consultorios | Salas compartilhadas de atendimento |
| usuarios | Contas dos operadores da recepção |
| agendamentos | Dados da consulta e vínculos com os cadastros |
| historico_reagendamentos | Alterações de horário e operador responsável |

## Relatórios previstos

O histórico geral apresenta agendamentos pelo início atual da consulta, com filtros opcionais de data inicial e final inclusivas, paciente, profissional, especialidade e situação. Os totais de consultas, realizadas, canceladas e faltas consideram os mesmos filtros da lista. Reagendamentos anteriores continuam disponíveis no histórico individual. As contagens refletem a situação atual, não um histórico das mudanças de situação.

- Agenda por dia e profissional.
- Quantidade de atendimentos por especialidade.
- Taxas de cancelamento e falta por período.

As fórmulas das taxas e o significado de cada contagem serão definidos antes da implementação dos relatórios.

## Fora do escopo atual

- Prontuário e receitas.
- Pagamentos, faturamento e convênios.
- Autoagendamento e acesso do paciente.
- Múltiplas unidades.

## Pontos a detalhar

- Campos, obrigatoriedade e unicidade dos cadastros.
- Necessidade de campos de endereço e município nos cadastros; o modelo atual não contém município. Se forem incluídos, definir fonte de dados e estrutura antes de criar nova migração.
- Transições permitidas entre situações de consulta e regras para datas passadas.
- Efeito da criação de bloqueios sobre consultas já marcadas; a regra de alteração e exclusão de disponibilidade está definida acima.
- Caso futuramente se permita trocar profissional, especialidade ou sala no reagendamento, ampliar o histórico antes de implementar essa mudança.
- Organização visual das telas.
- Integrantes e distribuição de responsabilidades da equipe.

## Requisitos acadêmicos de referência

Conforme o PDF do enunciado fornecido pelo usuário:

- Pelo menos quatro tabelas relacionais e um CRUD funcional.
- Modelagem por diagrama entidade-relacionamento ou UML e dicionário de dados.
- SQL de criação e exemplos explicados de inserção, consulta, alteração e exclusão, incluindo junções.
- Dados fictícios e demonstração do funcionamento com explicação das operações SQL.
- Artigo científico com introdução, definição do sistema, modelagem, implementação, resultados e referências.
- Equipe com até três integrantes; avaliação de 20 pontos, divididos entre escrita e apresentação.
- Entrega e apresentação previstas para 23/11/2026, ainda a confirmar com o professor.

O cabeçalho do enunciado informa Banco de Dados I, enquanto o projeto foi apresentado pelo usuário como BD2. Confirmar a identificação antes da versão final do artigo.

## Definições do banco — 05/11/2026

Reagendamento nesta versão altera somente início/fim. Preserva paciente, profissional, especialidade e consultório, conforme a regra de alteração de horário. Dia da semana: 1 segunda-feira a 7 domingo; duração da consulta em minutos. Datas e horas representam o horário local da clínica, America/Sao_Paulo. Chaves naturais e limites estão no [dicionário](dicionario-de-dados.md); scripts e verificações no [guia do banco](banco-de-dados.md).
