# Etapas do projeto

## Como acompanhar

Marcar uma etapa como concluída somente quando sua entrega e seus critérios estiverem atendidos. A escrita do artigo acompanha o desenvolvimento; a etapa final de documentação será de revisão e consolidação.

## 1. Consolidar os requisitos

- [ ] Revisar o [escopo aprovado](escopo.md).
- [ ] Numerar os requisitos funcionais e as regras de negócio.
- [ ] Resolver os pontos pendentes de comportamento.
- [ ] Definir os fluxos de uso e dividir as responsabilidades da equipe.

**Entrega:** requisitos documentados e exemplos dos principais fluxos.

**Conclusão:** há critérios claros para verificar cada funcionalidade, incluindo casos de erro.

## 2. Modelar o banco

- [x] Detalhar as dez tabelas propostas e validar sua necessidade.
- [x] Definir atributos, tipos, obrigatoriedade, valores padrão e unicidade.
- [x] Definir chaves primárias, estrangeiras, cardinalidades e regras de exclusão.
- [x] Desenhar as dez tabelas no Workbench e elaborar uma versão do dicionário de dados.
- [ ] Revisar e finalizar o diagrama e o dicionário de dados, incluindo as correções pendentes.
- [ ] Conferir se o modelo suporta os fluxos e relatórios.

**Entrega:** modelo do banco, diagrama exportado e dicionário de dados.

**Conclusão:** relacionamentos e restrições estão explícitos e não há dados duplicados sem justificativa.

## 3. Preparar o projeto e o ambiente

- [x] Confirmar acesso ao MySQL local na porta informada, 3306.
- [x] Criar a estrutura inicial do backend por camadas e preparar um teste de banco.
- [ ] Completar a estrutura do frontend e dos testes conforme a [arquitetura aprovada](arquitetura.md).
- [x] Preparar dependências Python e configuração por variáveis de ambiente.
- [x] Configurar e verificar uma conexão de leitura com MySQL sem versionar credenciais.
- [x] Documentar instalação e execução local no README.
- [ ] Conferir a instalação completa do backend em um ambiente novo seguindo o README.

**Entrega:** estrutura inicial executável e instruções de configuração.

**Conclusão:** backend inicia e consegue acessar um banco próprio do projeto.

## 4. Construir e popular o banco

- [x] Escrever scripts SQL de criação, restrições e índices.
- [x] Inserir dados fictícios consistentes.
- [x] Preparar uma forma documentada de recriar a base de demonstração.
- [x] Verificar integridade referencial e restrições.

**Entrega:** scripts de estrutura e população.

**Conclusão:** o banco pode ser criado e populado em um ambiente vazio seguindo as instruções.

## 5. Implementar os cadastros

- [x] Implementar e verificar os fluxos básicos do cadastro de pacientes, incluindo exclusão com e sem vínculos, conforme relato do usuário.
- [x] Implementar em código os cadastros de profissionais e especialidades, com consulta, criação, alteração, inativação, reativação e exclusão.
- [x] Implementar em código a consulta, criação e remoção de vínculos entre profissionais e especialidades, incluindo tratamento de vínculos usados por agendamentos.
- [ ] Verificar os fluxos e erros dos cadastros de profissionais e especialidades e dos vínculos.
- [x] Criar e verificar o schema de consultórios: número inteiro entre 0 e 255 e descrição opcional com até 100 caracteres.
- [ ] Implementar e verificar repositório, serviço e rotas do cadastro de consultórios.
- [ ] Oferecer consulta, alteração, inativação e exclusão quando permitida.
- [ ] Validar dados obrigatórios, duplicidade e referências inexistentes.
- [x] Implementar no schema de pacientes a validação dos dígitos verificadores do CPF, formatos e sequências repetidas, sem serviço externo.
- [ ] Testar a validação de CPF com casos válidos e inválidos.
- [ ] Revisar os CPFs fictícios existentes para compatibilidade com a validação antes de usá-los nos testes da API, preservando a integridade dos vínculos e as migrações já aplicadas.
- [x] Implementar a validação e normalização da UF do CRM no cadastro de profissionais.
- [ ] Testar siglas de UF válidas e inválidas na API e aplicar a validação a outros campos de UF, caso sejam incluídos.
- [ ] Se municípios forem incluídos nos cadastros, definir fonte e identificadores padronizados, validar sua relação com a UF e testar as opções.
- [x] Testar manualmente as primeiras rotas de pacientes com dados fictícios no schema separado de testes, conforme relato do usuário.

**Entrega:** endpoints dos cadastros e consultas necessárias.

