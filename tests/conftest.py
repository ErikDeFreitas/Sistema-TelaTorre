import pytest


@pytest.fixture(autouse=True)
def dados_temporarios(tmp_path, monkeypatch):
    monkeypatch.setenv("TELATORRE_DADOS", str(tmp_path / "dados"))
    return tmp_path / "dados"
