# Arquitetura do projeto

Decisão aprovada: backend monolítico modular, organizado em camadas, com frontend separado.

## Tecnologias

- Backend: Python e FastAPI.
- Frontend: React, TypeScript e Vite.
- Banco de dados: MySQL.
- Administração e demonstração de SQL: MySQL Workbench.
- Persistência: SQL explícito e parametrizado nos repositórios.

## Organização geral

```text
Frontend React
      |
      | HTTP / JSON
      v
Rotas FastAPI
      |
      v
Serviços
      |
      v
Repositórios
      |
      v
MySQL
```

O backend é uma única aplicação FastAPI. Seus módulos compartilham o banco e são executados e implantados juntos. O frontend é um projeto separado que consome a API; essa separação não transforma os módulos do backend em microsserviços.

## Testes da API com Postman

O Postman poderá atuar como cliente HTTP para testar as rotas FastAPI quando elas forem implementadas. Ele envia requisições à API e apresenta as respostas; não acessa diretamente o MySQL neste fluxo e não substitui o MySQL Workbench para executar ou demonstrar SQL.

```text
Postman → HTTP / JSON → FastAPI → serviços → repositórios → MySQL
```

Por exemplo, uma futura consulta de pacientes pode usar `GET /pacientes`; uma criação pode usar `POST /agendamentos` com dados em JSON. Os caminhos e campos definitivos serão definidos na implementação. Para testar manualmente, a equipe poderá escrever o JSON no corpo da requisição no Postman, seguindo os campos exigidos pela API. No sistema pronto, o frontend normalmente construirá esses dados a partir das informações preenchidas nas telas.

O Postman é opcional: a documentação interativa do FastAPI também pode apoiar os primeiros testes. Usar somente dados fictícios, proteger tokens e credenciais e verificar alterações em um banco exclusivo de testes. Os testes manuais complementam, mas não substituem, testes automatizados de integração, transações e concorrência.

## Responsabilidades das camadas

| Parte | Responsabilidade |
|---|---|
| Frontend | Exibir telas, receber ações e consumir a API |
| Rotas | Receber requisições, identificar o usuário, chamar serviços e produzir respostas HTTP |
| Schemas | Validar e representar os dados de entrada e saída |
| Serviços | Aplicar regras de negócio e coordenar transações |
| Repositórios | Executar SQL parametrizado e mapear resultados |
| Banco | Armazenar dados e garantir restrições de integridade |

As rotas não executam SQL. Os repositórios não decidem regras de negócio nem produzem respostas HTTP. A validação no frontend melhora a experiência, mas a API também valida os dados e as regras.

## Estrutura planejada

```text
docs/
backend/
├── app/
│   ├── main.py
│   ├── core/                 # Configuração e segurança
│   ├── database/             # Conexões e suporte a transações
│   ├── routers/              # Rotas por funcionalidade
│   ├── schemas/              # Dados de entrada e saída
│   ├── services/             # Regras e transações
│   └── repositories/         # Acesso ao banco por funcionalidade
├── sql/
│   ├── migrations/
│   └── seeds/
└── tests/
frontend/
└── src/
    └── features/             # Telas e componentes por funcionalidade
```

O backend é organizado por camada; dentro de cada pasta, os arquivos acompanham funcionalidades, como `pacientes.py` e `agenda.py`. Criar arquivos conforme a necessidade, sem arquivos vazios ou abstrações sem uso. Não é necessário criar um arquivo para cada tabela.

## Transações e concorrência

O serviço controla o início e o término da transação. Repositórios participantes usam a mesma conexão e não confirmam alterações isoladamente.

Exemplo: reagendar exige validar o novo intervalo, atualizar o agendamento e inserir o histórico na mesma transação. Se uma etapa falhar, as alterações são desfeitas.

Uma transação, por si só, não impede duas reservas simultâneas do mesmo horário. A implementação deve definir uma estratégia de bloqueio ou serialização no MySQL e testá-la com requisições concorrentes.

Na criação, o serviço bloqueia, nessa ordem, profissional, paciente, consultório, especialidade e vínculo antes de consultar conflitos e gravar. O reagendamento segue a mesma ordem e depois bloqueia o agendamento; a alteração de situação bloqueia primeiro o profissional e depois o agendamento. Essas operações usam a mesma conexão até o commit ou rollback. Reagendamento e alteração de situação usam `READ COMMITTED` para que as leituras depois da espera pelos bloqueios reflitam alterações já confirmadas. Os caminhos futuros de escrita devem respeitar o protocolo; testes adicionais de concorrência ainda são necessários.

## Por que essa arquitetura

- Uma única aplicação de backend simplifica instalação, execução, testes e apresentação.
- Arquivos por funcionalidade dentro de cada camada mantêm o código organizado conforme o sistema cresce.
- Camadas separam regras de negócio, HTTP e acesso ao banco.
- Um banco compartilhado facilita operações atômicas entre agendamentos e histórico.
- SQL explícito facilita relacionar a implementação às consultas exigidas no seminário.

## Relação com MVC

MVC e monólito descrevem aspectos diferentes. MVC separa Model, View e Controller; monólito descreve a unidade de execução e implantação. Um sistema pode usar ambos.

Neste projeto, React atende à apresentação, as rotas exercem um papel semelhante ao de controllers e serviços e repositórios explicitam a separação entre regras e persistência. Não é uma correspondência exata com MVC clássico.

## Detalhes ainda pendentes

- Driver MySQL e estratégia de gerenciamento de conexões.
- Mecanismo de autenticação e armazenamento seguro de senhas.
- Estratégia de controle de concorrência nos agendamentos.
- Comandos e ferramentas para aplicar migrações e executar testes.

Esses pontos serão definidos durante a preparação e implementação, respeitando esta divisão de responsabilidades.
