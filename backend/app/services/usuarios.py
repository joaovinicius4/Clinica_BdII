from mysql.connector import IntegrityError, errorcode
from argon2 import extract_parameters
from argon2.exceptions import InvalidHashError
from argon2.low_level import Type
from app.core.senhas import gerar_hash_senha, verificar_senha
from app.database.conexao import criar_conexao
from app.repositories.usuarios import (inserir_usuario, listar_usuarios, buscar_usuario,
alterar_nome_usuario, alterar_senha_usuario, alterar_situacao_usuario, bloquear_usuarios,
buscar_usuario_para_autenticacao, bloquear_usuario_para_autenticacao,
bloquear_credenciais_usuarios)
from app.schemas.usuarios import UsuarioResposta


class UsuarioDuplicadoError(Exception):
    pass
class UltimoUsuarioAtivoError(Exception):
    pass
class SenhaAtualIncorretaError(Exception):
    pass
class InicializacaoIndisponivelError(Exception):
    pass

def autenticar_usuario(login, senha):
    conexao = criar_conexao()
    try:
        usuario = buscar_usuario_para_autenticacao(conexao, login)
    finally:
        conexao.close()
    if usuario is None or not usuario["ativo"]:
        return None
    if not verificar_senha(senha, usuario["senha_hash"]):
        return None
    return (UsuarioResposta(login=usuario["login"], nome_usuario=usuario["nome_usuario"], ativo=True),
            usuario["senha_hash"])

def cadastrar_primeiro_usuario(usuario):
    senha_hash = gerar_hash_senha(usuario.senha.get_secret_value())
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        usuarios = bloquear_credenciais_usuarios(conexao)
        if any(
            u["login"] != "recepcao_demo" or u["senha_hash"] != "!SEM_LOGIN_DEMONSTRACAO!"
            for u in usuarios
        ):
            raise InicializacaoIndisponivelError()
        inserir_usuario(conexao, usuario.login, usuario.nome_usuario, senha_hash)
        conexao.commit()
        return UsuarioResposta(login=usuario.login, nome_usuario=usuario.nome_usuario, ativo=True)
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise UsuarioDuplicadoError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def cadastrar_usuario(usuario):
    senha_hash = gerar_hash_senha(usuario.senha.get_secret_value())
    conexao = criar_conexao()
    try:
        inserir_usuario(conexao, usuario.login, usuario.nome_usuario, senha_hash)
        conexao.commit()
        return UsuarioResposta(login=usuario.login, nome_usuario=usuario.nome_usuario, ativo=True)
    except IntegrityError as erro:
        conexao.rollback()
        if erro.errno == errorcode.ER_DUP_ENTRY:
            raise UsuarioDuplicadoError() from erro
        raise
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def consultar_usuarios():
    conexao = criar_conexao()
    try:
        return listar_usuarios(conexao)
    finally:
        conexao.close()

def consultar_usuario(login):
    conexao = criar_conexao()
    try:
        return buscar_usuario(conexao, login)
    finally:
        conexao.close()

def alterar_dados(login, dados):
    conexao = criar_conexao()
    try:
        alterar_nome_usuario(conexao, login, dados.nome_usuario)
        resultado = buscar_usuario(conexao, login)
        if resultado is None:
            conexao.rollback()
            return None
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def trocar_senha(login, dados):
    senha_hash = gerar_hash_senha(dados.senha.get_secret_value())
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        usuario = bloquear_usuario_para_autenticacao(conexao, login)
        if usuario is None or not usuario["ativo"]:
            conexao.rollback()
            return None
        if not verificar_senha(dados.senha_atual.get_secret_value(), usuario["senha_hash"]):
            raise SenhaAtualIncorretaError()
        alterar_senha_usuario(conexao, login, senha_hash)
        resultado = buscar_usuario(conexao, login)
        if resultado is None:
            conexao.rollback()
            return None
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def recuperar_senha_local(login, dados):
    """Recuperação administrativa local; não expor como rota HTTP."""
    senha_hash = gerar_hash_senha(dados.senha.get_secret_value())
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        usuario = bloquear_usuario_para_autenticacao(conexao, login)
        if usuario is None or not usuario["ativo"]:
            conexao.rollback()
            return None
        alterar_senha_usuario(conexao, usuario["login"], senha_hash)
        resultado = UsuarioResposta(login=usuario["login"], nome_usuario=usuario["nome_usuario"], ativo=True)
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def _tem_hash_argon2id(senha_hash):
    try:
        return extract_parameters(senha_hash).type == Type.ID
    except (InvalidHashError, ValueError):
        return False

def alterar_situacao(login, ativo):
    conexao = criar_conexao()
    try:
        conexao.start_transaction()
        usuarios = bloquear_usuarios(conexao)
        usuario = buscar_usuario(conexao, login)
        if usuario is None:
            conexao.rollback()
            return None
        if not ativo and usuario["ativo"]:
            capazes = [u for u in usuarios if u["ativo"] and _tem_hash_argon2id(u["senha_hash"])]
            if len(capazes) <= 1 and any(u["login"] == usuario["login"] for u in capazes):
                raise UltimoUsuarioAtivoError()
        alterar_situacao_usuario(conexao, login, ativo)
        resultado = buscar_usuario(conexao, login)
        conexao.commit()
        return resultado
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def inativar(login):
    return alterar_situacao(login, False)

def reativar(login):
    return alterar_situacao(login, True)
