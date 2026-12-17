"""Senha de alteração: guardada só como hash PBKDF2."""

import hashlib
import hmac
import secrets

ITERACOES = 200_000


def _derivar(senha: str, salt: bytes, iteracoes: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt, iteracoes)


def gerar_hash(senha: str) -> str:
    salt = secrets.token_bytes(16)
    return f"pbkdf2_sha256${ITERACOES}${salt.hex()}${_derivar(senha, salt, ITERACOES).hex()}"


def verificar(senha: str, hash_salvo: str | None) -> bool:
    if not hash_salvo:
        return False
    try:
        algoritmo, iteracoes, salt_hex, hash_hex = hash_salvo.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        calculado = _derivar(senha, bytes.fromhex(salt_hex), int(iteracoes))
        return hmac.compare_digest(calculado, bytes.fromhex(hash_hex))
    except ValueError:
        return False


def senha_valida(senha: str) -> str | None:
    if len(senha) < 4:
        return "A senha precisa ter pelo menos 4 caracteres."
    return None
