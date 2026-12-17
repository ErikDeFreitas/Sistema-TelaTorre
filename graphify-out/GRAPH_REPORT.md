# Graph Report - Sistema-TelaTorre  (2026-12-17)

## Corpus Check
- 54 files · ~26,976 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 3, .ini 1, .ico 1)

## Summary
- 773 nodes · 2157 edges · 49 communities (29 shown, 20 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 178 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3f035916`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- aplicacao.py
- Editor da parede e geometria
- test_app_cli.py
- Janelas Win32 e DPI
- Plano e design do projeto
- JanelaConfig
- Vigia e seus testes
- Controlador
- DialogoTexto
- Senha
- Atualizacao
- atualizacao.py
- Tarefa de inicialização
- test_atualizacao_ui.py
- atualizador.py
- test_atualizador.py
- aplicar_e_reiniciar
- Atualizador automático do TelaTorre — desenho curto
- Resposta
- pytest
- CLAUDE.md
- SistemaFalso
- Site
- test_modelo.py
- FormZona
- modelo.py
- DialogoAtualizacao
- inicializacao.py
- gerar_icone.py
- caminhos.py
- EstadoZona
- .__init__
- Review Focus
- Bandeja
- .__init__
- aplicar_tema
- .__init__

## God Nodes (most connected - your core abstractions)
1. `Retangulo` - 76 edges
2. `Zona` - 67 edges
3. `Site` - 51 edges
4. `Programa` - 44 edges
5. `Config` - 44 edges
6. `Midia` - 42 edges
7. `JanelaConfig` - 38 edges
8. `montar()` - 38 edges
9. `Layout` - 31 edges
10. `Vigia` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: Interface e ligação` --references--> `Atualizacao`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/atualizacao.py
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `ErroAtualizacao`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Atualizador automático — Implementation Plan` --references--> `Controlador`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/aplicacao.py
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `_abrir()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Task 2: Ajustes e argumento `--apos-atualizar`` --references--> `aguardar_instancia_sair()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/aplicacao.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Abordagens consideradas (Python, C#, PowerToys)** — docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_python, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_csharp, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_powertoys [EXTRACTED 1.00]
- **Camada Windows real atras da interface Sistema** — docs_superpowers_plans_2026_12_17_telatorre_arquitetura_nucleo_puro, docs_superpowers_plans_2026_12_17_telatorre_task4_estado_sistema, docs_superpowers_plans_2026_12_17_telatorre_task6_windows_janelas, docs_superpowers_plans_2026_12_17_telatorre_task7_processos_sistema [INFERRED 0.85]
- **Regras de autocorrecao do vigia** — docs_superpowers_specs_2026_12_16_telatorre_design_vigia, docs_superpowers_plans_2026_12_17_telatorre_backoff_exponencial, docs_superpowers_specs_2026_12_16_telatorre_design_recuo_automatico, docs_superpowers_specs_2026_12_16_telatorre_design_parede_nao_confere, docs_superpowers_specs_2026_12_16_telatorre_design_modo_manutencao [INFERRED 0.85]

## Communities (49 total, 20 thin omitted)

### Community 0 - "aplicacao.py"
Cohesion: 0.14
Nodes (8): garantir_dpi_por_monitor(), configurar_log(), remover_log(), _avisar_instancia_existente(), config_inicial(), executar(), _instancia_existe(), test_log_cria_arquivo()

### Community 1 - "Editor da parede e geometria"
Cohesion: 0.08
Nodes (38): MonitorParede, conflitos(), _contorno(), _faixa(), layout_inicial(), localizar_painel(), novo_id(), paineis_entre() (+30 more)

### Community 2 - "test_app_cli.py"
Cohesion: 0.15
Nodes (12): Task 2: Ajustes e argumento `--apos-atualizar`, avisar(), main(), _redefinir_senha(), aguardar_instancia_sair(), sincronizar_senha(), test_aguardar_instancia_sair(), test_apos_atualizar_abre_a_interface_esperando_a_antiga() (+4 more)

### Community 3 - "Janelas Win32 e DPI"
Cohesion: 0.06
Nodes (42): _ajustar_recorte(), _aplicar(), _classe(), _definir_recorte(), _escondida_pelo_dwm(), info(), _janela_principal(), coletar() (+34 more)

### Community 4 - "Plano e design do projeto"
Cohesion: 0.05
Nodes (35): Backoff min(5*2^falhas, 300) s, TelaTorre plano de construcao, Review Focus (parede, abertura lenta, backoff, config corrompido, perfil compartilhado), Task 10: JanelaConfig e EditorParede, Task 11: TelaTorre.spec, gerar_exe.ps1, README, Task 1: caminhos e modelo da configuracao (modelo.py), Task 2: parede.py (numeracao, zonas, retangulos), Task 3: senha.py (pbkdf2_sha256) (+27 more)

### Community 5 - "JanelaConfig"
Cohesion: 0.17
Nodes (3): avisar(), confirmar(), JanelaConfig

### Community 6 - "Vigia e seus testes"
Cohesion: 0.10
Nodes (43): Layout, Zona, zona_do_painel(), StatusVigia, Vigia, Relogio, test_proximo_nome_zona(), test_zona_do_painel() (+35 more)

### Community 8 - "DialogoTexto"
Cohesion: 0.25
Nodes (5): DialogoTexto, _escolher(), pedir_texto(), _por_cima(), test_dialogo_de_texto_devolve_o_digitado()

### Community 9 - "Senha"
Cohesion: 0.16
Nodes (19): Config, _derivar(), gerar_hash(), senha_valida(), verificar(), _aviso(), criar_dialogo(), criar_senha() (+11 more)

### Community 11 - "atualizacao.py"
Cohesion: 0.32
Nodes (3): _caixa(), _em_thread(), _encerrar_processo()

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

### Community 23 - "SistemaFalso"
Cohesion: 0.16
Nodes (4): chave_conteudo(), grupo_janelas(), JanelaFalsa, SistemaFalso

### Community 24 - "Site"
Cohesion: 0.05
Nodes (54): listar(), formato_ok(), pagina_html(), perfil_midia(), site_da_midia(), _uri(), Midia, Programa (+46 more)

### Community 28 - "test_modelo.py"
Cohesion: 0.28
Nodes (12): Ajustes, carregar_config(), salvar_config(), _config(), test_ajustes_de_atualizacao_padrao_e_ida_e_volta(), test_campos_desconhecidos_e_faltando(), test_config_corrompido_vira_padrao(), test_config_ida_e_volta() (+4 more)

### Community 29 - "FormZona"
Cohesion: 0.15
Nodes (6): perfil_padrao(), FormZona, test_perfil_padrao(), app(), test_formulario_de_imagem_e_video(), test_formulario_mostra_so_os_campos_do_tipo()

### Community 35 - "modelo.py"
Cohesion: 0.17
Nodes (5): config_de_dict(), config_para_dict(), _conteudo_de_dict(), _conteudo_para_dict(), _filtrar()

### Community 36 - "DialogoAtualizacao"
Cohesion: 0.15
Nodes (3): Task 3: Interface e ligação, DialogoAtualizacao, _mb()

### Community 37 - "inicializacao.py"
Cohesion: 0.36
Nodes (7): comando_inicio(), desinstalar(), instalado(), instalar(), chave(), test_comando_inicio_em_desenvolvimento(), test_instalar_e_desinstalar()

### Community 38 - "gerar_icone.py"
Cohesion: 0.31
Nodes (4): desenhar(), gravar_ico(), main(), png()

### Community 39 - "caminhos.py"
Cohesion: 0.40
Nodes (7): caminho_config(), caminho_estado(), pasta_dados(), pasta_logs(), pasta_midia(), pasta_perfis(), test_pasta_dados_usa_variavel()

### Community 40 - "EstadoZona"
Cohesion: 0.51
Nodes (5): carregar_estado(), EstadoZona, salvar_estado(), test_estado_corrompido_vazio(), test_estado_ida_e_volta_so_hwnd()

### Community 42 - "Review Focus"
Cohesion: 0.22
Nodes (7): Atualizador automático — Implementation Plan, Global Constraints, Review Focus, Task 1: Núcleo `telatorre/atualizador.py`, Task 4: Exe e verificação real, hora_de_verificar(), test_hora_de_verificar()

### Community 46 - "aplicar_tema"
Cohesion: 0.33
Nodes (5): _aplicar(), aplicar_tema(), _extra(), test_tema_coloca_o_icone_do_telatorre_nas_janelas(), test_tema_tcm_inclui_estilo_das_abas()

## Knowledge Gaps
- **13 isolated node(s):** `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2`, `pyinstaller==6.22.3`, `pytest==9.2.0` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 185 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Retangulo` connect `Janelas Win32 e DPI` to `aplicacao.py`, `Editor da parede e geometria`, `modelo.py`, `Vigia e seus testes`, `SistemaFalso`, `Site`, `test_modelo.py`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `Retangulo` (e.g. with `abrir_site()` and `argumentos_site()`) actually correct?**
  _`Retangulo` has 12 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `aplicacao.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13768115942028986 - nodes in this community are weakly interconnected._
- **Why does `JanelaConfig` connect `JanelaConfig` to `aplicacao.py`, `Editor da parede e geometria`, `inicializacao.py`, `Vigia e seus testes`, `Controlador`, `Senha`, `.__init__`, `.alternar_manutencao`, `FormZona`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Zona` (e.g. with `resumo_conteudo()` and `zona_do_painel()`) actually correct?**
  _`Zona` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Editor da parede e geometria` be split into smaller, more focused modules?**
  _Cohesion score 0.0761904761904762 - nodes in this community are weakly interconnected._