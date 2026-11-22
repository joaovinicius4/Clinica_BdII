from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from argon2.low_level import Type


codificador = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1, type=Type.ID)


def gerar_hash_senha(senha: str) -> str:
    return codificador.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return codificador.verify(senha_hash, senha)
    except (InvalidHashError, VerifyMismatchError):
        return False
