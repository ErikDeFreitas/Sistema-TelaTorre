# Graph Report - Sistema-TelaTorre  (2026-12-17)

## Corpus Check
- 51 files · ~24,225 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 3, .ini 1)

## Summary
- 708 nodes · 1933 edges · 35 communities (22 shown, 13 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 155 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `41a530c0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Processos e Sistema real
- Editor da parede e geometria
- Linha de comando e pastas
- Janelas Win32 e DPI
- Plano e design do projeto
- JanelaConfig
- Vigia e seus testes
- Controlador
- atualizacao.py
- Senha
- Atualizacao
- pytest
- Tarefa de inicialização
- test_atualizacao_ui.py
- atualizador.py
- test_atualizador.py
- aplicar_e_reiniciar
- Atualizador automático do TelaTorre — desenho curto
- Resposta
- EstadoZona
- CLAUDE.md
- SistemaFalso
- inicializacao.py
- fixture
- hora_de_verificar

## God Nodes (most connected - your core abstractions)
1. `Retangulo` - 65 edges
2. `Zona` - 63 edges
3. `Config` - 43 edges
4. `Site` - 42 edges
5. `Programa` - 40 edges
6. `montar()` - 38 edges
7. `JanelaConfig` - 35 edges
8. `Layout` - 29 edges
9. `Vigia` - 26 edges
10. `parede_padrao()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `ErroAtualizacao`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `_abrir()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Task 2: Ajustes e argumento `--apos-atualizar`` --references--> `aguardar_instancia_sair()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/aplicacao.py
- `buscar()` --indirect_call--> `info()`  [INFERRED]
  tests/test_atualizacao_ui.py → telatorre/janelas.py
- `Task 3: Interface e ligação` --references--> `Atualizacao`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/atualizacao.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Abordagens consideradas (Python, C#, PowerToys)** — docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_python, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_csharp, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_powertoys [EXTRACTED 1.00]
- **Camada Windows real atras da interface Sistema** — docs_superpowers_plans_2026_12_17_telatorre_arquitetura_nucleo_puro, docs_superpowers_plans_2026_12_17_telatorre_task4_estado_sistema, docs_superpowers_plans_2026_12_17_telatorre_task6_windows_janelas, docs_superpowers_plans_2026_12_17_telatorre_task7_processos_sistema [INFERRED 0.85]
- **Regras de autocorrecao do vigia** — docs_superpowers_specs_2026_12_16_telatorre_design_vigia, docs_superpowers_plans_2026_12_17_telatorre_backoff_exponencial, docs_superpowers_specs_2026_12_16_telatorre_design_recuo_automatico, docs_superpowers_specs_2026_12_16_telatorre_design_parede_nao_confere, docs_superpowers_specs_2026_12_16_telatorre_design_modo_manutencao [INFERRED 0.85]

## Communities (35 total, 13 thin omitted)

### Community 0 - "Processos e Sistema real"
Cohesion: 0.06
Nodes (35): Programa, Site, abrir_programa(), abrir_site(), ambiente_limpo(), argumentos_site(), encerrar_arvore(), _normalizar() (+27 more)

### Community 1 - "Editor da parede e geometria"
Cohesion: 0.08
Nodes (35): MonitorParede, Retangulo, conflitos(), _faixa(), layout_inicial(), localizar_painel(), novo_id(), paineis_livres() (+27 more)

### Community 2 - "Linha de comando e pastas"
Cohesion: 0.07
Nodes (42): Task 2: Ajustes e argumento `--apos-atualizar`, avisar(), main(), _redefinir_senha(), caminho_config(), caminho_estado(), pasta_dados(), pasta_logs() (+34 more)

### Community 3 - "Janelas Win32 e DPI"
Cohesion: 0.07
Nodes (34): garantir_dpi_por_monitor(), _aplicar(), _classe(), _escondida_pelo_dwm(), info(), _janela_principal(), listar(), coletar() (+26 more)

### Community 4 - "Plano e design do projeto"
Cohesion: 0.05
Nodes (35): Backoff min(5*2^falhas, 300) s, TelaTorre plano de construcao, Review Focus (parede, abertura lenta, backoff, config corrompido, perfil compartilhado), Task 10: JanelaConfig e EditorParede, Task 11: TelaTorre.spec, gerar_exe.ps1, README, Task 1: caminhos e modelo da configuracao (modelo.py), Task 2: parede.py (numeracao, zonas, retangulos), Task 3: senha.py (pbkdf2_sha256) (+27 more)

### Community 5 - "JanelaConfig"
Cohesion: 0.06
Nodes (17): perfil_padrao(), _aplicar(), aplicar_tema(), avisar(), confirmar(), DialogoTexto, _escolher(), _extra() (+9 more)

### Community 6 - "Vigia e seus testes"
Cohesion: 0.11
Nodes (44): Config, Layout, Zona, zona_do_painel(), StatusVigia, Vigia, Relogio, test_proximo_nome_zona() (+36 more)

### Community 7 - "Controlador"
Cohesion: 0.09
Nodes (6): Atualizador automático — Implementation Plan, Global Constraints, ObservadorMovimento, Controlador, Bandeja, desenhar_icone()

### Community 8 - "atualizacao.py"
Cohesion: 0.28
Nodes (3): _caixa(), _em_thread(), _encerrar_processo()

### Community 9 - "Senha"
Cohesion: 0.17
Nodes (18): _derivar(), gerar_hash(), senha_valida(), verificar(), _aviso(), criar_dialogo(), criar_senha(), decidir_modo() (+10 more)

### Community 10 - "Atualizacao"
Cohesion: 0.08
Nodes (5): Task 3: Interface e ligação, Atualizacao, DialogoAtualizacao, _mb(), buscar()

### Community 12 - "Tarefa de inicialização"
Cohesion: 0.67
Nodes (3): Task 8: registro.py, inicializacao.py (chave Run), app.py CLI, Subir com o Windows (instalar/desinstalar), Instalar na maquina da torre (TelaTorre.exe instalar)

### Community 15 - "test_atualizacao_ui.py"
Cohesion: 0.18
Nodes (14): ErroAtualizacao, Cena, test_achou_mostra_barra_baixa_e_aplica(), test_adia_em_manutencao_ou_com_configuracao_aberta(), test_desligado_nao_busca(), test_falha_no_aplicar_continua_na_versao_atual(), aplicar(), test_falha_no_download_fecha_a_barra_sem_aviso() (+6 more)

### Community 16 - "atualizador.py"
Cohesion: 0.19
Nodes (6): _abrir(), baixar_e_verificar(), versao_tupla(), test_abrir_recusa_host_fora_da_lista(), test_baixa_confere_e_informa_progresso(), test_versao_tupla()

### Community 17 - "test_atualizador.py"
Cohesion: 0.27
Nodes (8): buscar_atualizacao(), release(), test_baixa_com_problema_apaga_arquivo(), test_busca_acha_versao_maior(), test_busca_ignora_igual_menor_rascunho_e_prerelease(), test_busca_release_sem_sha_e_erro(), test_busca_repositorio_invalido(), test_busca_sem_release_publicada()

### Community 18 - "aplicar_e_reiniciar"
Cohesion: 0.20
Nodes (6): aplicar_e_reiniciar(), limpar_temporarios(), test_aplicar_desfaz_se_a_segunda_troca_falha(), test_aplicar_reinicia_com_argumento(), test_aplicar_troca_o_exe(), test_limpar_temporarios()

### Community 19 - "Atualizador automático do TelaTorre — desenho curto"
Cohesion: 0.25
Nodes (7): Abordagens, Atualizador automático do TelaTorre — desenho curto, Decisões de como, Deixado ao construtor, Fora do escopo, Objetivos, Por quê

### Community 20 - "Resposta"
Cohesion: 0.25
Nodes (3): rede(), abrir(), Resposta

### Community 21 - "EstadoZona"
Cohesion: 0.51
Nodes (5): carregar_estado(), EstadoZona, salvar_estado(), test_estado_corrompido_vazio(), test_estado_ida_e_volta_so_hwnd()

### Community 23 - "SistemaFalso"
Cohesion: 0.15
Nodes (5): chave_conteudo(), grupo_janelas(), JanelaFalsa, SistemaFalso, test_chave_conteudo()

### Community 24 - "inicializacao.py"
Cohesion: 0.36
Nodes (7): comando_inicio(), desinstalar(), instalado(), instalar(), chave(), test_comando_inicio_em_desenvolvimento(), test_instalar_e_desinstalar()

### Community 38 - "hora_de_verificar"
Cohesion: 0.33
Nodes (5): Review Focus, Task 1: Núcleo `telatorre/atualizador.py`, Task 4: Exe e verificação real, hora_de_verificar(), test_hora_de_verificar()

## Knowledge Gaps
- **13 isolated node(s):** `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2`, `pyinstaller==6.22.3`, `pytest==9.2.0` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 165 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Retangulo` connect `Editor da parede e geometria` to `Processos e Sistema real`, `Linha de comando e pastas`, `Janelas Win32 e DPI`, `Vigia e seus testes`, `SistemaFalso`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `Retangulo` (e.g. with `parede_confere()` and `parede_padrao()`) actually correct?**
  _`Retangulo` has 13 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Processos e Sistema real` be split into smaller, more focused modules?**
  _Cohesion score 0.0629746835443038 - nodes in this community are weakly interconnected._
- **Why does `JanelaConfig` connect `JanelaConfig` to `inicializacao.py`, `Editor da parede e geometria`, `Linha de comando e pastas`, `Controlador`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Config` (e.g. with `SistemaWindows` and `Vigia`) actually correct?**
  _`Config` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `Editor da parede e geometria` be split into smaller, more focused modules?**
  _Cohesion score 0.07945566286215978 - nodes in this community are weakly interconnected._