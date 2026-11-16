# Documentação do projeto

Sistema de agendamento para uma clínica médica, desenvolvido do zero para o Seminário II de Banco de Dados.

- [Etapas do projeto](etapas-do-projeto.md): sequência de execução, entregas, critérios de conclusão e cronograma sugerido.
- [Escopo e decisões](escopo.md): funcionalidades aprovadas, regras de negócio e estrutura inicial do banco.
- [Arquitetura](arquitetura.md): organização do backend e frontend, responsabilidades das camadas e justificativa das escolhas.

## Situação atual

Estrutura SQL e dados fictícios preparados e verificados em instância exclusiva MySQL 9.6 em 05/11/2026. A API inicial responde a uma rota e uma consulta separada confirmou a conexão MySQL local; cadastros, agenda e frontend ainda não foram implementados. Regras de conflito e concorrência serão implementadas no serviço; não estão garantidas apenas pelo schema.

Os documentos devem ser atualizados conforme as etapas forem concluídas ou houver decisões novas.

- [Revisão da modelagem](revisao-modelagem.md): inspeção do arquivo Workbench e ajustes pendentes.
- [Guia do banco](banco-de-dados.md): decisões, criação, população, demonstração e testes.
- [Dicionário de dados](dicionario-de-dados.md): campos, tipos, chaves, relações e restrições.
- [Conferência do banco local](conferencia-banco-local.md): exercícios demonstrados no Workbench e limites das evidências disponíveis.
