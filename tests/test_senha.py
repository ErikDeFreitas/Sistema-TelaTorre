from telatorre.senha import gerar_hash, senha_valida, verificar


def test_hash_confere():
    assert verificar("torre123", gerar_hash("torre123"))


def test_senha_errada():
    assert not verificar("outra", gerar_hash("torre123"))


def test_hash_nao_contem_senha():
    h = gerar_hash("torre123")
    assert "torre123" not in h
    assert h.startswith("pbkdf2_sha256$200000$")


def test_dois_hashes_diferentes_mesma_senha():
    assert gerar_hash("abcd") != gerar_hash("abcd")


def test_hash_invalido_ou_none_falha():
    assert not verificar("abcd", None)
    assert not verificar("abcd", "lixo")
    assert not verificar("abcd", "pbkdf2_sha256$x$zz$yy")


def test_senha_curta():
    assert senha_valida("abc") == "A senha precisa ter pelo menos 4 caracteres."
    assert senha_valida("abcd") is None
