"""Execute na pasta backend: python criar_primeiro_usuario.py"""
import getpass
import sys

from pydantic import ValidationError
from app.database.conexao import criar_conexao
from app.schemas.usuarios import UsuarioCriacao
from app.services.usuarios import (cadastrar_primeiro_usuario,
InicializacaoIndisponivelError, UsuarioDuplicadoError)


def main():
    if not sys.stdin.isatty():
        print("Execute este comando em um terminal interativo.")
        return 1

    conexao = criar_conexao()
    try:
        cursor = conexao.cursor()
        try:
            cursor.execute("SELECT @@hostname, @@port, DATABASE()")
            servidor, porta, banco = cursor.fetchone()
        finally:
            cursor.close()
    finally:
        conexao.close()

    print(f"Destino: servidor {servidor}, porta {porta}, banco {banco}")
    if input("Este é o banco correto? Digite SIM para continuar: ").strip() != "SIM":
        print("Operação cancelada.")
        return 1

    login = input("Login: ")
    nome = input("Nome: ")
    senha = getpass.getpass("Senha: ")
    confirmacao = getpass.getpass("Confirme a senha: ")
    if senha != confirmacao:
        print("As senhas não coincidem.")
        return 1
    try:
        usuario = UsuarioCriacao(login=login, nome_usuario=nome, senha=senha)
    except ValidationError:
        print("Dados inválidos. Confira o nome, o login e o tamanho da senha.")
        return 1
    try:
        cadastrar_primeiro_usuario(usuario)
    except InicializacaoIndisponivelError:
        print("Inicialização recusada: já existe um usuário além do demonstrativo sem login.")
        return 1
    except UsuarioDuplicadoError:
        print("Esse login já está cadastrado.")
        return 1
    print("Primeiro usuário criado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
