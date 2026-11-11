# Banco de dados: criação, demonstração e validação

## Arquivos e fonte oficial

- `backend/sql/migrations/001_estrutura_inicial.sql`: estrutura executável das dez tabelas, restrições e índices.
- `backend/sql/seeds/001_demonstracao.sql`: dados fictícios, separados da estrutura.
- `backend/sql/exemplos.sql`: SELECT com JOIN, histórico, predicado de conflito e CRUD reversível.
- [Dicionário de dados](dicionario-de-dados.md): campos, tipos, chaves e limites.
- `docs/modelagem-exportada.sql`: exportação original de referência do Workbench; não inclui os ajustes da migração.
- `docs/banco_modelado.png`: diagrama disponível. A imagem não representa os CHECKs adicionais.

A migração não escolhe nem cria banco: usa o schema selecionado na conexão. Não contém DROP, IF NOT EXISTS nas tabelas ou desativação de FKs. Isso evita mascarar uma estrutura antiga incompatível. Aplicar uma única vez em schema vazio; se ocorrer falha, o DDL já concluído não será desfeito por ROLLBACK. Não executar o seed se a migração falhar. Preservar migrações aplicadas; futuras alterações entram em arquivos novos.

## Decisões da estrutura

MySQL mínimo 8.0.16, quando CHECK passou a ser efetivamente aplicado. InnoDB, utf8mb4 e collation explícita utf8mb4_0900_ai_ci. SQL em modo estrito para rejeitar valores fora da faixa em vez de ajustá-los silenciosamente.

As chaves naturais são CPF, CRM+UF, login e número do consultório. Especialidades têm código informado; agendamentos e históricos possuem códigos automáticos. Não se alteram chaves com vínculos: RESTRICT preserva referências. A FK tripla do agendamento garante que o médico tenha a especialidade escolhida.

Os 14 CHECKs validam: cinco campos ativo; duração positiva; dia 1–7; faixa semanal dentro de 00:00–24:00 e início menor que fim; bloqueio com duração positiva; consulta com duração positiva; cinco situações permitidas; intervalos antigo e novo válidos no histórico; mudança efetiva de horário.

Índices por paciente/início, médico/início e sala/início apoiam consultas de conflito. O histórico possui índice por agendamento/data/código. Índices aceleram buscas; não impedem sobreposições.

Reagendamento nesta versão muda somente início/fim, preservando paciente, profissional, especialidade e consultório. É a interpretação da regra 8 do escopo e do histórico desenhado. Mudanças desses vínculos exigirão nova decisão e ampliação do histórico antes da implementação.

## Executar pelo Workbench

1. Conectar ao servidor desejado e executar `SELECT @@hostname, @@port, VERSION(), DATABASE();`. Confirmar o destino. Nenhuma credencial pertence ao repositório.
2. Para uma instalação nova, criar um schema vazio com nome exclusivo, charset utf8mb4 e collation utf8mb4_0900_ai_ci; selecioná-lo como padrão. O nome sugerido da demonstração é clinica_agendamento, desde que não exista com dados.
3. Abrir e executar a migração 001. Conferir as dez tabelas e os 14 CHECKs com as consultas abaixo.
4. Executar o seed uma única vez. Ele usa transação; em erro, executar ROLLBACK na mesma sessão antes de continuar. Não usar opção de continuar ignorando erros.
5. Executar os exemplos e conferir a agenda de 09/11/2026. O seed contém duas consultas consecutivas, uma cancelada e dois históricos encadeados da consulta 1.

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE();
SELECT table_name, constraint_name, enforced
FROM information_schema.table_constraints
WHERE constraint_schema = DATABASE() AND constraint_type = 'CHECK';
```

Para recriar a demonstração, prefira um schema novo vazio e reaplique migração e seed. Não há script de exclusão automática. O seed usa documentos e registros deliberadamente fictícios, e a senha é um marcador inválido para autenticação.

## Testes de integração

O teste usa Python padrão e o executável mysql, sem dependências Python externas. Seleciona explicitamente host, porta, usuário e schema; exige nome bdii_test_* e recusa schema existente. Não limpa nem exclui dados. A senha, quando necessária, deve ser fornecida pelo ambiente MYSQL_PWD na sessão local, nunca em arquivos versionados ou argumentos de comando.

Exemplo PowerShell, com uma instância exclusiva de testes disponível:

```powershell
$env:BDII_TEST_HOST = '127.0.0.1'
$env:BDII_TEST_PORT = '13316'
$env:BDII_TEST_USER = 'root'
$env:BDII_TEST_DATABASE = 'bdii_test_nova_execucao'
python backend/tests/verificar_banco.py
```

O teste verifica criação, seed, CHECKs, FKs, unicidade, preservação de histórico, exemplos e rollback quando a escrita do histórico falha. O sucesso desse rollback comprova o mecanismo transacional SQL; não comprova um serviço de reagendamento, ainda inexistente.

## Regras que dependem do serviço

CHECK avalia a própria linha; não valida reservas entre linhas. Disponibilidade integral, bloqueios, cadastros ativos, conflitos, cancelamentos e transições serão coordenados pelo serviço, com a mesma conexão em todos os repositórios.

Estratégia planejada: na mesma transação, bloquear com SELECT ... FOR UPDATE as linhas do paciente, profissional e consultório, sempre nessa ordem. Todas as operações de agenda devem seguir esse protocolo. Edições de disponibilidade e bloqueios devem bloquear o mesmo profissional. Após obter os bloqueios, consultar conflitos usando leitura corrente (SELECT ... FOR UPDATE), validar disponibilidade e bloqueios e gravar. Isso serializa reservas que compartilham qualquer recurso; não basta um SELECT de conflitos anterior ao bloqueio. Tratar deadlock com rollback e repetição limitada da operação completa.

Sobreposição: `inicio_existente < fim_novo AND fim_existente > inicio_novo`, ignorando cancelados e, ao reagendar, a própria consulta. Horários consecutivos são permitidos. Atualização da consulta e INSERT de histórico devem estar na mesma transação e confirmar juntos.

Essa estratégia ainda precisa ser implementada e testada com duas conexões concorrentes. Também faltam os testes funcionais de disponibilidade, bloqueios, conflitos por recurso, cancelamentos e falhas no serviço. Inserções SQL diretas não ficam protegidas por esse protocolo da aplicação.

## Referências técnicas

- [MySQL: CHECK constraints](https://dev.mysql.com/doc/refman/8.0/en/create-table-check-constraints.html).
- [MySQL: foreign keys e índices de suporte](https://dev.mysql.com/doc/refman/8.0/en/create-table-foreign-keys.html).
