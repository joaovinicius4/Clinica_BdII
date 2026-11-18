import re

def normalizar_telefone(valor):
    if not isinstance(valor, str):
        return valor
    telefone = valor.strip()
    if not re.fullmatch(r"\+?[0-9(). -]+", telefone):
        raise ValueError("Telefone deve conter dígitos e apenas separadores usuais")
    # O limite do campo será aplicado aos dígitos, depois da normalização.
    return re.sub(r"[^0-9]", "", telefone)