**Conclusão:** os fluxos de CRUD funcionam e os vínculos históricos são preservados.

## 6. Implementar a agenda

- [x] Criar e verificar os schemas iniciais de criação e resposta de agendamentos, incluindo limites, normalização e formato de data local. As regras de negócio dependem do serviço.
- [x] Verificar inserção e busca por código do repositório de agendamentos no MySQL exclusivo de testes; a listagem permanece sem verificação de integração.
- [ ] Concluir a verificação do serviço inicial de agendamento. Em 20/11/2026, testes em MySQL 9.6 isolado na porta 13327 e banco novo `bdii_test_agenda_e61a22b40609` verificaram duração, conflitos, cadastros inativos, vínculo, indisponibilidade, bloqueio, cancelamento, rollback e duas reservas concorrentes para cada recurso. A cobertura foi ampliada conforme o item seguinte; continuam pendentes outros cenários.
- [x] Ampliar testes de criação no MySQL isolado `bdii_test_agenda_083c32d68917`: disputas nas duas ordens com remoção de disponibilidade e criação de bloqueio; inativação de paciente, profissional, consultório e especialidade antes da reserva; durações de 1 e 1.440 minutos, valores fora do limite, passagem da meia-noite e lacuna de disponibilidade. Foram conferidas as gravações no banco. Outros tipos de alterações e concorrência em reagendamento continuam pendentes.
- [x] Implementar as rotas de criação e listagem de agendamentos, protegidas por autenticação, e verificar autoria pela sessão, validação e respostas de erro. As rotas foram exercitadas também com MySQL isolado; permanecem cenários adicionais a verificar.
- [x] Verificar manualmente GET e POST de agendamentos, conforme relato do usuário. A verificação de todos os erros e cenários concorrentes continua pendente.
- [ ] Concluir a verificação das rotas de situações, reagendamento e histórico. Em 20/11/2026, requisições ASGI com autenticação e MySQL isolado `bdii_test_agenda_87fff70f33b8` verificaram os fluxos, erros e histórico, inclusive rejeição de reagendamento conflitante. Teste do serviço verificou rollback quando a gravação do histórico falha. Permanecem cenários adicionais de limites e concorrência e testes pelo navegador.
- [ ] Implementar disponibilidade semanal e bloqueios excepcionais.
- [ ] Implementar agendamento e consulta da agenda.
- [ ] Implementar confirmação, cancelamento, realização e falta.
- [ ] Implementar reagendamento.

**Entrega:** fluxo de agenda acessível pela API.

**Conclusão:** é possível percorrer o ciclo da consulta respeitando as transições definidas.

## 7. Validar conflitos e preservar histórico

Esta etapa será desenvolvida junto com a agenda; as regras não ficam adiadas para depois dela.

- [ ] Impedir sobreposição para paciente, profissional e consultório.
- [ ] Validar disponibilidade e bloqueios considerando o intervalo completo.
- [ ] Permitir horários consecutivos e reutilização de horários cancelados.
- [ ] Registrar histórico de reagendamentos de forma consistente com a alteração.
- [ ] Testar limites de horário, cancelamentos e tentativas concorrentes de reserva.
- [ ] Complementar os testes automatizados com requisições manuais para conferir respostas e erros da API.

**Entrega:** regras de negócio implementadas e testes dos cenários relevantes.

**Conclusão:** operações inválidas são rejeitadas sem alterações parciais no banco.

## 8. Implementar acesso e interface

- [ ] Implementar login individual e proteção das operações.
- [ ] Vincular o usuário autenticado às operações que exigem autoria.
- [ ] Construir telas de cadastros, agenda e detalhes da consulta.
- [ ] Integrar frontend e API.
- [ ] Mostrar validações, estados vazios e erros de forma compreensível.
- [ ] Oferecer seleção de UF por nome e sigla e, quando houver município, opções correspondentes à UF, sem aceitar valor final livre.

**Entrega:** aplicação utilizável pelo navegador.

**Conclusão:** a recepção executa os fluxos principais pelas telas e a autoria não depende de um identificador livre enviado pelo cliente.

## 9. Construir os relatórios

- [ ] Verificar no navegador a área de histórico geral implementada com filtros de período, paciente, profissional, especialidade e situação e totais de realizadas, canceladas e faltas. A interface usa os dados das APIs existentes e calcula a filtragem no navegador; compilação concluída, verificação visual e funcional ainda pendente.
- [ ] Definir contagens, denominadores das taxas e tratamento das situações.
- [ ] Implementar agenda por dia e profissional.
- [ ] Implementar atendimentos por especialidade.
- [ ] Implementar taxas de cancelamento e falta por período.
- [ ] Documentar os SQLs com filtros, JOINs e agrupamentos.

