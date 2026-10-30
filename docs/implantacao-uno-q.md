# Implantação e apresentação no Arduino UNO Q

## Plano

Usar um Arduino UNO Q como servidor local da demonstração, permitindo acesso pelo navegador dos celulares e notebooks da turma. A adoção definitiva depende de validar instalação, rede e desempenho no equipamento.

O desenvolvimento continua no computador. A implantação na placa preserva a arquitetura monolítica modular descrita em [arquitetura](arquitetura.md).

## Organização planejada

```text
Celulares e notebooks
        |
Roteador Wi-Fi local
        |
Arduino UNO Q
  - Frontend React compilado
  - API FastAPI
  - MySQL
```

- Servir os arquivos compilados do frontend; a demonstração não depende do servidor de desenvolvimento do Vite.
- Disponibilizar o acesso web pela rede local. Manter o banco acessível apenas aos componentes e acessos administrativos necessários, sem abrir a porta do MySQL para a turma.
- Instalar MySQL somente após confirmar disponibilidade e compatibilidade com a versão Debian/ARM da placa. Qualquer mudança de banco deve ser discutida antes de alterar o projeto.
- Usar dados fictícios e contas de demonstração, preservando a identificação individual das ações.

## Rede

Preferir um roteador próprio com Wi-Fi de 5 GHz, instalado na mesma sala, com capacidade para o número esperado de aparelhos. O tráfego entre navegador e servidor é local: não exige internet nem conexão móvel 5G.

Confirmar que os clientes conseguem se comunicar com o servidor e que o roteador não aplica isolamento entre eles. Um hotspot de celular é alternativa apenas depois de testar seus limites de conexões e comunicação local.

Reservar um endereço IP para a placa, registrar a URL e gerar um QR Code de acesso depois que a configuração estiver estável. Validar alcance e acesso em aparelhos reais.

## Validação antecipada

Fazer uma prova de viabilidade na preparação do ambiente, sem esperar a semana da apresentação:

- [ ] Conferir sistema operacional, alimentação, acesso remoto e conexão de rede da placa.
- [ ] Confirmar instalação e execução do MySQL e das dependências Python.
- [ ] Executar um endpoint FastAPI e uma consulta a um banco de teste.
- [ ] Acessar a aplicação de outro aparelho na mesma rede.

As imagens de uso ocioso de RAM, CPU e armazenamento não comprovam capacidade para acessos simultâneos.

## Validação final e apresentação

- [ ] Implantar a versão final do backend e o frontend compilado.
- [ ] Configurar inicialização dos serviços e conferir o funcionamento após reiniciar a placa.
- [ ] Aplicar estrutura do banco e dados fictícios de demonstração.
- [ ] Executar teste de carga progressivo, chegando a 30 a 50 usuários simulados como cenário inicial, ajustado ao tamanho real da turma.
- [ ] Incluir consultas e agendamentos concorrentes; medir latência, erros, CPU, memória e conexões ao banco.
- [ ] Registrar os resultados e ajustar limites de conexões e configuração conforme as medições. A quantidade de usuários suportada só será afirmada após esses testes.
- [ ] Testar celulares e notebooks reais, incluindo carregamento do frontend e login.
- [ ] Ensaiar com o roteador, a fonte e a placa que serão usados na sala.
- [ ] Preparar URL, QR Code, contas fictícias e procedimento de restauração dos dados.
- [ ] Manter uma alternativa de execução no notebook para falha de hardware ou rede.

Há duas placas disponíveis. Preparar a segunda como reserva é uma opção de contingência; ela não será tratada como réplica automática do banco. Qualquer uso como painel de consultório é uma expansão separada, ainda não incluída no escopo.

## Relação com as etapas

- Etapa 3: prova antecipada de viabilidade do ambiente.
- Etapa 10: implantação completa e testes de desempenho e integração na placa.
- Etapa 12: ensaio, acesso da turma e contingência.

## Referências

- [Debian Linux no UNO Q](https://docs.arduino.cc/tutorials/uno-q/debian-guide/).
- [Exemplo de servidor de intranet no UNO Q](https://blog.arduino.cc/2026/07/14/arduino-uno-q-intranet-web-server-helps-this-business-run/).
