# Atualizador automático — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. **Sem commit** (regra do usuário: só em "Salvar versão").

**Goal:** O TelaTorre.exe procura Releases novas no GitHub, mostra uma barra de progresso, troca o próprio exe e reinicia sem derrubar a parede.

**Architecture:** Núcleo `telatorre/atualizador.py` (portado do `tcm_ui/atualizador.py`, sem Qt) + interface `telatorre/ui/atualizacao.py` (QObject com threads, sinais e a janelinha de progresso), ligada ao `Controlador`.

**Tech Stack:** Python 3.13, urllib/ssl/hashlib, PySide6, pytest.

**Spec:** `docs/superpowers/specs/2026-12-17-atualizador-design.md`

## Global Constraints
- Repositório: `ErikDeFreitas/Sistema-TelaTorre`; ativos `TelaTorre.exe` e `TelaTorre.exe.sha256`.
- Hosts permitidos: api.github.com, github.com, objects.githubusercontent.com, release-assets.githubusercontent.com, github-releases.githubusercontent.com; só https.
- Tamanho do exe: 5 MB a 300 MB; começa com `MZ`; SHA-256 confere.
- Intervalo padrão 6 h (1–168); automático ligado por padrão.
- Novo processo recebe `--apos-atualizar` e espera até 15 s a instância antiga sair.
- Textos em português; sem dependência nova.

## Review Focus
- Config antiga sem os campos novos carrega com os padrões.
- Release draft/prerelease/igual/menor não atualiza; Release sem `.sha256` é erro, não atualização silenciosa.
- Hash errado, arquivo curto ou não-`MZ`: arquivo `.novo` apagado, programa continua.
- Segunda troca falha: exe original restaurado.
- Novo processo não morre por achar a instância antiga ainda escutando.

---

### Task 1: Núcleo `telatorre/atualizador.py`
**Files:** Create `telatorre/atualizador.py`; Test `tests/test_atualizador.py`. Modify `telatorre/__init__.py` (`REPOSITORIO`, `NOME_EXE`).

**Produces:** `ErroAtualizacao`, `versao_tupla(str)->tuple`, `buscar_atualizacao(repo, nome_exe, versao_atual)->dict|None` (`versao,url_exe,url_sha,tamanho`), `baixar_e_verificar(info, destino, progresso=None)`, `aplicar_e_reiniciar(novo, atual=None, reiniciar=True)` (reinicia com `--apos-atualizar`), `limpar_temporarios(atual=None)`, `hora_de_verificar(agora, ultima, intervalo_h)->bool`.

Tests (monkeypatch `_abrir` com respostas falsas): versão maior → info; igual/menor/draft/prerelease → None; 404 → None; sem `.sha256` → erro; repositório inválido → erro; download ok grava e chama progresso; hash errado / curto / sem MZ → erro e arquivo apagado; host fora da lista → erro; aplicar troca e deixa `.antigo`; falha na segunda troca restaura; limpar remove `.antigo/.novo`; `hora_de_verificar` (None → True; antes do intervalo → False; depois → True).

### Task 2: Ajustes e argumento `--apos-atualizar`
**Files:** Modify `telatorre/modelo.py` (`Ajustes.atualizar_automatico: bool = True`, `Ajustes.intervalo_atualizacao_h: int = 6`), `telatorre/app.py` (`--apos-atualizar` → `executar(apos_atualizar=True)`), `telatorre/ui/aplicacao.py` (`aguardar_instancia_sair(existe: Callable[[],bool], espera, limite_s=15)->bool`). Tests em `test_modelo.py`, `test_app_cli.py`.

Tests: config antiga sem campos → padrões; ida e volta JSON mantém valores; `main(["--apos-atualizar"])` chama executar com flag (monkeypatch); `aguardar_instancia_sair` retorna True quando `existe` vira False, False após limite (relógio falso).

### Task 3: Interface e ligação
**Files:** Create `telatorre/ui/atualizacao.py` (`DialogoAtualizacao`, `Atualizacao(QObject)`); Modify `aplicacao.py` (cria `Atualizacao`, timer de 10 min chamando `verificar_se_hora`, `preparar_saida()` salva estado e para observador), `bandeja.py` (item "Procurar atualização agora…"), `janela_config.py` (aba Ajustes: caixa "Procurar atualizações automaticamente" + intervalo em horas). Test `tests/test_atualizacao_ui.py`.

Tests (sem rede, com funções falsas injetadas): automático desligado → não busca; manutenção/config aberta → adia; achou → abre diálogo e baixa; progresso atualiza barra; falha fecha diálogo e registra; manual "em dia" informa.

### Task 4: Exe e verificação real
- `scripts/gerar_exe.ps1` → suíte verde, exe gerado.
- Pasta temporária: exe A rodando com um site aberto; exe B com `--apos-atualizar` espera A sair (A encerrado), sobe e retoma a janela sem reabrir.
- Consulta real a `api.github.com/repos/ErikDeFreitas/Sistema-TelaTorre/releases/latest` responde sem quebrar (None enquanto não há Release publicada).
- O fluxo completo baixar→trocar→reiniciar contra uma Release real só é possível depois de publicar duas versões com atualizador: fica para o usuário confirmar na torre.
