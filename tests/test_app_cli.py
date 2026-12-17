import logging

from telatorre import app, caminhos, registro
from telatorre.modelo import Config, carregar_config, salvar_config
from telatorre.senha import gerar_hash


def test_redefinir_senha_apaga_hash(capsys):
    salvar_config(Config([], [], None, senha_hash=gerar_hash("abcd")), caminhos.caminho_config())
    assert app.main(["redefinir-senha"]) == 0
    assert carregar_config(caminhos.caminho_config()).senha_hash is None
    assert "Senha apagada" in capsys.readouterr().out


def test_redefinir_senha_sem_config(capsys):
    assert app.main(["redefinir-senha"]) == 0


def test_argumento_desconhecido(capsys):
    assert app.main(["voar"]) == 2
    assert "instalar" in capsys.readouterr().out


def test_log_cria_arquivo(tmp_path):
    registro.configurar_log(tmp_path)
    logging.getLogger("telatorre.teste").info("olá")
    for h in logging.getLogger("telatorre").handlers:
        h.flush()
    assert "olá" in (tmp_path / "telatorre.log").read_text(encoding="utf-8")
    registro.remover_log()


def test_sincronizar_senha_le_do_disco():
    from telatorre.ui.aplicacao import sincronizar_senha

    em_memoria = Config([], [], None, senha_hash=gerar_hash("velha"))
    salvar_config(Config([], [], None, senha_hash=None), caminhos.caminho_config())
    sincronizar_senha(em_memoria, caminhos.caminho_config())
    assert em_memoria.senha_hash is None


def test_apos_atualizar_abre_a_interface_esperando_a_antiga(monkeypatch):
    import telatorre.ui.aplicacao as aplicacao

    chamadas = []
    monkeypatch.setattr(aplicacao, "executar", lambda apos_atualizar=False: chamadas.append(apos_atualizar) or 0)
    assert app.main(["--apos-atualizar"]) == 0
    assert app.main([]) == 0
    assert chamadas == [True, False]


def test_aguardar_instancia_sair():
    from telatorre.ui.aplicacao import aguardar_instancia_sair

    relogio = [0.0]
    respostas = iter([True, True, False])
    assert aguardar_instancia_sair(lambda: next(respostas), lambda s: relogio.__setitem__(0, relogio[0] + s),
                                   lambda: relogio[0], limite_s=15)
    relogio[0] = 0.0
    assert not aguardar_instancia_sair(lambda: True, lambda s: relogio.__setitem__(0, relogio[0] + s),
                                       lambda: relogio[0], limite_s=15)
    assert relogio[0] >= 15
