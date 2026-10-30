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
│   └── modules/
│       ├── pacientes/
│       ├── profissionais/
│       ├── especialidades/
│       ├── consultorios/
│       ├── agenda/           # Disponibilidade, bloqueios e agendamentos
│       ├── usuarios/
│       └── relatorios/
├── sql/
│   ├── migrations/
│   └── seeds/
└── tests/
frontend/
└── src/
    └── features/             # Telas e componentes por funcionalidade
```

Cada módulo do backend pode conter `router.py`, `schemas.py`, `service.py` e `repository.py`. Criar esses arquivos conforme a necessidade, sem arquivos vazios ou abstrações sem uso. A organização do código acompanha funcionalidades; não exige um módulo para cada tabela.

## Transações e concorrência

O serviço controla o início e o término da transação. Repositórios participantes usam a mesma conexão e não confirmam alterações isoladamente.

Exemplo: reagendar exige validar o novo intervalo, atualizar o agendamento e inserir o histórico na mesma transação. Se uma etapa falhar, as alterações são desfeitas.

Uma transação, por si só, não impede duas reservas simultâneas do mesmo horário. A implementação deve definir uma estratégia de bloqueio ou serialização no MySQL e testá-la com requisições concorrentes.

## Por que essa arquitetura

- Uma única aplicação de backend simplifica instalação, execução, testes e apresentação.
- Módulos mantêm as funcionalidades organizadas conforme o sistema cresce.
- Camadas separam regras de negócio, HTTP e acesso ao banco.
- Um banco compartilhado facilita operações atômicas entre agendamentos e histórico.
- SQL explícito facilita relacionar a implementação às consultas exigidas no seminário.

## Relação com MVC

MVC e monólito descrevem aspectos diferentes. MVC separa Model, View e Controller; monólito descreve a unidade de execução e implantação. Um sistema pode usar ambos.

Neste projeto, React atende à apresentação, as rotas exercem um papel semelhante ao de controllers e serviços e repositórios explicitam a separação entre regras e persistência. Não é uma correspondência exata com MVC clássico.

## Detalhes ainda pendentes

O ambiente planejado de apresentação é um Arduino UNO Q com frontend compilado, API e MySQL, sujeito à validação técnica. Ver [plano de implantação](implantacao-uno-q.md) para rede, testes e contingência.

- Driver MySQL e estratégia de gerenciamento de conexões.
- Mecanismo de autenticação e armazenamento seguro de senhas.
- Estratégia de controle de concorrência nos agendamentos.
- Comandos e ferramentas para aplicar migrações e executar testes.

Esses pontos serão definidos durante a preparação e implementação, respeitando esta divisão de responsabilidades.
