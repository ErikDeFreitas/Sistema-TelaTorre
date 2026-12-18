# Graph Report - Sistema-TelaTorre  (2026-12-18)

## Corpus Check
- 54 files · ~28,446 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 3, .ini 1, .ico 1)

## Summary
- 806 nodes · 2231 edges · 49 communities (27 shown, 22 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 157 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8bc10e4e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Config
- Editor da parede e geometria
- Zona
- Retangulo
- Plano e design do projeto
- test_app_cli.py
- Midia
- Controlador
- Vigia
- test_visual_tcm.py
- Atualizacao
- vigia.py
- Tarefa de inicialização
- test_atualizacao_ui.py
- atualizador.py
- test_atualizador.py
- aplicar_e_reiniciar
- Atualizador automático do TelaTorre — desenho curto
- Resposta
- Bandeja
- CLAUDE.md
- test_janelas_windows.py
- Programa
- pytest
- json
- caminhos.py
- JanelaConfig
- modelo.py
- inicializacao.py
- gerar_icone.py
- aplicacao.py
- .__init__
- Atualizador automático — Implementation Plan
- Review Focus
- registro.py

## God Nodes (most connected - your core abstractions)
1. `Retangulo` - 76 edges
2. `Zona` - 67 edges
3. `Programa` - 47 edges
4. `Site` - 46 edges
5. `Config` - 44 edges
6. `montar()` - 39 edges
7. `Midia` - 38 edges
8. `JanelaConfig` - 37 edges
9. `Layout` - 33 edges
10. `parede_padrao()` - 29 edges

## Surprising Connections (you probably didn't know these)
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `ErroAtualizacao`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Atualizador automático — Implementation Plan` --references--> `Controlador`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/aplicacao.py
- `Task 2: Ajustes e argumento `--apos-atualizar`` --references--> `aguardar_instancia_sair()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/aplicacao.py
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `_abrir()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Task 3: Interface e ligação` --references--> `Atualizacao`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/atualizacao.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Abordagens consideradas (Python, C#, PowerToys)** — docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_python, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_csharp, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_powertoys [EXTRACTED 1.00]
- **Camada Windows real atras da interface Sistema** — docs_superpowers_plans_2026_12_17_telatorre_arquitetura_nucleo_puro, docs_superpowers_plans_2026_12_17_telatorre_task4_estado_sistema, docs_superpowers_plans_2026_12_17_telatorre_task6_windows_janelas, docs_superpowers_plans_2026_12_17_telatorre_task7_processos_sistema [INFERRED 0.85]
- **Regras de autocorrecao do vigia** — docs_superpowers_specs_2026_12_16_telatorre_design_vigia, docs_superpowers_plans_2026_12_17_telatorre_backoff_exponencial, docs_superpowers_specs_2026_12_16_telatorre_design_recuo_automatico, docs_superpowers_specs_2026_12_16_telatorre_design_parede_nao_confere, docs_superpowers_specs_2026_12_16_telatorre_design_modo_manutencao [INFERRED 0.85]

## Communities (49 total, 22 thin omitted)

### Community 0 - "Config"
Cohesion: 0.23
Nodes (15): Ajustes, carregar_config(), Config, salvar_config(), sincronizar_senha(), test_sincronizar_senha_le_do_disco(), _config(), test_ajustes_de_atualizacao_padrao_e_ida_e_volta() (+7 more)

### Community 1 - "Editor da parede e geometria"
Cohesion: 0.09
Nodes (38): MonitorParede, conflitos(), _contorno(), _faixa(), layout_inicial(), localizar_painel(), paineis_entre(), paineis_livres() (+30 more)

### Community 2 - "Zona"
Cohesion: 0.12
Nodes (46): Layout, Zona, zona_do_painel(), StatusVigia, Relogio, test_proximo_nome_zona(), test_zona_do_painel(), avancar() (+38 more)

### Community 3 - "Retangulo"
Cohesion: 0.07
Nodes (40): _ajustar_recorte(), _aplicar(), _classe(), _definir_recorte(), definir_topo(), _escondida_pelo_dwm(), info(), _janela_principal() (+32 more)

### Community 4 - "Plano e design do projeto"
Cohesion: 0.05
Nodes (35): Backoff min(5*2^falhas, 300) s, TelaTorre plano de construcao, Review Focus (parede, abertura lenta, backoff, config corrompido, perfil compartilhado), Task 10: JanelaConfig e EditorParede, Task 11: TelaTorre.spec, gerar_exe.ps1, README, Task 1: caminhos e modelo da configuracao (modelo.py), Task 2: parede.py (numeracao, zonas, retangulos), Task 3: senha.py (pbkdf2_sha256) (+27 more)

### Community 5 - "test_app_cli.py"
Cohesion: 0.18
Nodes (10): Task 2: Ajustes e argumento `--apos-atualizar`, avisar(), main(), _redefinir_senha(), aguardar_instancia_sair(), test_aguardar_instancia_sair(), test_apos_atualizar_abre_a_interface_esperando_a_antiga(), test_argumento_desconhecido() (+2 more)

### Community 6 - "Midia"
Cohesion: 0.09
Nodes (17): formato_ok(), pagina_html(), perfil_midia(), site_da_midia(), _uri(), chave_conteudo(), grupo_janelas(), Midia (+9 more)

### Community 9 - "test_visual_tcm.py"
Cohesion: 0.07
Nodes (34): _derivar(), gerar_hash(), senha_valida(), verificar(), _caixa(), _aviso(), criar_dialogo(), criar_senha() (+26 more)

### Community 10 - "Atualizacao"
Cohesion: 0.08
Nodes (5): Task 3: Interface e ligação, Atualizacao, DialogoAtualizacao, _mb(), buscar()

### Community 11 - "vigia.py"
Cohesion: 0.15
Nodes (3): Sistema, _espera(), _fora_do_lugar()

### Community 12 - "Tarefa de inicialização"
Cohesion: 0.67
Nodes (3): Task 8: registro.py, inicializacao.py (chave Run), app.py CLI, Subir com o Windows (instalar/desinstalar), Instalar na maquina da torre (TelaTorre.exe instalar)

### Community 15 - "test_atualizacao_ui.py"
Cohesion: 0.15
Nodes (15): ErroAtualizacao, app(), Cena, test_achou_mostra_barra_baixa_e_aplica(), test_adia_em_manutencao_ou_com_configuracao_aberta(), test_desligado_nao_busca(), test_falha_no_aplicar_continua_na_versao_atual(), aplicar() (+7 more)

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

### Community 23 - "test_janelas_windows.py"
Cohesion: 0.24
Nodes (7): garantir_dpi_por_monitor(), _avisar_instancia_existente(), executar(), _instancia_existe(), bloco_de_notas(), _esperar(), test_dpi_por_monitor()

### Community 24 - "Programa"
Cohesion: 0.06
Nodes (50): listar(), Programa, Site, abrir_programa(), abrir_site(), ambiente_limpo(), argumentos_site(), comando_programa() (+42 more)

### Community 29 - "json"
Cohesion: 0.39
Nodes (6): carregar_estado(), EstadoZona, salvar_estado(), _encerrar_processo(), test_estado_corrompido_vazio(), test_estado_ida_e_volta_so_hwnd()

### Community 32 - "caminhos.py"
Cohesion: 0.40
Nodes (7): caminho_config(), caminho_estado(), pasta_dados(), pasta_logs(), pasta_midia(), pasta_perfis(), test_pasta_dados_usa_variavel()

### Community 35 - "JanelaConfig"
Cohesion: 0.07
Nodes (10): perfil_padrao(), listar(), novo_id(), _formulario(), FormZona, _indice_tipo(), JanelaConfig, test_monitores_lista_algum() (+2 more)

### Community 36 - "modelo.py"
Cohesion: 0.36
Nodes (5): config_de_dict(), config_para_dict(), _conteudo_de_dict(), _conteudo_para_dict(), _filtrar()

### Community 37 - "inicializacao.py"
Cohesion: 0.36
Nodes (7): comando_inicio(), desinstalar(), instalado(), instalar(), chave(), test_comando_inicio_em_desenvolvimento(), test_instalar_e_desinstalar()

### Community 38 - "gerar_icone.py"
Cohesion: 0.31
Nodes (4): desenhar(), gravar_ico(), main(), png()

### Community 42 - "Review Focus"
Cohesion: 0.33
Nodes (5): Review Focus, Task 1: Núcleo `telatorre/atualizador.py`, Task 4: Exe e verificação real, hora_de_verificar(), test_hora_de_verificar()

### Community 48 - "registro.py"
Cohesion: 0.36
Nodes (3): configurar_log(), remover_log(), test_log_cria_arquivo()

## Knowledge Gaps
- **13 isolated node(s):** `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2`, `pyinstaller==6.22.3`, `pytest==9.2.0` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 191 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Retangulo` connect `Retangulo` to `Config`, `Editor da parede e geometria`, `Zona`, `JanelaConfig`, `modelo.py`, `Midia`, `aplicacao.py`, `test_visual_tcm.py`, `vigia.py`, `test_janelas_windows.py`, `Programa`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Retangulo` (e.g. with `parede_confere()` and `parede_padrao()`) actually correct?**
  _`Retangulo` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Editor da parede e geometria` be split into smaller, more focused modules?**
  _Cohesion score 0.09013914095583787 - nodes in this community are weakly interconnected._
- **Why does `JanelaConfig` connect `JanelaConfig` to `test_visual_tcm.py`, `Controlador`, `inicializacao.py`, `aplicacao.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Zona` (e.g. with `resumo_conteudo()` and `zona_do_painel()`) actually correct?**
  _`Zona` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Zona` be split into smaller, more focused modules?**
  _Cohesion score 0.12191582002902758 - nodes in this community are weakly interconnected._