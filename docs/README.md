# Documentação do projeto

Sistema de agendamento para uma clínica médica, desenvolvido do zero para o Seminário II de Banco de Dados.

- [Etapas do projeto](etapas-do-projeto.md): sequência de execução, entregas, critérios de conclusão e cronograma sugerido.
- [Escopo e decisões](escopo.md): funcionalidades aprovadas, regras de negócio e estrutura inicial do banco.
- [Arquitetura](arquitetura.md): organização do backend e frontend, responsabilidades das camadas e justificativa das escolhas.

## Situação atual

Estrutura SQL e dados fictícios foram verificados em instância exclusiva MySQL 9.6 em 05/11/2026. Pacientes, profissionais, especialidades, consultórios e vínculos possuem suas camadas implementadas; o usuário informou ter concluído a verificação de pacientes. Disponibilidade possui schema, repositório e serviço com bloqueio do profissional e proteção contra perda de cobertura de consultas existentes, conforme o escopo. As rotas de disponibilidade e seus testes continuam pendentes, assim como os demais módulos de agenda, autenticação, relatórios e frontend. Consulte as etapas para distinguir implementação de verificação; o schema sozinho não garante conflitos nem concorrência.

Os documentos devem ser atualizados conforme as etapas forem concluídas ou houver decisões novas.

- [Revisão da modelagem](revisao-modelagem.md): inspeção do arquivo Workbench e ajustes pendentes.
- [Guia do banco](banco-de-dados.md): decisões, criação, população, demonstração e testes.
- [Dicionário de dados](dicionario-de-dados.md): campos, tipos, chaves, relações e restrições.
- [Conferência do banco local](conferencia-banco-local.md): exercícios demonstrados no Workbench e limites das evidências disponíveis.