**Entrega:** relatórios na interface e consultas explicadas.

**Conclusão:** resultados conferem com os dados fictícios, inclusive períodos sem registros.

## 10. Validar o sistema completo

- [ ] Percorrer os fluxos de ponta a ponta pelas telas.
- [ ] Corrigir falhas de integração e comportamento.
- [ ] Verificar instalação seguindo a documentação.
- [ ] Preparar dados e cenários estáveis para apresentação.

**Entrega:** versão pronta para demonstração.

**Conclusão:** os cenários de apresentação funcionam e a base pode ser restaurada para o ensaio seguinte.

## 11. Finalizar o artigo

- [ ] Consolidar introdução, problema, objetivo e definição do sistema.
- [ ] Inserir modelagem e dicionário atualizados.
- [ ] Explicar criação do banco, INSERT, SELECT com JOIN, UPDATE e DELETE.
- [ ] Descrever resultados, dificuldades e considerações finais.
- [ ] Revisar referências e formatação científica exigida pelo professor.
- [ ] Conferir coerência entre artigo, banco e sistema implementado.

**Entrega:** artigo revisado.

**Conclusão:** os itens do enunciado estão contemplados e os exemplos SQL correspondem à versão final.

## 12. Preparar a apresentação

- [ ] Montar slides e distribuir as falas.
- [ ] Preparar roteiro com cadastro, consulta, conflito, reagendamento, cancelamento e relatório.
- [ ] Demonstrar e explicar operações SQL no Workbench.
- [ ] Ensaiar no ambiente de apresentação e conferir softwares disponíveis.
- [ ] Manter cópia local dos scripts, documentos e dados fictícios.

**Entrega:** slides, roteiro e ambiente de demonstração preparado.

**Conclusão:** a equipe consegue apresentar e explicar o modelo e as operações sem depender de improviso.

## Cronograma sugerido

Planejamento elaborado em 29/10/2026. A data de apresentação indicada no enunciado, 23/11/2026, ainda depende de confirmação.

| Período | Foco |
|---|---|
| 29/10 a 03/11 | Requisitos, modelagem e preparação do ambiente |
| 04/11 a 10/11 | Banco, cadastros e agenda com regras e testes |
| 11/11 a 16/11 | Acesso, frontend, integração e relatórios |
| 17/11 a 20/11 | Validação completa e fechamento do artigo |
| 21/11 a 22/11 | Ensaio e margem para ajustes |

## Próxima ação

Em 20/11/2026, o teste `backend/tests/verificar_agendamentos.py` criou banco novo na instância MySQL exclusiva `tmp/mysql-agenda-validacao`, porta 13327, e preservou os dados; o servidor foi encerrado. O teste valida porta e diretório antes de criar qualquer banco. A dependência `tzdata`, já declarada em `backend/requirements.txt`, foi instalada no `.venv`. Requisições ASGI passaram pela autenticação, rotas e MySQL isolado; não foram testes pelo navegador. Ampliar os testes antes de considerar toda a concorrência concluída.

Em 18/11/2026, pacientes, profissionais, especialidades, consultórios e vínculos já possuem suas camadas implementadas. Disponibilidade possui schema, repositório e serviço. Foi acrescentada `listar_consultas_futuras` e a proteção transacional contra perda de cobertura de consultas agendadas ou confirmadas, futuras ou em andamento, ao alterar ou excluir faixas, conforme a regra no escopo. A próxima implementação é criar as rotas de disponibilidade e tratar o novo erro de conflito; o registro do router no `main.py` também permanece pendente. Nenhuma rota nem o `main.py` foi alterado nesta entrega. Foi acrescentada a dependência `tzdata` para os dados de fuso horário no Windows; atualizar o ambiente com as dependências do backend antes de usar a proteção.

Por solicitação do usuário, não foram executados testes nesta entrega. A implementação e as regras foram inspecionadas no diff, sem acessar MySQL. Permanecem pendentes testes dos serviços, cobertura de limites e concorrência, além da verificação completa dos cadastros ainda sem evidências. A existência do código não comprova funcionamento; confirmar servidor e banco exclusivo antes de testes que alterem dados. Bloqueios, usuários e autenticação, agendamentos e situações, reagendamento e histórico, relatórios e integração seguem pendentes.

Também falta conferir a instalação do backend em um ambiente novo seguindo o README. O backup local foi restaurado e conferido em schema separado conforme o [registro da conferência](conferencia-banco-local.md). Antes de fechar a etapa 2, conferir o diagrama com o dicionário e os fluxos/relatórios finais. O modelo Workbench está disponível localmente, mas não é versionado.

