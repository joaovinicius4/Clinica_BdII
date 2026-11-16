# Sistema de agendamento de clínica

Projeto para o seminário de Banco de Dados. A estrutura do banco e os dados fictícios estão disponíveis. O backend possui uma rota inicial e um teste de conexão MySQL; os cadastros, a agenda e o frontend ainda serão implementados.

## Preparar o banco

**Pré-requisitos:** MySQL Server 8.0.16 ou superior, MySQL Workbench e uma conexão com permissão para criar um schema e suas tabelas. O banco foi verificado anteriormente em MySQL 9.6.

1. Baixe ou clone este repositório. Abra o MySQL Workbench e conecte-se ao seu servidor MySQL.
2. Execute a consulta abaixo e confirme que está no servidor e na porta desejados:

   ```sql
   SELECT @@hostname AS servidor, @@port AS porta, VERSION() AS versao;
   ```

3. Crie um **schema novo e vazio** no Workbench, por exemplo `clinica_agendamento`, com charset `utf8mb4` e collation `utf8mb4_0900_ai_ci`. Se já existir um schema com esse nome, escolha outro nome livre; não apague nem sobrescreva uma base existente.
4. Na lista **SCHEMAS**, clique duas vezes no novo schema para selecioná-lo como padrão. Confirme o nome executando `SELECT DATABASE();`.
5. Abra [001_estrutura_inicial.sql](backend/sql/migrations/001_estrutura_inicial.sql) no Workbench e execute o arquivo inteiro uma única vez. Confira o painel de resultados: se houver erro, pare e corrija antes de continuar. A criação de tabelas já concluída não é desfeita por `ROLLBACK`.
6. Com o mesmo schema selecionado, abra [001_demonstracao.sql](backend/sql/seeds/001_demonstracao.sql) e execute o arquivo inteiro uma única vez. Ele insere somente dados fictícios. Se houver erro, execute `ROLLBACK;` na mesma sessão antes de investigar.
7. Confira a população executando:

   ```sql
   SELECT (SELECT COUNT(*) FROM pacientes) AS pacientes,
          (SELECT COUNT(*) FROM agendamentos) AS agendamentos,
          (SELECT COUNT(*) FROM historico_reagendamentos) AS historicos;
   ```

   Em uma base recém-populada pelo seed, o resultado esperado é **2 pacientes, 3 agendamentos e 2 históricos**.

Os demais arquivos em `backend/sql/seeds/` são exercícios e consultas de conferência: não devem ser executados automaticamente como parte da população. Algumas consultas usam explicitamente o nome `clinica_agendamento`; confira e adapte o destino antes de executá-las. O arquivo [exemplos.sql](backend/sql/exemplos.sql) também reúne consultas e exemplos de operações para estudo.

Para detalhes das restrições, criação e testes, consulte o [guia do banco](docs/banco-de-dados.md). Os demais documentos estão no [índice da documentação](docs/README.md).

## Executar o backend

**Pré-requisitos:** Python (o ambiente local foi usado com Python 3.14), MySQL em execução e um banco do projeto já preparado conforme a seção anterior.

No Prompt de Comando, na pasta do projeto, crie e ative um ambiente virtual e instale as dependências:

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r backend\requirements.txt
```

Crie um arquivo `.env` na raiz usando [.env.example](.env.example) como referência. Preencha as variáveis `BDII_DB_*` com o endereço, a porta, o usuário, a senha e o nome do banco local. O `.env` contém credenciais e é ignorado pelo Git; não o compartilhe. Variáveis já definidas no terminal têm prioridade sobre os valores do arquivo.

Para testar a conexão com uma consulta de leitura:

```cmd
python -m backend.testar_conexao
```

Confira se o nome do banco e a porta exibidos correspondem ao destino esperado. Para iniciar a API:

```cmd
cd backend
uvicorn app.main:app --reload
```

Abra `http://127.0.0.1:8000/` no navegador ou envie uma requisição GET pelo Postman. A rota inicial retorna uma mensagem e ainda não consulta o banco. Para parar a API, pressione Ctrl+C no terminal.
