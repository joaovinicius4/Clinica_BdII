from pydantic import BaseModel, Field, SecretStr, field_validator

class UsuarioDados(BaseModel):
    nome_usuario: str = Field(min_length=1, max_length=60)
    @field_validator("nome_usuario", mode="before")
    @classmethod
    def remover_espacos_nome(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

class UsuarioCriacao(UsuarioDados):
    login: str = Field(min_length=1, max_length=50)
    senha: SecretStr = Field(min_length=8, max_length=128, repr=False)
    @field_validator("login", mode="before")
    @classmethod
    def remover_espacos_login(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, valor):
        if not valor.get_secret_value().strip():
            raise ValueError("Senha não pode conter apenas espaços")
        return valor

class UsuarioResposta(BaseModel):
    login: str
    nome_usuario: str
    ativo: bool

class UsuarioNovaSenha(BaseModel):
    senha: SecretStr = Field(min_length=8, max_length=128, repr=False)

    @field_validator("senha")
    @classmethod
    def validar_senha(cls, valor):
        if not valor.get_secret_value().strip():
            raise ValueError("Senha não pode conter apenas espaços")
        return valor

class UsuarioTrocaSenha(UsuarioNovaSenha):
    senha_atual: SecretStr = Field(min_length=1, max_length=128, repr=False)

class UsuarioLogin(BaseModel):
    login: str = Field(min_length=1, max_length=50)
    senha: SecretStr = Field(min_length=1, max_length=128, repr=False)

    @field_validator("login", mode="before")
    @classmethod
    def remover_espacos_login(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor
