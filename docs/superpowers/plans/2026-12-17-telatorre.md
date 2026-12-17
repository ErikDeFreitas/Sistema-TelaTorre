# TelaTorre: plano de construção

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Um `TelaTorre.exe` que abre cada site/programa na sua zona da parede de 8 painéis (2 monitores
3840×2160) e os mantém lá sozinho, com layouts editáveis protegidos por senha.

**Architecture:** O núcleo é puro e testável: o modelo (`modelo.py`), a geometria da parede (`parede.py`) e o
vigia (`vigia.py`), que só falam com o Windows por uma interface `Sistema`. A implementação real
(`sistema_windows.py`, sobre `janelas.py` e `processos.py`) usa pywin32/ctypes/psutil. A interface PySide6
(bandeja + janela de configuração) roda o vigia num `QTimer` na thread principal.

**Tech Stack:** Python 3.13, PySide6, pywin32, psutil, pytest, PyInstaller.

**Spec:** `docs/superpowers/specs/2026-12-16-telatorre-design.md`

## Global Constraints

- **Nunca commit, push, tag ou release** sem o usuário dizer "Salvar versão". Os passos "Sem commit" abaixo
  substituem os commits da skill. Subagentes também não commitam.
- Windows 10/11; pixels reais sempre (processo DPI-aware Per-Monitor V2 antes de criar o `QApplication`).
- Navegador padrão `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`, configurável.
- Site abre com `--app=URL` e `--user-data-dir=<dados>\perfis\<perfil>`; perfil padrão = domínio do URL.
- Padrões: vigia 5 s; travada 60 s; recuo após movimento manual 120 s; manutenção 15 min; "sempre no
  topo" desligado.
- Dados: exe empacotado → `<pasta do exe>\dados\`; em desenvolvimento → `<raiz do projeto>\dados-dev\`;
  variável `TELATORRE_DADOS` sobrepõe os dois (usada nos testes). Dentro: `config.json`, `estado.json`,
  `perfis\`, `logs\`.
- JSON com campo `"versao": 1`.
- Textos da interface em português.
- Nunca tocar janelas que o TelaTorre não abriu nem adotou.

## Review Focus

1. **Parede diferente da configurada** (monitor desligado, resolução trocada): o vigia pausa e não move
   nada. Teste: `test_parede_nao_confere_pausa_sem_mexer` (Tarefa 5).
2. **Site ou programa que demora a abrir a janela** (Edge frio leva 10–20 s): não abrir uma segunda cópia
   antes do tempo de abertura (60 s). Teste: `test_nao_reabre_enquanto_abrindo` (Tarefa 5).
3. **Caminho do programa errado / programa que fecha logo ao abrir:** nada de laço; espera crescente e o
   TelaTorre não cai. Testes: `test_backoff_cresce_quando_cai_logo` e `test_falha_ao_abrir_nao_derruba`
   (Tarefa 5).
4. **`config.json` corrompido ou apagado:** o programa sobe com a configuração padrão e guarda o arquivo
   ruim como `config.json.corrompido-<data>`. Teste: `test_config_corrompido_vira_padrao` (Tarefa 1).
5. **Dois sites com o mesmo perfil** (um processo do Edge para as duas janelas): cada zona pega uma janela
   diferente e fechar uma não fecha a outra. Testes: `test_mesmo_perfil_duas_janelas_distintas` (Tarefa 5)
   e `test_encontrar_janela_ignora_ja_tomadas` (Tarefa 7).

---

## Estrutura de arquivos

```
telatorre/
  __init__.py          VERSAO = "0.1.0"
  caminhos.py          pastas de dados
  modelo.py            dataclasses + carregar/salvar config
  parede.py            numeração dos painéis, validação e retângulo das zonas
  senha.py             hash e verificação
  estado.py            estado.json (janelas tomadas por zona)
  vigia.py             regras do vigia (puro, recebe um Sistema)
  sistema.py           Protocol Sistema + JanelaInfo
  dpi.py               DPI Per-Monitor V2
  monitores.py         monitores reais
  janelas.py           Win32: listar, posicionar, travada, fechar, hook de movimento manual
  processos.py         abrir site/programa, achar janelas por processo
  sistema_windows.py   Sistema real (junta monitores/janelas/processos)
  registro.py          log com rotação
  inicializacao.py     instalar/desinstalar (chave Run do usuário)
  app.py               main: argumentos, instância única, QApplication
  ui/
    bandeja.py         ícone e menu
    dialogo_senha.py   criar/pedir senha
    janela_config.py   janela de configuração (abas Layouts, Parede, Ajustes)
    editor_parede.py   widget que desenha os painéis e seleciona zonas
