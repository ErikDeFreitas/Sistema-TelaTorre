# Graph Report - Sistema-TelaTorre  (2026-12-17)

## Corpus Check
- 49 files · ~22,885 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 3, .ini 1)

## Summary
- 666 nodes · 1842 edges · 25 communities (18 shown, 7 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 179 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `32d1fb45`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Processos e Sistema real
- Editor da parede e geometria
- Linha de comando e pastas
- Janelas Win32 e DPI
- Plano e design do projeto
- Janela de configuração
- Vigia e seus testes
- Bandeja e aplicação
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
- Review Focus
- CLAUDE.md

## God Nodes (most connected - your core abstractions)
1. `Retangulo` - 64 edges
2. `Zona` - 63 edges
3. `Config` - 45 edges
4. `Site` - 43 edges
5. `Programa` - 41 edges
6. `montar()` - 38 edges
7. `JanelaConfig` - 37 edges
8. `Layout` - 31 edges
9. `Vigia` - 26 edges
10. `Controlador` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `ErroAtualizacao`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `_abrir()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Task 2: Ajustes e argumento `--apos-atualizar`` --references--> `aguardar_instancia_sair()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/aplicacao.py
- `Task 1: Núcleo `telatorre/atualizador.py`` --references--> `hora_de_verificar()`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/atualizador.py
- `Atualizador automático — Implementation Plan` --references--> `Controlador`  [INFERRED]
  docs/superpowers/plans/2026-12-17-atualizador.md → telatorre/ui/aplicacao.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Abordagens consideradas (Python, C#, PowerToys)** — docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_python, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_csharp, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_powertoys [EXTRACTED 1.00]
- **Camada Windows real atras da interface Sistema** — docs_superpowers_plans_2026_12_17_telatorre_arquitetura_nucleo_puro, docs_superpowers_plans_2026_12_17_telatorre_task4_estado_sistema, docs_superpowers_plans_2026_12_17_telatorre_task6_windows_janelas, docs_superpowers_plans_2026_12_17_telatorre_task7_processos_sistema [INFERRED 0.85]
- **Regras de autocorrecao do vigia** — docs_superpowers_specs_2026_12_16_telatorre_design_vigia, docs_superpowers_plans_2026_12_17_telatorre_backoff_exponencial, docs_superpowers_specs_2026_12_16_telatorre_design_recuo_automatico, docs_superpowers_specs_2026_12_16_telatorre_design_parede_nao_confere, docs_superpowers_specs_2026_12_16_telatorre_design_modo_manutencao [INFERRED 0.85]

## Communities (25 total, 7 thin omitted)

### Community 0 - "Processos e Sistema real"
Cohesion: 0.08
Nodes (31): listar(), Programa, Site, abrir_programa(), abrir_site(), argumentos_site(), pids_do_perfil(), pids_do_programa() (+23 more)

### Community 1 - "Editor da parede e geometria"
Cohesion: 0.09
Nodes (38): Layout, MonitorParede, Retangulo, conflitos(), _faixa(), layout_inicial(), localizar_painel(), novo_id() (+30 more)

### Community 2 - "Linha de comando e pastas"
Cohesion: 0.05
Nodes (53): Task 2: Ajustes e argumento `--apos-atualizar`, avisar(), main(), _redefinir_senha(), caminho_config(), caminho_estado(), pasta_dados(), pasta_logs() (+45 more)

### Community 3 - "Janelas Win32 e DPI"
Cohesion: 0.06
Nodes (33): garantir_dpi_por_monitor(), _aplicar(), _classe(), _escondida_pelo_dwm(), info(), _janela_principal(), coletar(), minimizar() (+25 more)

### Community 4 - "Plano e design do projeto"
Cohesion: 0.05
Nodes (35): Backoff min(5*2^falhas, 300) s, TelaTorre plano de construcao, Review Focus (parede, abertura lenta, backoff, config corrompido, perfil compartilhado), Task 10: JanelaConfig e EditorParede, Task 11: TelaTorre.spec, gerar_exe.ps1, README, Task 1: caminhos e modelo da configuracao (modelo.py), Task 2: parede.py (numeracao, zonas, retangulos), Task 3: senha.py (pbkdf2_sha256) (+27 more)

### Community 5 - "Janela de configuração"
Cohesion: 0.08
Nodes (8): perfil_padrao(), listar(), coletar(), FormZona, JanelaConfig, MONITORINFO, test_monitores_lista_algum(), test_perfil_padrao()

### Community 6 - "Vigia e seus testes"
Cohesion: 0.07
Nodes (43): chave_conteudo(), grupo_janelas(), Zona, StatusVigia, Vigia, JanelaFalsa, Relogio, SistemaFalso (+35 more)

### Community 7 - "Bandeja e aplicação"
Cohesion: 0.09
Nodes (6): Atualizador automático — Implementation Plan, Global Constraints, ObservadorMovimento, Controlador, Bandeja, desenhar_icone()

### Community 9 - "Senha"
Cohesion: 0.15
Nodes (19): Config, _derivar(), gerar_hash(), senha_valida(), verificar(), _aviso(), criar_dialogo(), criar_senha() (+11 more)

### Community 10 - "Atualizacao"
Cohesion: 0.08
Nodes (5): Task 3: Interface e ligação, Atualizacao, DialogoAtualizacao, _mb(), buscar()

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

### Community 21 - "Review Focus"
Cohesion: 0.33
Nodes (5): Review Focus, Task 1: Núcleo `telatorre/atualizador.py`, Task 4: Exe e verificação real, hora_de_verificar(), test_hora_de_verificar()

## Knowledge Gaps
- **13 isolated node(s):** `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2`, `pyinstaller==6.22.3`, `pytest==9.2.0` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 154 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Retangulo` connect `Editor da parede e geometria` to `Processos e Sistema real`, `Linha de comando e pastas`, `Janelas Win32 e DPI`, `Janela de configuração`, `Vigia e seus testes`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Retangulo` (e.g. with `posicionar()` and `parede_confere()`) actually correct?**
  _`Retangulo` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Task 8: registro.py, inicializacao.py (chave Run), app.py CLI`, `Instalar na maquina da torre (TelaTorre.exe instalar)`, `psutil==7.2.2` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Processos e Sistema real` be split into smaller, more focused modules?**
  _Cohesion score 0.07834101382488479 - nodes in this community are weakly interconnected._
- **Why does `Config` connect `Senha` to `Processos e Sistema real`, `Editor da parede e geometria`, `Linha de comando e pastas`, `Janelas Win32 e DPI`, `Janela de configuração`, `Vigia e seus testes`, `Bandeja e aplicação`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Zona` (e.g. with `resumo_conteudo()` and `zona_do_painel()`) actually correct?**
  _`Zona` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Editor da parede e geometria` be split into smaller, more focused modules?**
  _Cohesion score 0.09182692307692308 - nodes in this community are weakly interconnected._