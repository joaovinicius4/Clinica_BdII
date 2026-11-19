import os
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from app.core.sessoes import COOKIE_SESSAO, criar_sessao, encerrar_sessao, usuario_atual, validar_origem
from app.schemas.usuarios import UsuarioLogin, UsuarioResposta
from app.services.usuarios import autenticar_usuario

router = APIRouter(prefix="/autenticacao", tags=["Autenticação"])


@router.post("/login", response_model=UsuarioResposta)
def login(dados: UsuarioLogin, request: Request, response: Response):
    validar_origem(request)
    resultado = autenticar_usuario(dados.login, dados.senha.get_secret_value())
    if resultado is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Login ou senha inválidos.")
    usuario, senha_hash = resultado
    encerrar_sessao(request.cookies.get(COOKIE_SESSAO))
    token = criar_sessao(usuario.login, senha_hash)
    response.set_cookie(
        key=COOKIE_SESSAO, value=token, httponly=True, samesite="strict",
        secure=os.getenv("BDII_COOKIE_SECURE", "false").lower() == "true", path="/",
    )
    return usuario

@router.get("/me", response_model=UsuarioResposta)
def eu(usuario: UsuarioResposta = Depends(usuario_atual)):
    return usuario

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, usuario: UsuarioResposta = Depends(usuario_atual)):
    encerrar_sessao(request.cookies.get(COOKIE_SESSAO))
    response.delete_cookie(key=COOKIE_SESSAO, path="/")