tests/                 um test_<módulo>.py por módulo
TelaTorre.spec, scripts/gerar_exe.ps1, requirements.txt, pytest.ini, README.md
```

---

### Task 1: Projeto, caminhos e modelo da configuração

**Files:**
- Create: `requirements.txt`, `pytest.ini`, `.gitignore`, `telatorre/__init__.py`, `telatorre/caminhos.py`,
  `telatorre/modelo.py`
- Test: `tests/test_modelo.py`, `tests/conftest.py`

**Interfaces:**
- Produces:
  - `caminhos.pasta_dados() -> Path` (cria se não existir; regras em Global Constraints),
    `caminho_config()`, `caminho_estado()`, `pasta_perfis()`, `pasta_logs()` → `Path`.
  - `@dataclass(frozen=True) Retangulo(x: int, y: int, largura: int, altura: int)`.
  - `@dataclass Site(url: str, perfil: str)`; `@dataclass Programa(executavel: str, argumentos: list[str],
    pasta: str, processo: str, titulo_contem: str)`; `Conteudo = Site | Programa | None`.
  - `chave_conteudo(c: Conteudo) -> tuple | None` → `("site", url, perfil)` / `("programa", executavel,
    tuple(argumentos))`.
  - `@dataclass Zona(id: str, nome: str, paineis: list[int], conteudo: Conteudo = None,
    sem_bordas: bool = True, no_topo: bool = False)`.
  - `@dataclass Layout(nome: str, zonas: list[Zona])`.
  - `@dataclass MonitorParede(retangulo: Retangulo, linhas: int, colunas: int, numeros: list[int])`
    (`numeros` em ordem de linha, ex. `[1, 2, 5, 6]`).
  - `@dataclass Ajustes(intervalo_vigia_s=5, tempo_travada_s=60, recuo_s=120, manutencao_min=15,
    timeout_abertura_s=60, caminho_navegador=<Edge>)`.
  - `@dataclass Config(parede: list[MonitorParede], layouts: list[Layout], layout_ativo: str | None,
    ajustes: Ajustes, senha_hash: str | None = None, versao: int = 1)`.
  - `perfil_padrao(url: str) -> str`; `carregar_config(caminho: Path) -> Config | None`;
    `salvar_config(config: Config, caminho: Path) -> None`.

- [ ] **Step 1: Ambiente.** `python -m venv .venv`, instalar `PySide6 pywin32 psutil pytest pyinstaller`,
  gravar versões com `pip freeze` em `requirements.txt`. `pytest.ini` com `testpaths = tests` e marcador
  `windows: testes que abrem janelas reais`. `.gitignore`: `.venv/ build/ dist/ dados-dev/ __pycache__/`.
  `tests/conftest.py`: fixture autouse que aponta `TELATORRE_DADOS` para `tmp_path`.

- [ ] **Step 2: Testes que falham** em `tests/test_modelo.py`:
  - `test_perfil_padrao`: `perfil_padrao("https://www.painel.exemplo.com.br/x?y=1") == "painel.exemplo.com.br"`;
    caracteres fora de `[a-z0-9.-]` viram `_`; URL sem domínio → `"site"`.
  - `test_config_ida_e_volta`: `Config` com 1 layout, uma zona `Site` e uma `Programa` → `salvar_config` →
    `carregar_config` devolve igual (`==`); o JSON tem `"versao": 1` e `"tipo": "site"` / `"tipo": "programa"`.
  - `test_config_inexistente_devolve_none`.
  - `test_config_corrompido_vira_padrao`: arquivo com `"{quebrado"` → `carregar_config` devolve `None` e
    o arquivo foi renomeado para `config.json.corrompido-<AAAAMMDD-HHMMSS>`.
  - `test_salvar_e_atomico`: `salvar_config` escreve em `config.json.tmp` e usa `os.replace` (verificar que
    não sobra `.tmp`).
  - `test_chave_conteudo`: duas `Zona`s com o mesmo `Site` têm a mesma chave; `None` → `None`.

- [ ] **Step 3: Rodar** `pytest tests/test_modelo.py -v` → FAIL (módulo inexistente).

- [ ] **Step 4: Implementar** `caminhos.py` e `modelo.py`. Serialização manual (dict ↔ dataclass), o
  conteúdo vira `{"tipo": "site", ...}`. Campos desconhecidos no JSON são ignorados; campos faltando usam o
  padrão (para versões futuras).

- [ ] **Step 5: Rodar** `pytest tests/test_modelo.py -v` → PASS.

- [ ] **Step 6: Sem commit** (regra do usuário).

---

### Task 2: Parede: numeração, zonas válidas e retângulos

**Files:**
- Create: `telatorre/parede.py`
- Test: `tests/test_parede.py`

**Interfaces:**
- Consumes: `Retangulo`, `MonitorParede`, `Zona`, `Layout` (Task 1).
- Produces:
  - `parede_padrao(monitores: list[Retangulo], linhas=2, colunas=2) -> list[MonitorParede]`: monitores
    ordenados por `x`; número do painel = `linha * total_colunas + coluna_global + 1`.
  - `localizar_painel(parede, numero: int) -> tuple[int, int, int]` → (índice do monitor, linha, coluna);
    `ValueError` se não existe.
  - `validar_zona(parede, paineis: list[int]) -> str | None`: `None` se válida; senão a mensagem em
    português: `"Escolha pelo menos um painel."`, `"Painel N não existe."`,
    `"A zona precisa ficar dentro de uma tela só."`, `"Os painéis precisam formar um retângulo."`.
  - `retangulo_da_zona(parede, paineis: list[int]) -> Retangulo` (pixels reais; última linha/coluna absorve
    o resto da divisão inteira).
  - `paineis_livres(parede, layout: Layout) -> set[int]`; `conflitos(layout) -> list[int]` (painéis em
    mais de uma zona).
  - `parede_confere(parede, monitores_atuais: list[Retangulo]) -> bool`: mesmo conjunto de retângulos.
  - `layout_inicial(parede) -> Layout`: "Operação padrão" com as zonas A=[1], B=[5], C=[2,6], D=[3,7],
    E=[4,8] sem conteúdo (o usuário preenche).

- [ ] **Step 1: Testes que falham** (`MON1 = Retangulo(0,0,3840,2160)`, `MON2 = Retangulo(3840,0,3840,2160)`):
  - `test_parede_padrao_numera_como_a_torre`: `numeros` = `[1,2,5,6]` e `[3,4,7,8]`, também quando a lista
    chega como `[MON2, MON1]`.
  - `test_retangulo_painel_unico`: painel 6 → `Retangulo(1920,1080,1920,1080)`; painel 3 →
    `Retangulo(3840,0,1920,1080)`.
  - `test_retangulo_em_pe`: `[3,7]` → `Retangulo(3840,0,1920,2160)`; `[1,2,5,6]` → `MON1`.
  - `test_validar_zona`: `[2,3]` → "uma tela só"; `[1,6]` → "retângulo"; `[9]` → "não existe"; `[]` →
    "pelo menos um"; `[5,1]` → `None`.
  - `test_monitor_com_origem_negativa`: monitor em `x=-3840` numera e calcula certo.
  - `test_parede_confere`: mesma lista em outra ordem → `True`; um monitor a menos ou `2560x1440` → `False`.
  - `test_layout_inicial_sem_conflitos`: 5 zonas, `conflitos == []`, `paineis_livres == set()`.
- [ ] **Step 2: Rodar** `pytest tests/test_parede.py -v` → FAIL.
- [ ] **Step 3: Implementar** `parede.py`.
- [ ] **Step 4: Rodar** `pytest tests/test_parede.py -v` → PASS.
- [ ] **Step 5: Sem commit.**

---

### Task 3: Senha

**Files:**
- Create: `telatorre/senha.py`
- Test: `tests/test_senha.py`

**Interfaces:**
- Produces: `gerar_hash(senha: str) -> str` (formato `pbkdf2_sha256$200000$<salt_hex>$<hash_hex>`, salt de
  16 bytes de `secrets`); `verificar(senha: str, hash_salvo: str | None) -> bool` (comparação com
  `hmac.compare_digest`; `None` ou formato inválido → `False`); `senha_valida(senha: str) -> str | None`
  (mínimo 4 caracteres → `"A senha precisa ter pelo menos 4 caracteres."`).

- [ ] **Step 1: Testes que falham:** `test_hash_confere`, `test_senha_errada`, `test_hash_nao_contem_senha`,
  `test_dois_hashes_diferentes_mesma_senha`, `test_hash_invalido_ou_none_falha`, `test_senha_curta`.
- [ ] **Step 2: Rodar** `pytest tests/test_senha.py -v` → FAIL.
- [ ] **Step 3: Implementar** com `hashlib.pbkdf2_hmac("sha256", ...)`.
- [ ] **Step 4: Rodar** → PASS.
- [ ] **Step 5: Sem commit.**

---

### Task 4: Estado persistido e interface Sistema

**Files:**
- Create: `telatorre/estado.py`, `telatorre/sistema.py`
- Test: `tests/test_estado.py`

**Interfaces:**
- Produces:
  - `sistema.py`: `@dataclass JanelaInfo(hwnd: int, pid: int, titulo: str, retangulo: Retangulo,
    minimizada: bool)` (retângulo = borda visível, sem as bordas invisíveis do Windows) e
    `class Sistema(Protocol)`:
    - `monitores() -> list[Retangulo]`
    - `info_janela(hwnd: int) -> JanelaInfo | None` (`None` se a janela não existe mais)
    - `encontrar_janela(conteudo: Site | Programa, ignorar: set[int]) -> int | None`
    - `abrir(conteudo: Site | Programa, destino: Retangulo) -> None` (pode lançar `OSError`)
    - `posicionar(hwnd: int, destino: Retangulo, sem_bordas: bool, no_topo: bool) -> None`
    - `travada(hwnd: int) -> bool`
    - `fechar(hwnd: int, conteudo: Site | Programa, forcar: bool) -> None` (`forcar=False`: pede para
      fechar a janela; `True`: encerra o processo dono; para Site com perfil compartilhado só fecha a janela
      se `forcar=False`)
  - `estado.py`: `@dataclass EstadoZona(hwnd: int | None = None, abriu_em: float | None = None,
    visto_em: float | None = None, travada_desde: float | None = None, falhas: int = 0,
    proxima_tentativa: float = 0.0, recuo_ate: float = 0.0, erro: str | None = None)`;
    `carregar_estado(caminho) -> dict[str, EstadoZona]`; `salvar_estado(estado, caminho)`. Só `hwnd` é
    gravado no disco (o resto é de memória); arquivo ausente ou corrompido → `{}`.

- [ ] **Step 1: Testes que falham:** `test_estado_ida_e_volta_so_hwnd` (gravar `{"z1": EstadoZona(hwnd=123,
  falhas=3)}` → carregar → `hwnd == 123`, `falhas == 0`), `test_estado_corrompido_vazio`.
- [ ] **Step 2: Rodar** `pytest tests/test_estado.py -v` → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Rodar** → PASS.
- [ ] **Step 5: Sem commit.**

---

### Task 5: Vigia (regras)

**Files:**
- Create: `telatorre/vigia.py`, `tests/fakes.py` (`SistemaFalso`)
- Test: `tests/test_vigia.py`

**Interfaces:**
- Consumes: Tasks 1, 2 e 4.
- Produces:
  - `class StatusVigia(Enum): ATIVO, MANUTENCAO, CONFIG_ABERTA, PAREDE_NAO_CONFERE, SEM_LAYOUT`.
  - `class Vigia(sistema: Sistema, config: Config, estado: dict[str, EstadoZona], relogio: Callable[[], float],
    ao_mudar_estado: Callable[[dict[str, EstadoZona]], None] = lambda e: None)`:
    - `tick() -> StatusVigia`
    - `arrumar_tudo() -> StatusVigia` (sai da manutenção, zera `recuo_ate`, `proxima_tentativa` e `falhas`,
      depois `tick()`)
    - `ativar_layout(nome: str) -> None`
    - `trocar_config(config: Config) -> None`
    - `registrar_movimento_manual(hwnd: int) -> None`
    - `entrar_manutencao() -> None` / `sair_manutencao() -> None`; `manutencao_ate: float | None`
    - `config_aberta: bool` (atributo)
    - `status: StatusVigia` (último calculado)
  - `SistemaFalso` em `tests/fakes.py`: guarda janelas num dict, registra chamadas (`abertos`,
    `posicionados`, `fechados`), permite marcar janela travada, sumir, ou fazer `abrir` lançar `OSError`;
    `abrir` cria a janela só depois de `atraso_janela` segundos do relógio falso.

Regras do `tick()` (em ordem):
1. Sem layout ativo → `SEM_LAYOUT`. `config_aberta` → `CONFIG_ABERTA`. Manutenção vencida → sai sozinha;
   ainda valendo → `MANUTENCAO`. `not parede_confere(...)` → `PAREDE_NAO_CONFERE` (loga só na mudança).
   Em todos esses casos nada é aberto, movido ou fechado.
2. Para cada zona com conteúdo (zona sem conteúdo é ignorada), `destino = retangulo_da_zona(...)`:
   - **Sem janela** (`hwnd` None ou `info_janela` None): se havia janela e ela viveu menos de 120 s
     (`agora - visto_em < 120`, onde `visto_em` = quando a zona tomou aquele `hwnd`), `falhas += 1`, senão
     `falhas = 0`; esquece o `hwnd`.
     Tenta `encontrar_janela(conteudo, ignorar=hwnds de outras zonas)`: achou → toma (adoção, `visto_em =
     agora`, `abriu_em = None`) e posiciona.
     Não achou: se `abriu_em` e `agora - abriu_em < timeout_abertura_s` → espera. Senão, se
     `agora >= proxima_tentativa` → `abrir()`, `abriu_em = agora`,
     `proxima_tentativa = agora + min(5 * 2**falhas, 300)`; `OSError` → `erro = str(e)`, loga, segue.
   - **Com janela:** `travada()` → marca `travada_desde`; se passou `tempo_travada_s` → `fechar(forcar=True)`,
     esquece o `hwnd`, loga. Não travada → limpa `travada_desde`; se `minimizada` ou retângulo difere em
     mais de 2 px e `agora >= recuo_ate` → `posicionar(...)`.
3. Ao final, chama `ao_mudar_estado(estado)` se algum `hwnd` mudou.

`ativar_layout(nome)`: para cada janela tomada pelo layout antigo, se uma zona nova (ainda sem janela) tem a
mesma `chave_conteudo`, transfere o `hwnd`; senão `fechar(forcar=False)`. Zonas novas sem janela ficam para o
`tick()`. Grava `config.layout_ativo`.

`registrar_movimento_manual(hwnd)`: se o hwnd é de alguma zona, `recuo_ate = agora + recuo_s`.

- [ ] **Step 1: Testes que falham** em `tests/test_vigia.py` (relógio falso controlado pelo teste):
  - `test_abre_o_que_falta_e_posiciona`: layout com 2 zonas → 1º tick abre as 2; após a janela aparecer, o
    tick seguinte posiciona cada uma no `retangulo_da_zona`.
  - `test_adota_janela_ja_aberta`: `SistemaFalso` já tem janela que `encontrar_janela` devolve → não abre,
    só posiciona.
  - `test_nao_reabre_enquanto_abrindo`: `atraso_janela = 20`; ticks a cada 5 s até 25 s → `abrir` chamado 1
    vez.
  - `test_reabre_quando_some`: janela some → próximo tick abre de novo.
  - `test_backoff_cresce_quando_cai_logo`: janela some 10 s após abrir, repetidas vezes → intervalos entre
    aberturas ≥ 5, 10, 20, 40 s; nunca mais que 300 s.
  - `test_falha_ao_abrir_nao_derruba`: `abrir` lança `OSError("arquivo não encontrado")` → `tick()` não
    lança, `estado[z].erro` contém a mensagem, a outra zona segue normal.
  - `test_devolve_janela_fora_do_lugar_e_minimizada`.
  - `test_tolerancia_2px`: janela 1 px fora → não posiciona.
  - `test_recuo_apos_movimento_manual`: `registrar_movimento_manual` → não posiciona por 119 s; aos 120 s
    posiciona.
  - `test_travada_fecha_so_depois_do_tempo`: travada aos 0 s → nada aos 55 s; aos 60 s `fechar(forcar=True)`;
    volta a responder antes → `travada_desde` limpo.
  - `test_manutencao_pausa_e_volta_sozinha`: nada é aberto/movido durante 15 min; depois volta a `ATIVO`.
  - `test_config_aberta_pausa`.
  - `test_parede_nao_confere_pausa_sem_mexer`: `SistemaFalso.monitores` com 1 monitor → status
    `PAREDE_NAO_CONFERE`, zero chamadas de abrir/posicionar/fechar; ao voltar os 2 → `ATIVO`.
  - `test_ativar_layout_reaproveita_e_fecha`: layout A (site X em [1], site Y em [2,6]) → layout B (site X
    em [3,7]) → janela de X transferida e reposicionada, Y fechada com `forcar=False`, nenhuma abertura nova.
  - `test_mesmo_perfil_duas_janelas_distintas`: duas zonas com `Site` de mesmo perfil → cada zona fica com
    um hwnd diferente.
  - `test_arrumar_tudo_ignora_recuo_e_sai_da_manutencao`.
  - `test_zona_sem_conteudo_ignorada`.
- [ ] **Step 2: Rodar** `pytest tests/test_vigia.py -v` → FAIL.
- [ ] **Step 3: Implementar** `vigia.py` e `tests/fakes.py`. Log com `logging.getLogger("telatorre.vigia")`:
  aberto, adotado, reposicionado, travado/fechado, erro, mudança de status.
- [ ] **Step 4: Rodar** `pytest -v` → PASS (todos).
- [ ] **Step 5: Sem commit.**

---

### Task 6: Windows: DPI, monitores e janelas

**Files:**
- Create: `telatorre/dpi.py`, `telatorre/monitores.py`, `telatorre/janelas.py`
- Test: `tests/test_janelas_windows.py` (marcador `windows`)

**Interfaces:**
- Produces:
  - `dpi.garantir_dpi_por_monitor() -> bool`: `SetProcessDpiAwarenessContext(-4)`; se já estava definido,
    confere com `GetAwarenessFromDpiAwarenessContext(GetThreadDpiAwarenessContext()) == 2`.
  - `monitores.listar() -> list[Retangulo]` (`win32api.EnumDisplayMonitors` + `GetMonitorInfo["Monitor"]`).
  - `janelas.listar(pids: set[int] | None = None) -> list[JanelaInfo]`: janelas de topo visíveis, com título,
    sem dono (`GetWindow(GW_OWNER) == 0`), não-ferramenta.
  - `janelas.info(hwnd) -> JanelaInfo | None` (retângulo de `DwmGetWindowAttribute(DWMWA_EXTENDED_FRAME_BOUNDS)`).
  - `janelas.posicionar(hwnd, destino, sem_bordas, no_topo)`: restaura se minimizada; se `sem_bordas`, tira
    `WS_CAPTION | WS_THICKFRAME` e aplica com `SWP_FRAMECHANGED`; compensa a diferença entre `GetWindowRect`
    e a borda visível; `HWND_TOPMOST`/`HWND_NOTOPMOST` conforme `no_topo`.
  - `janelas.travada(hwnd) -> bool` (`IsHungAppWindow`); `janelas.pedir_fechar(hwnd)` (`WM_CLOSE`);
    `janelas.pid_de(hwnd) -> int`.
  - `janelas.ObservadorMovimento(callback: Callable[[int], None])` com `iniciar()`/`parar()`:
    `SetWinEventHook(EVENT_SYSTEM_MOVESIZEEND, ..., WINEVENT_OUTOFCONTEXT)`; guarda a referência do
    callback ctypes.

- [ ] **Step 1: Testes que falham** (`@pytest.mark.windows`), usando `notepad.exe` aberto pelo teste e
  fechado no `finally`:
  - `test_dpi_por_monitor` → `True`.
  - `test_monitores_lista_algum`.
  - `test_posicionar_encaixa_exato`: posiciona em `Retangulo(100,100,800,600)` com e sem `sem_bordas` →
    `info(hwnd).retangulo` a no máximo 2 px de cada lado.
  - `test_posicionar_restaura_minimizada`.
  - `test_listar_por_pid_acha_notepad`.
- [ ] **Step 2: Rodar** `pytest -m windows -v` → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Rodar** `pytest -m windows -v` → PASS. (Se a máquina estiver com escala ≠ 100%, melhor ainda:
  confirma os pixels reais.)
- [ ] **Step 5: Sem commit.**

---

### Task 7: Processos e o Sistema real

**Files:**
- Create: `telatorre/processos.py`, `telatorre/sistema_windows.py`
- Test: `tests/test_processos.py`

**Interfaces:**
- Consumes: Tasks 1, 4, 6.
- Produces:
  - `processos.argumentos_site(site: Site, navegador: str, pasta_perfis: Path, destino: Retangulo) -> list[str]`
    → `[navegador, f"--app={url}", f"--user-data-dir={pasta_perfis / perfil}", "--no-first-run",
    "--no-default-browser-check", "--new-window", f"--window-position={x},{y}", f"--window-size={l},{a}"]`.
  - `processos.abrir_programa(p: Programa) -> None` (`subprocess.Popen`, `cwd=p.pasta or None`,
    `creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP`; `FileNotFoundError` vira `OSError` com
    mensagem em português).
  - `processos.pids_do_perfil(pasta_perfil: Path, processos=None) -> set[int]`: processos `msedge.exe`/
    `chrome.exe` cuja linha de comando tem `--user-data-dir=<pasta>` (comparação sem diferenciar maiúsculas
    e normalizando barras).
  - `processos.pids_do_programa(p: Programa, processos=None) -> set[int]`: nome do processo igual a
    `p.processo` (sem maiúsculas).
  - O parâmetro `processos` aceita uma lista de objetos com `.pid`, `.name()`, `.cmdline()` (para testes);
    padrão `psutil.process_iter()`; `AccessDenied`/`NoSuchProcess` são pulados.
  - `sistema_windows.SistemaWindows(config_getter: Callable[[], Config])` implementa `Sistema`.
    `encontrar_janela` = janelas dos pids acima, filtra `titulo_contem` (Programa), tira `ignorar`, devolve a
    primeira. `fechar(forcar=True)` mata a árvore do processo dono (psutil), exceto Site: mata o processo
    principal do perfil.

- [ ] **Step 1: Testes que falham** (com processos falsos):
  - `test_argumentos_site` — lista exata para `Site("https://x.com", "x.com")`, destino `Retangulo(1920,0,1920,2160)`.
  - `test_pids_do_perfil_acha_so_o_perfil_certo` (três processos falsos: perfil certo, outro perfil, Edge
    normal sem `--user-data-dir`).
  - `test_pids_do_perfil_ignora_access_denied`.
  - `test_pids_do_programa_sem_maiusculas`.
  - `test_encontrar_janela_ignora_ja_tomadas` (`SistemaWindows` com `janelas.listar` e processos
    monkeypatchados: duas janelas no mesmo pid, uma em `ignorar` → devolve a outra).
  - `test_abrir_programa_caminho_errado` → `OSError` com "não encontrado".
  - `@pytest.mark.windows test_sistema_real_com_notepad`: `Programa("notepad.exe", [], "", "notepad.exe", "")`
    → `abrir`, esperar até 10 s por `encontrar_janela`, `posicionar`, conferir, `fechar(forcar=True)`.
- [ ] **Step 2: Rodar** `pytest tests/test_processos.py -v` → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Rodar** `pytest -v` e `pytest -m windows -v` → PASS.
- [ ] **Step 5: Sem commit.**

---

### Task 8: Log, inicialização com o Windows e linha de comando

**Files:**
- Create: `telatorre/registro.py`, `telatorre/inicializacao.py`, `telatorre/app.py`
- Test: `tests/test_inicializacao.py`, `tests/test_app_cli.py`

**Interfaces:**
- Produces:
  - `registro.configurar_log(pasta: Path) -> None`: `TimedRotatingFileHandler(pasta / "telatorre.log",
    when="midnight", backupCount=7, encoding="utf-8")`, formato `%(asctime)s %(levelname)s %(name)s: %(message)s`.
  - `inicializacao.comando_inicio() -> str` (`"<exe>"` empacotado; em desenvolvimento
    `"<pythonw>" -m telatorre.app`); `instalar() -> None` / `desinstalar() -> None` / `instalado() -> bool`:
    valor `TelaTorre` em `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`. Recebe `chave_base` opcional
    para testes.
  - `app.main(argv: list[str]) -> int`: `instalar`, `desinstalar`, `redefinir-senha` (zera `senha_hash` e
    salva; imprime "Senha apagada. A próxima abertura da configuração pede uma nova.") ou sem argumento →
    sobe a interface (Task 9). Argumento desconhecido → imprime uso e devolve 2.

- [ ] **Step 1: Testes que falham:** `test_instalar_e_desinstalar` (numa chave de teste
  `HKCU\Software\TelaTorreTeste\Run`, apagada no fim); `test_redefinir_senha_apaga_hash`;
  `test_argumento_desconhecido`; `test_log_cria_arquivo`.
- [ ] **Step 2: Rodar** → FAIL.
- [ ] **Step 3: Implementar.**
- [ ] **Step 4: Rodar** → PASS.
- [ ] **Step 5: Sem commit.**

---

### Task 9: Bandeja, instância única e laço do vigia

**Files:**
- Create: `telatorre/ui/__init__.py`, `telatorre/ui/bandeja.py`, `telatorre/ui/dialogo_senha.py`,
  `telatorre/ui/icone.png`
- Modify: `telatorre/app.py`
- Test: `tests/test_dialogo_senha.py`

**Interfaces:**
- Consumes: `Vigia`, `SistemaWindows`, `ObservadorMovimento`, `senha.*`, `caminhos.*`.
- Produces:
  - `dialogo_senha.pedir_senha(config: Config, salvar: Callable[[Config], None], pai=None) -> bool`: sem
    `senha_hash` → pede "Crie a senha" + confirmação (valida com `senha_valida`) e salva; com hash → pede a
    senha, `True` se confere. Lógica de decisão separada em `decidir_modo(config) -> Literal["criar", "pedir"]`.
  - `bandeja.Bandeja(vigia, abrir_config: Callable[[], None], salvar_config, sair: Callable[[], None])`, menu:
    "Arrumar tudo agora" (livre), "Configurar…", "Trocar layout ▸" (um item por layout, marcado o ativo),
    "Modo manutenção" (marcável), "Sair". Todos menos o primeiro passam por `pedir_senha`. Tooltip e ícone
    mostram o status (`"TelaTorre – ativo"`, `"… – em manutenção até 14:32"`, `"… – a parede não confere com
    a configuração"`); notificação balão só quando o status muda para `PAREDE_NAO_CONFERE`.
  - Em `app.main` sem argumentos: `garantir_dpi_por_monitor()` antes do `QApplication`; instância única com
    `QLocalServer`/`QLocalSocket` nome `"TelaTorre-instancia"` (segunda cópia manda `"mostrar"` e sai com 0;
    a primeira abre a configuração com senha); `configurar_log`; carrega config (se `None`, cria com
    `parede_padrao(monitores.listar())` + `layout_inicial`, layout ativo = "Operação padrão", e salva);
    carrega estado; cria `Vigia` com `ao_mudar_estado` = `salvar_estado(..., caminho_estado())`; `QTimer` a
    cada `intervalo_vigia_s` chama `vigia.tick()` (intervalo reajustado quando a configuração é salva);
    "Trocar layout" na bandeja chama `vigia.ativar_layout` e salva a config;
    `ObservadorMovimento(vigia.registrar_movimento_manual)`; `app.setQuitOnLastWindowClosed(False)`.

- [ ] **Step 1: Testes que falham:** `test_decidir_modo` (sem hash → "criar"; com hash → "pedir").
- [ ] **Step 2: Rodar** → FAIL. **Step 3: Implementar.** **Step 4: Rodar** → PASS.
- [ ] **Step 5: Verificação manual** com `python -m telatorre.app` e `TELATORRE_DADOS` numa pasta de teste:
  ícone aparece; segunda execução não abre outro ícone; "Arrumar tudo agora" não pede senha; "Sair" pede
  (na primeira vez, pede para criar); log em `dados\logs\telatorre.log`.
- [ ] **Step 6: Sem commit.**

---

### Task 10: Janela de configuração e editor da parede

**Files:**
- Create: `telatorre/ui/janela_config.py`, `telatorre/ui/editor_parede.py`
- Modify: `telatorre/ui/bandeja.py` (liga "Configurar…")
- Test: `tests/test_editor_logica.py`

**Interfaces:**
- Consumes: `parede.*`, `modelo.*`, `Vigia.config_aberta`, `Vigia.trocar_config`, `Vigia.ativar_layout`.
- Produces:
  - Funções puras em `editor_parede.py` (testadas): `paineis_entre(parede, a: int, b: int) -> list[int]`
    (retângulo de painéis entre dois cliques na mesma tela; telas diferentes → `[]`);
    `zona_do_painel(layout, numero) -> Zona | None`; `proximo_nome_zona(layout) -> str` ("A", "B", … "Z",
    "AA").
  - `EditorParede(QWidget)`: desenha os monitores lado a lado em escala, painéis com número, zonas coloridas
    com nome e resumo do conteúdo; clicar e arrastar (ou clicar painel inicial e final) seleciona painéis;
    sinais `selecao_mudou(list[int])`, `zona_clicada(str)`.
  - `JanelaConfig(QDialog)`, aberta centralizada no Monitor 1, com `vigia.config_aberta = True` enquanto
    visível. Abas:
    - **Layouts:** lista com Novo, Duplicar, Renomear, Apagar (não deixa apagar o ativo; confirma), Ativar.
      Editor da parede do layout selecionado; botões "Criar zona com a seleção" (usa `validar_zona` e mostra
      a mensagem), "Apagar zona". Painel da zona: nome, tipo (Nenhum / Site / Programa); Site: URL, perfil
      (preenche com `perfil_padrao` ao sair do campo URL, editável); Programa: executável (botão
      "Procurar…"), argumentos (texto, dividido com `shlex.split(posix=False)`), pasta, nome do processo
      (padrão: nome do executável), trecho do título; "Sem barra de título", "Sempre no topo".
    - **Parede:** monitores detectados agora × configurados (aviso em vermelho se `parede_confere` falso);
      linhas/colunas por monitor; numeração editável (tabela) com botão "Numeração padrão"; botão "Usar os
      monitores atuais".
    - **Ajustes:** os campos de `Ajustes` com unidades, caminho do navegador com "Procurar…", estado de
      "Iniciar com o Windows" (`instalado()`; botões chamam `instalar`/`desinstalar`), "Trocar senha".
    - Botões Salvar (valida: sem `conflitos`, zonas válidas; salva com `salvar_config`, chama
      `vigia.trocar_config` e, se o ativo mudou, `ativar_layout`) e Cancelar (descarta). Botão "Modo
      manutenção" também aqui.

