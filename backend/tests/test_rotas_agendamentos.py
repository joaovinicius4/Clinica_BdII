"""Testa as rotas por requisições ASGI, sem acessar o banco."""
import asyncio
import json
import unittest
from unittest.mock import patch

from app.core.sessoes import usuario_atual
from app.main import app
from app.schemas.usuarios import UsuarioResposta
from app.services.agendamentos import ConflitoAgendamentoError, HorarioInvalidoError


def requisicao(metodo, dados=None, caminho="/agendamentos", cookie=None, incluir_cabecalhos=False):
    corpo = json.dumps(dados).encode() if dados is not None else b""
    scope = {
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": metodo, "scheme": "http", "path": caminho,
        "raw_path": caminho.encode(), "query_string": b"",
        "headers": [(b"host", b"testserver"), (b"content-type", b"application/json")],
        "client": ("127.0.0.1", 1234), "server": ("testserver", 80),
    }
    if cookie:
        scope["headers"].append((b"cookie", cookie.encode()))
    mensagens = []
    async def executar():
        enviado = False
        async def receber():
            nonlocal enviado
            if not enviado:
                enviado = True
                return {"type": "http.request", "body": corpo, "more_body": False}
            await asyncio.Event().wait()
        async def enviar(mensagem):
            mensagens.append(mensagem)
        await app(scope, receber, enviar)
    asyncio.run(executar())
    status_code = next(m["status"] for m in mensagens if m["type"] == "http.response.start")
    resposta = b"".join(m.get("body", b"") for m in mensagens if m["type"] == "http.response.body")
    resultado = (status_code, json.loads(resposta) if resposta else None)
    if incluir_cabecalhos:
        cabecalhos = next(m["headers"] for m in mensagens if m["type"] == "http.response.start")
        return (*resultado, cabecalhos)
    return resultado


class RotasAgendamentosTest(unittest.TestCase):
    def setUp(self):
        self.dados = {
            "cpf_paciente": "12345678909", "crm": "123", "uf_crm": "SP",
            "codigo_especialidade": 1, "numero_consultorio": 1,
            "inicio_consulta": "2035-01-01T14:00:00",
        }
        self.resultado = {
            **self.dados, "codigo_agendamento": 1, "fim_consulta": "2035-01-01T14:30:00",
            "situacao": "agendado", "login_criador": "recepcao_teste",
        }

    def tearDown(self):
        app.dependency_overrides.clear()

    def autenticar(self):
        app.dependency_overrides[usuario_atual] = lambda: UsuarioResposta(
            login="recepcao_teste", nome_usuario="Operador Teste", ativo=True
        )

    def test_rotas_exigem_autenticacao(self):
        for metodo, dados in (("GET", None), ("POST", self.dados)):
            with self.subTest(metodo=metodo):
                self.assertEqual(requisicao(metodo, dados)[0], 401)

    def test_criacao_usa_autor_da_sessao(self):
        self.autenticar()
        with patch("app.routers.agendamentos.cadastrar_agendamento", return_value=self.resultado) as criar:
            status_code, resposta = requisicao("POST", self.dados)
        self.assertEqual(status_code, 201)
        self.assertEqual(resposta["login_criador"], "recepcao_teste")
        self.assertEqual(criar.call_args.args[1], "recepcao_teste")

    def test_nao_aceita_autor_no_corpo(self):
        self.autenticar()
        with patch("app.routers.agendamentos.cadastrar_agendamento") as criar:
            status_code, _ = requisicao("POST", self.dados | {"login_criador": "outra_pessoa"})
        self.assertEqual(status_code, 422)
        criar.assert_not_called()

    def test_listagem(self):
        self.autenticar()
        with patch("app.routers.agendamentos.consultar_agendamentos", return_value=[self.resultado]):
            status_code, resposta = requisicao("GET")
        self.assertEqual(status_code, 200)
        self.assertEqual(resposta[0]["codigo_agendamento"], 1)

    def test_erros_do_servico(self):
        self.autenticar()
        for erro, codigo in ((HorarioInvalidoError("Horário inválido."), 422),
                             (ConflitoAgendamentoError("Existe conflito."), 409)):
            with self.subTest(erro=erro), patch("app.routers.agendamentos.cadastrar_agendamento", side_effect=erro):
                status_code, resposta = requisicao("POST", self.dados)
                self.assertEqual(status_code, codigo)
                self.assertEqual(resposta["detail"], str(erro))

    def test_alteracoes_exigem_autenticacao(self):
        for acao in ("confirmar", "cancelar", "realizar", "falta", "reagendar"):
            dados = {"inicio_consulta": "2035-01-02T14:00:00"} if acao == "reagendar" else None
            with self.subTest(acao=acao):
                self.assertEqual(requisicao("PATCH", dados, f"/agendamentos/1/{acao}")[0], 401)

    def test_situacoes_e_reagendamento(self):
        self.autenticar()
        for acao, situacao in (("confirmar", "confirmado"), ("cancelar", "cancelado"),
                               ("realizar", "realizado"), ("falta", "falta")):
            with self.subTest(acao=acao), patch("app.routers.agendamentos.alterar_situacao", return_value=self.resultado) as alterar:
                self.assertEqual(requisicao("PATCH", caminho=f"/agendamentos/1/{acao}")[0], 200)
                alterar.assert_called_once_with(1, situacao)
        with patch("app.routers.agendamentos.reagendar", return_value=self.resultado) as alterar:
            self.assertEqual(requisicao("PATCH", {"inicio_consulta": "2035-01-02T14:00:00"}, "/agendamentos/1/reagendar")[0], 200)
            self.assertEqual(alterar.call_args.args[2], "recepcao_teste")


if __name__ == "__main__":
    unittest.main()