### Registro anterior: continuação do cadastro de profissionais

A listagem foi implementada e o usuário confirmou o retorno de profissionais fictícios pela API. A lista abaixo registra o planejamento anterior; os demais fluxos e vínculos já possuem código, mas ainda faltam evidências de verificação completa:

1. Consultar um profissional por CRM e UF, com resposta 404 quando não existir.
2. Cadastrar profissional usando o schema existente e tratar duplicidade de CRM e UF com resposta 409.
3. Alterar os dados do profissional, mantendo CRM e UF como identificadores.
4. Inativar e reativar o cadastro.
5. Excluir quando permitido; informar conflito e orientar a inativação quando houver vínculos que impeçam a exclusão.
6. Testar fluxos e erros, incluindo UF inválida, duração fora do limite, duplicidade e profissional inexistente. Antes de alterar dados, confirmar servidor e banco exclusivo de testes.
7. Implementar os vínculos com especialidades, preservando associações usadas por agendamentos.

O usuário pretende escrever o código, com acompanhamento e revisão. Disponibilidade e bloqueios serão tratados na etapa de agenda.

## Preparação inicial do backend — 16/11/2026

O usuário iniciou a API e conferiu a rota inicial no navegador e no Postman. Uma consulta de leitura, executada por um programa separado que usa a função de conexão, confirmou acesso ao schema clinica_restauracao_teste no MySQL 9.6.0, porta 3306. O usuário também verificou que os blocos de fechamento são executados após uma consulta inválida. A rota inicial ainda não acessa o banco; não foram verificados fluxos de cadastro nem instalação completa em um ambiente novo.

A organização do backend foi alterada para pastas por camada, com arquivos por funcionalidade. O usuário verificou criação, listagem, alteração, inativação e reativação de pacientes pela API no banco clinica_restauracao_teste. Também informou que a exclusão de paciente com agendamentos foi impedida e que a exclusão de paciente sem vínculos funcionou, e declarou concluída a verificação do cadastro de pacientes. Os CPFs fictícios do seed foram atualizados e a troca na base local foi confirmada pelo usuário; a execução do seed atualizado em uma base nova permanece pendente.

## Acompanhamento da modelagem — 30/10/2026

As dez tabelas foram desenhadas no Workbench e o arquivo foi inspecionado. A [revisão](revisao-modelagem.md) registra correções pendentes. A etapa 2 permanece aberta: faltam ajustes, restrições, dicionário de dados e validação final. Próxima ação: corrigir o modelo e conferir o SQL exportado.

## Verificação do banco — 05/11/2026

Migração 001 e seed executados em schema novo bdii_test_20261105_estrutura, em MySQL 9.6 temporário com diretório exclusivo tmp/mysql-validacao-20261105 e porta 13316. Instância encerrada ao final, dados de teste preservados localmente. Nenhum banco da porta 3306 foi acessado. Conferidos 10 tabelas e 14 CHECKs ativos; 23 casos inválidos rejeitados, múltiplos históricos, rollback após falha no histórico e exemplos JOIN/CRUD. Etapa 4 verificada em ambiente vazio; instalação no servidor de demonstração continua pendente. Não foram executados testes de serviço ou concorrência, pois a API ainda não existe.

## Exercícios no servidor local — 10/11/2026

Usuário criou o schema no Workbench e demonstrou dados da agenda, JOIN, histórico, UPDATE e INSERT/DELETE. Evidências e limites registrados na [conferência local](conferencia-banco-local.md). Criado backend/sql/seeds/conferencia_final.sql no formato dos exercícios salvos para conferir dez tabelas e quatorze CHECKs ativos. Resultados dessa conferência ainda pendentes; não marcar a verificação final local como concluída antes de recebê-los.

Na conferência posterior, a imagem mostrou as contagens de 2 pacientes, 3 agendamentos e 2 históricos e a lista de 14 CHECKs. O usuário confirmou os totais de tabelas e CHECKs ativos e informou a conferência das FKs, sem imagens desses totais ou das regras das FKs.

## Backup e restauração — 15/11/2026

Backup exportado pelo Workbench com mysqldump 9.6 e transação única; uma cópia sem o comando global GTID_PURGED foi importada no schema novo clinica_restauracao_teste. O usuário confirmou 10 tabelas, 2 pacientes, 3 agendamentos, 2 históricos e 14 CHECKs ativos. Detalhes e limites estão na [conferência local](conferencia-banco-local.md).