- [ ] **Step 1: Testes que falham:** `test_paineis_entre` (`1→6` → `[1,2,5,6]`; `5→1` → `[1,5]`;
  `2→3` → `[]`), `test_zona_do_painel`, `test_proximo_nome_zona`.
- [ ] **Step 2: Rodar** → FAIL. **Step 3: Implementar.** **Step 4: Rodar** `pytest -v` → PASS.
- [ ] **Step 5: Verificação manual:** montar "Operação padrão" com 4 sites públicos e o Bloco de Notas no
  lugar do programa Python; salvar; ver as janelas abrirem e encaixarem; fechar uma e ver voltar em até
  ~5 s; mover uma à mão e ver voltar após 2 min; criar layout "Teste" com um site em 2 painéis, ativar e ver
  o que sobrou fechar; reabrir o programa e ver as janelas adotadas sem duplicar.
- [ ] **Step 6: Sem commit.**

---

### Task 11: Empacotamento e manual

**Files:**
- Create: `TelaTorre.spec`, `scripts/gerar_exe.ps1`, `README.md`

**Interfaces:**
- Consumes: `telatorre/app.py` como entrada.

- [ ] **Step 1:** `TelaTorre.spec` (onefile, `console=False`, ícone, `datas` com `telatorre/ui/icone.png`,
  `hiddenimports` de `win32timezone`), com manifesto declarando `PerMonitorV2`.
  `scripts/gerar_exe.ps1`: ativa `.venv`, roda `pytest`, roda `pyinstaller TelaTorre.spec --noconfirm`,
  gera `dist\TelaTorre.exe.sha256`.
- [ ] **Step 2: Rodar** `powershell -File scripts\gerar_exe.ps1` → `dist\TelaTorre.exe` criado, testes
  passando.
- [ ] **Step 3: Verificação do exe:** copiar para uma pasta de teste, rodar, conferir que cria `dados\` ao
  lado, que `TelaTorre.exe instalar` grava a chave Run e `desinstalar` remove, que `redefinir-senha` funciona.
- [ ] **Step 4: README.md** em português: o que é; instalar na torre (copiar para `C:\TelaTorre`, rodar
  `TelaTorre.exe instalar`, abrir, criar senha, configurar zonas, informar o caminho do programa Python);
  primeira vez: fechar os sites abertos à mão; uso diário (bandeja, arrumar, manutenção, trocar layout);
  senha esquecida; programas abertos como administrador não podem ser movidos; onde fica o log.
- [ ] **Step 5: Sem commit.** Avisar o usuário que está pronto para "Salvar versão" quando ele quiser.
