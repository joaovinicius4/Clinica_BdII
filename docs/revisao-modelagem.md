# Revisão do modelo — 30/10/2026

Inspeção direta do XML interno de `modelagem.mwb`, sem alterar o modelo ou executar SQL. As dez tabelas usam InnoDB. Os mapeamentos das chaves estrangeiras, seus tipos e opções UNSIGNED são compatíveis, com RESTRICT nas atualizações e exclusões. Disponibilidade já usa TIME.

## Ajustes antes de gerar a migração

- Remover o índice UNIQUE de `historico_reagendamentos.codigo_agendamento`: uma consulta pode ter vários reagendamentos. Manter a FK e um índice comum de suporte.
- Marcar NN em `profissionais.ativo`.
- Marcar AI em `agendamentos.codigo_agendamento` para a geração automática combinada.
- Definir o padrão de `agendamentos.situacao` como `'agendado'`.
- Remover índices UNIQUE redundantes sobre as PKs `agendamentos.codigo_agendamento` e `historico_reagendamentos.codigo_historico`.

## Restrições e decisões pendentes

- Definir CHECKs para ativo em 0/1, duração positiva, dia da semana de 1 a 7, intervalos válidos e situações permitidas.
- Sobreposições e concorrência exigem regras transacionais; PKs e FKs não bastam.
- Definir se reagendamento permite mudar profissional, especialidade ou sala; o histórico atual preserva somente mudanças de horário.
- `dia_semana` está sem UNSIGNED; isso não impede o uso, desde que a faixa 1–7 seja validada.
- Telefones estão como VARCHAR(14); comportam os números brasileiros sem pontuação, mas não validam conteúdo ou quantidade de dígitos.
- Padronizar os nomes das tabelas no dicionário e no escopo antes da entrega.

## Situação

Revisão estrutural realizada. Ajustes no Workbench e validação do SQL ainda pendentes. Nenhuma migração foi aplicada e nenhum teste de banco foi executado.

## Segunda conferência — 30/10/2026

Verificado no arquivo salvo: removido UNIQUE de historico_reagendamentos.codigo_agendamento; profissionais.ativo agora é NN; agendamentos.codigo_agendamento agora tem AI; situacao tem padrão agendado. As FKs foram preservadas. Permanecem os dois índices UNIQUE redundantes sobre as PKs e as demais pendências de restrições e validação do SQL. O histórico não possui índice explícito começando por codigo_agendamento; conferir sua criação automática pelo InnoDB ou incluí-lo explicitamente no SQL.

## Conferência final dos ajustes de chaves — 30/10/2026

Confirmado no modelo salvo: codigo_historico e codigo_agendamento usam SMALLINT UNSIGNED, com AI nas respectivas PKs. Removidos os índices UNIQUE redundantes das duas PKs e o UNIQUE do código do agendamento no histórico. Permanecem as FKs. Próximo passo: exportar e revisar o SQL, adicionar restrições e elaborar o dicionário de dados. A modelagem completa ainda não foi marcada como concluída.

## Conclusão dos scripts — 05/11/2026

Exportação conferida com schema clinica_agendamento e utf8mb4. Criada migração oficial em backend/sql/migrations/001_estrutura_inicial.sql, com 14 CHECKs, índices de agenda e índice explícito do histórico. Dados fictícios em seeds, dicionário completo e guia de execução adicionados. Reagendamento limitado a horários nesta versão; dia 1 corresponde à segunda-feira.

Migração e seed passaram no MySQL 9.6 temporário, schema bdii_test_20261105_estrutura, porta 13316. Verificados rejeição de valores inválidos, FKs, unicidade, múltiplos históricos e rollback SQL quando o histórico falha. Veja o guia do banco e backend/tests/verificar_banco.py. Não foram implementadas regras de agenda/concorrência; sua validação permanece na etapa do serviço.

A exportação original permanece como referência e não deve substituir a migração. O arquivo .mwb não está disponível na pasta atual; não foi editado. A imagem do diagrama permanece preservada. Conferência visual final do modelo e fluxos ainda pendente.
