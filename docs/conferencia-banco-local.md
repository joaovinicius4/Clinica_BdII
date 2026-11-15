# Conferência do banco local — 10/11/2026

## Evidências da sessão no Workbench

Os exercícios do usuário estão salvos em `backend/sql/seeds/`, em arquivos separados. Embora estejam nessa pasta, os arquivos de exercícios não são scripts de população e não devem ser executados automaticamente junto com `001_demonstracao.sql`.

| Exercício | Evidência disponível | Situação |
|---|---|---|
| SELECT e JOIN da agenda | Resultado enviado com os três agendamentos e nomes relacionados | Conferido |
| Filtro de cancelados | Resultado intermediário duplicado; consulta corrigida enviada, sem novo resultado anexado | Resultado final pendente |
| Histórico | Imagem com dois históricos da consulta 1 | Conferido |
| UPDATE | Histórico de execução com linhas alteradas e outras já iguais ao valor solicitado | Conferido |
| Transação e ROLLBACK | Histórico mostra START TRANSACTION, UPDATE com Changed: 1 e ROLLBACK; imagem anterior mostra retorno a confirmado | Demonstrado; histórico textual não contém os valores de todos os SELECTs |
| INSERT e DELETE de sala 99 | Histórico mostra inserção, consulta, exclusão e consulta com zero registros | Conferido |
| FK de consultório com vínculos | Consulta enviada mostra agendamentos 1 e 2 na sala 1; exercício DELETE salvo | Mensagem do erro 1451 não anexada |
| CHECK de ativo | Exercício salvo em teste_check.sql | Mensagem de rejeição não anexada |
| CHECK de intervalo | Exercício salvo em teste_check_horario.sql; usuário informou pronto | Mensagem de rejeição não anexada |
| CHECK de situação | Exercício salvo em teste_check_situacao.sql; usuário informou ok | Mensagem de rejeição não anexada |

## Conferência final preparada

Abrir `backend/sql/seeds/conferencia_final.sql` no Workbench e executar. São apenas consultas de leitura, com seleção explícita de clinica_agendamento. Conferir servidor/porta no primeiro resultado.

Resultados esperados:

- Dez tabelas base, todas InnoDB.
- Quatorze CHECKs, todos com ENFORCED = YES.
- Dois pacientes, três agendamentos e dois históricos, se os dados demonstrativos não tiverem sido ampliados.

O usuário executou a conferência: a imagem apresentada mostrou as contagens de 2 pacientes, 3 agendamentos e 2 históricos e a lista de 14 CHECKs. O usuário confirmou os totais de 10 tabelas e 14 CHECKs ativos, sem imagem desses totais, e informou ter conferido as 10 FKs com RESTRICT, sem anexar o resultado. A execução automatizada de 05/11/2026 em instância exclusiva de testes continua registrada separadamente no guia e nas etapas.

## Backup e restauração local — 15/11/2026

No MySQL 9.6.0 local, porta 3306, o usuário exportou `clinica_agendamento` pelo Workbench em arquivo único, com estrutura e dados e `--single-transaction`, usando mysqldump 9.6.0. A exportação terminou com aviso de GTIDs. O backup original foi preservado em `backups/`, pasta ignorada pelo Git.

Para a restauração, foi criada uma cópia e removido dela o comando `SET @@GLOBAL.GTID_PURGED`. A cópia foi examinada: não selecionava outro schema, mas continha comandos `DROP TABLE`; portanto, o destino foi conferido antes da importação. O usuário criou o schema vazio `clinica_restauracao_teste` e importou a cópia nele. O registro da importação mostrou esse destino e término sem erro aparente.

O usuário confirmou 10 tabelas, 2 pacientes, 3 agendamentos, 2 históricos e 14 CHECKs ativos na base restaurada; os resultados dessas consultas não foram anexados. Não foi feita comparação completa dos dados, índices e chaves estrangeiras das duas bases. A restauração usa a cópia ajustada, não o arquivo original sem modificações.
