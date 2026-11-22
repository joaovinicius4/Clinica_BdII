import hashlib
import os
import secrets
from threading import Lock

from fastapi import HTTPException, Request, status
from app.database.conexao import criar_conexao
from app.repositories.usuarios import buscar_usuario_para_autenticacao
from app.schemas.usuarios import UsuarioResposta

COOKIE_SESSAO = "bdii_sessao"
_sessoes = {}
_trava = Lock()


def validar_origem(request: Request):
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    origem = request.headers.get("origin")
    origens = {str(request.base_url).rstrip("/")}
    origens.update(
        valor.strip().rstrip("/")
        for valor in os.getenv("BDII_ORIGENS_PERMITIDAS", "").split(",")
        if valor.strip()
    )
    if request.headers.get("sec-fetch-site") == "cross-site" or (origem and origem not in origens):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Origem não permitida.")


def criar_sessao(login, senha_hash):
    token = secrets.token_urlsafe(32)
    resumo_hash = hashlib.sha256(senha_hash.encode("utf-8")).digest()
    with _trava:
        _sessoes[token] = (login, resumo_hash)
    return token


def encerrar_sessao(token):
    if token:
        with _trava:
            _sessoes.pop(token, None)


def usuario_atual(request: Request):
    validar_origem(request)
    token = request.cookies.get(COOKIE_SESSAO)
    with _trava:
        sessao = _sessoes.get(token)
    if sessao is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Faça login para continuar.")
    login, resumo_hash = sessao
    conexao = criar_conexao()
    try:
        usuario = buscar_usuario_para_autenticacao(conexao, login)
    finally:
        conexao.close()
    if (usuario is None or not usuario["ativo"] or not secrets.compare_digest(
        resumo_hash, hashlib.sha256(usuario["senha_hash"].encode("utf-8")).digest()
    )):
        encerrar_sessao(token)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sessão inválida.")
    return UsuarioResposta(login=usuario["login"], nome_usuario=usuario["nome_usuario"], ativo=True)
