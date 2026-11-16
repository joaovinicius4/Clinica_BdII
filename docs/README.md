# Documentação do projeto

Sistema de agendamento para uma clínica médica, desenvolvido do zero para o Seminário II de Banco de Dados.

- [Etapas do projeto](etapas-do-projeto.md): sequência de execução, entregas, critérios de conclusão e cronograma sugerido.
- [Escopo e decisões](escopo.md): funcionalidades aprovadas, regras de negócio e estrutura inicial do banco.
- [Arquitetura](arquitetura.md): organização do backend e frontend, responsabilidades das camadas e justificativa das escolhas.

## Situação atual

Estrutura SQL e dados fictícios foram verificados em instância exclusiva MySQL 9.6 em 05/11/2026. A API de pacientes possui criação, consultas, alteração, inativação, reativação e exclusão; o usuário informou ter concluído a verificação do cadastro. Os demais cadastros, a agenda e o frontend ainda estão pendentes. Regras de conflito e concorrência serão implementadas no serviço; não estão garantidas apenas pelo schema.

Os documentos devem ser atualizados conforme as etapas forem concluídas ou houver decisões novas.

- [Revisão da modelagem](revisao-modelagem.md): inspeção do arquivo Workbench e ajustes pendentes.
- [Guia do banco](banco-de-dados.md): decisões, criação, população, demonstração e testes.
- [Dicionário de dados](dicionario-de-dados.md): campos, tipos, chaves, relações e restrições.
- [Conferência do banco local](conferencia-banco-local.md): exercícios demonstrados no Workbench e limites das evidências disponíveis.
