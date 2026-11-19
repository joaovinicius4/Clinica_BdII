"""Recuperação administrativa local: python recuperar_senha.py"""
import getpass
import sys
import warnings

from pydantic import ValidationError
from app.database.conexao import criar_conexao
from app.schemas.usuarios import UsuarioNovaSenha
from app.services.usuarios import recuperar_senha_local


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
    login = input("Login do usuário: ").strip()
    if not login or len(login) > 50:
        print("Login inválido.")
        return 1
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            senha = getpass.getpass("Nova senha: ")
            confirmacao = getpass.getpass("Confirme a nova senha: ")
    except getpass.GetPassWarning:
        print("Não foi possível ocultar a senha neste terminal. Operação cancelada.")
        return 1
    if senha != confirmacao:
        print("As senhas não coincidem.")
        return 1
    try:
        dados = UsuarioNovaSenha(senha=senha)
    except ValidationError:
        print("Senha inválida. Use de 8 a 128 caracteres e não use apenas espaços.")
        return 1
    if recuperar_senha_local(login, dados) is None:
        print("Usuário não encontrado ou inativo; nenhuma senha foi alterada.")
        return 1
    print("Senha recuperada. O usuário deve entrar novamente.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
