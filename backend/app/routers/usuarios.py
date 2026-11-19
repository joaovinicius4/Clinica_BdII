from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from app.core.sessoes import COOKIE_SESSAO, encerrar_sessao, usuario_atual
from app.schemas.usuarios import UsuarioCriacao, UsuarioDados, UsuarioResposta, UsuarioTrocaSenha
from app.services.usuarios import (consultar_usuarios, consultar_usuario, cadastrar_usuario,
alterar_dados, trocar_senha, inativar, reativar, UsuarioDuplicadoError,
UltimoUsuarioAtivoError, SenhaAtualIncorretaError)

router = APIRouter(prefix="/usuarios", tags=["Usuários"])

@router.get("", response_model=list[UsuarioResposta])
def listar():
    return consultar_usuarios()

@router.post("", status_code=status.HTTP_201_CREATED, response_model=UsuarioResposta)
def criar(usuario: UsuarioCriacao):
    try:
        return cadastrar_usuario(usuario)
    except UsuarioDuplicadoError as erro:
        raise HTTPException(status_code=409, detail="Login já cadastrado.") from erro

@router.put("/minha-senha", status_code=status.HTTP_204_NO_CONTENT)
def atualizar_senha(dados: UsuarioTrocaSenha, request: Request, response: Response,
                    usuario: UsuarioResposta = Depends(usuario_atual)):
    try:
        resultado = trocar_senha(usuario.login, dados)
    except SenhaAtualIncorretaError as erro:
        raise HTTPException(status_code=400, detail="Senha atual incorreta.") from erro
    if resultado is None:
        raise HTTPException(status_code=401, detail="Usuário não está mais ativo.")
    encerrar_sessao(request.cookies.get(COOKIE_SESSAO))
    response.delete_cookie(key=COOKIE_SESSAO, path="/")

@router.get("/{login}", response_model=UsuarioResposta)
def obter(login: str):
    usuario = consultar_usuario(login)
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return usuario

@router.put("/{login}", response_model=UsuarioResposta)
def atualizar(login: str, dados: UsuarioDados):
    usuario = alterar_dados(login, dados)
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return usuario

@router.patch("/{login}/inativar", response_model=UsuarioResposta)
def inativar_cadastro(login: str):
    try:
        usuario = inativar(login)
    except UltimoUsuarioAtivoError as erro:
        raise HTTPException(status_code=409, detail="Não é possível inativar o último usuário com acesso.") from erro
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return usuario

@router.patch("/{login}/reativar", response_model=UsuarioResposta)
def reativar_cadastro(login: str):
    usuario = reativar(login)
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return usuario