# Orientações para agentes

## Contexto e documentação

Este repositório contém um sistema de agendamento de clínica para um seminário de Banco de Dados. O projeto começa do zero; a pasta externa `agendamento` não é sua base.

- Ao implementar funcionalidades ou alterar regras, consulte `docs/escopo.md`.
- Ao criar módulos, endpoints, persistência ou frontend, siga `docs/arquitetura.md`.
- Ao planejar trabalho ou concluir uma etapa, consulte e atualize `docs/etapas-do-projeto.md`. Marque apenas entregas verificadas.
- Registre decisões novas no documento correspondente e mantenha `docs/README.md` como índice.

## Implementação

- Use backend FastAPI em módulos e camadas, frontend React com TypeScript e Vite e banco MySQL.
- Mantenha HTTP nas rotas, regras de negócio nos serviços e SQL parametrizado nos repositórios. Crie arquivos e abstrações conforme a necessidade.
- Faça o serviço coordenar transações. Repositórios envolvidos na mesma operação compartilham conexão e não executam commits independentes.
- Proteja reservas contra concorrência; consultar conflitos antes de inserir não é suficiente para impedir reservas simultâneas.
- Versione alterações de estrutura em `backend/sql/migrations/` e dados fictícios em `backend/sql/seeds/`. Preserve migrações já aplicadas e acrescente novas alterações em arquivos novos.
- Use variáveis de ambiente para configurações e mantenha exemplos sem segredos em `.env.example`.
- Use somente dados fictícios nos exemplos, testes e demonstrações.

## Verificação e entrega

- Para regras de agenda, teste conflitos de paciente, profissional e sala, horários consecutivos, cancelamentos, disponibilidade, bloqueios e concorrência.
- Para reagendamento, verifique atomicidade entre atualização e histórico, incluindo falhas.
- Execute testes de integração em banco exclusivo para testes; confirme o destino antes de recriar ou limpar dados.
- Quando houver código, use os comandos definidos nas configurações e documente instalação e execução. Enquanto eles não existirem, trate comandos como planejamento, não como verificação concluída.
- Ao concluir uma mudança, informe o que foi feito, como foi verificado e as pendências relevantes. Explique escolhas técnicas de forma que a equipe consiga apresentá-las no seminário.
