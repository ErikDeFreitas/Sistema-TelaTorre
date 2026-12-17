# Graph Report - Sistema-TelaTorre  (2026-12-17)

## Corpus Check
- Corpus is ~18,782 words - fits in a single context window. You may not need a graph.

## Summary
- 534 nodes · 1599 edges · 15 communities (13 shown, 2 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 165 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Processos e Sistema real
- Editor da parede e geometria
- Linha de comando e pastas
- Janelas Win32 e DPI
- Plano e design do projeto
- Janela de configuração
- Vigia e seus testes
- Bandeja e aplicação
- Estado e bibliotecas base
- Senha
- Interface Sistema e falso
- Inicialização com o Windows
- Tarefa de inicialização

## God Nodes (most connected - your core abstractions)
1. `Retangulo` - 64 edges
2. `Zona` - 63 edges
3. `Config` - 45 edges
4. `Site` - 43 edges
5. `Programa` - 41 edges
6. `JanelaConfig` - 38 edges
7. `montar()` - 38 edges
8. `Layout` - 31 edges
9. `Vigia` - 27 edges
10. `parede_padrao()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `JanelaFalsa` --uses--> `Retangulo`  [INFERRED]
  tests/fakes.py → telatorre/modelo.py
- `SistemaFalso` --uses--> `Retangulo`  [INFERRED]
  tests/fakes.py → telatorre/modelo.py
- `_perto()` --uses--> `Retangulo`  [INFERRED]
  tests/test_janelas_windows.py → telatorre/modelo.py
- `test_posicionar_encaixa_exato()` --uses--> `Retangulo`  [INFERRED]
  tests/test_janelas_windows.py → telatorre/modelo.py
- `test_sistema_real_com_notepad()` --uses--> `Retangulo`  [INFERRED]
  tests/test_processos.py → telatorre/modelo.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Regras de autocorrecao do vigia** — docs_superpowers_specs_2026_12_16_telatorre_design_vigia, docs_superpowers_plans_2026_12_17_telatorre_backoff_exponencial, docs_superpowers_specs_2026_12_16_telatorre_design_recuo_automatico, docs_superpowers_specs_2026_12_16_telatorre_design_parede_nao_confere, docs_superpowers_specs_2026_12_16_telatorre_design_modo_manutencao [INFERRED 0.85]
- **Abordagens consideradas (Python, C#, PowerToys)** — docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_python, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_csharp, docs_superpowers_specs_2026_12_16_telatorre_design_abordagem_powertoys [EXTRACTED 1.00]
- **Camada Windows real atras da interface Sistema** — docs_superpowers_plans_2026_12_17_telatorre_arquitetura_nucleo_puro, docs_superpowers_plans_2026_12_17_telatorre_task4_estado_sistema, docs_superpowers_plans_2026_12_17_telatorre_task6_windows_janelas, docs_superpowers_plans_2026_12_17_telatorre_task7_processos_sistema [INFERRED 0.85]

## Communities (15 total, 2 thin omitted)

### Community 0 - "Processos e Sistema real"
Cohesion: 0.06
Nodes (39): listar(), Programa, Site, abrir_programa(), abrir_site(), ambiente_limpo(), argumentos_site(), encerrar_arvore() (+31 more)

### Community 1 - "Editor da parede e geometria"
Cohesion: 0.10
Nodes (38): Layout, MonitorParede, Retangulo, conflitos(), _faixa(), layout_inicial(), localizar_painel(), novo_id() (+30 more)

### Community 2 - "Linha de comando e pastas"
Cohesion: 0.09
Nodes (34): avisar(), main(), _redefinir_senha(), caminho_config(), caminho_estado(), pasta_dados(), pasta_logs(), pasta_perfis() (+26 more)

### Community 3 - "Janelas Win32 e DPI"
Cohesion: 0.08
Nodes (28): garantir_dpi_por_monitor(), _aplicar(), _classe(), _escondida_pelo_dwm(), info(), _janela_principal(), coletar(), minimizar() (+20 more)

### Community 4 - "Plano e design do projeto"
Cohesion: 0.05
Nodes (35): Backoff min(5*2^falhas, 300) s, TelaTorre plano de construcao, Review Focus (parede, abertura lenta, backoff, config corrompido, perfil compartilhado), Task 10: JanelaConfig e EditorParede, Task 11: TelaTorre.spec, gerar_exe.ps1, README, Task 1: caminhos e modelo da configuracao (modelo.py), Task 2: parede.py (numeracao, zonas, retangulos), Task 3: senha.py (pbkdf2_sha256) (+27 more)

### Community 5 - "Janela de configuração"
Cohesion: 0.09
Nodes (3): listar(), FormZona, JanelaConfig

### Community 6 - "Vigia e seus testes"
Cohesion: 0.15
Nodes (38): Zona, StatusVigia, Relogio, avancar(), montar(), test_abre_o_que_falta_e_posiciona(), test_adota_janela_ja_aberta(), test_arrumar_tudo_ignora_recuo_e_sai_da_manutencao() (+30 more)

### Community 7 - "Bandeja e aplicação"
Cohesion: 0.10
Nodes (5): ObservadorMovimento, Config, Controlador, Bandeja, Vigia

### Community 8 - "Estado e bibliotecas base"
Cohesion: 0.11
Nodes (9): carregar_estado(), EstadoZona, salvar_estado(), configurar_log(), remover_log(), desenhar_icone(), test_log_cria_arquivo(), test_estado_corrompido_vazio() (+1 more)

### Community 9 - "Senha"
Cohesion: 0.15
Nodes (18): _derivar(), gerar_hash(), senha_valida(), verificar(), _aviso(), criar_dialogo(), criar_senha(), decidir_modo() (+10 more)

### Community 10 - "Interface Sistema e falso"
Cohesion: 0.13
Nodes (4): chave_conteudo(), grupo_janelas(), JanelaFalsa, SistemaFalso

### Community 11 - "Inicialização com o Windows"
Cohesion: 0.24
Nodes (8): comando_inicio(), desinstalar(), instalado(), instalar(), dados_temporarios(), chave(), test_comando_inicio_em_desenvolvimento(), test_instalar_e_desinstalar()

### Community 12 - "Tarefa de inicialização"
Cohesion: 0.67
Nodes (3): Task 8: registro.py, inicializacao.py (chave Run), app.py CLI, Subir com o Windows (instalar/desinstalar), Instalar na maquina da torre (TelaTorre.exe instalar)

## Knowledge Gaps
- **13 isolated node(s):** `Instalar na maquina da torre (TelaTorre.exe instalar)`, `Cor do icone mostra estado (verde/amarelo/vermelho)`, `Esqueci a senha (redefinir-senha)`, `Arquivos em C:\TelaTorre\dados (config.json, estado.json, perfis, logs)`, `Limitacoes (admin, zona em uma tela, console Python)` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 102 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Retangulo` connect `Editor da parede e geometria` to `Processos e Sistema real`, `Linha de comando e pastas`, `Janelas Win32 e DPI`, `Janela de configuração`, `Vigia e seus testes`, `Bandeja e aplicação`, `Estado e bibliotecas base`, `Interface Sistema e falso`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Retangulo` (e.g. with `posicionar()` and `parede_confere()`) actually correct?**
  _`Retangulo` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Instalar na maquina da torre (TelaTorre.exe instalar)`, `Cor do icone mostra estado (verde/amarelo/vermelho)`, `Esqueci a senha (redefinir-senha)` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Processos e Sistema real` be split into smaller, more focused modules?**
  _Cohesion score 0.061419753086419754 - nodes in this community are weakly interconnected._
- **Why does `JanelaConfig` connect `Janela de configuração` to `Editor da parede e geometria`, `Vigia e seus testes`, `Bandeja e aplicação`, `Estado e bibliotecas base`, `Senha`, `Inicialização com o Windows`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Zona` (e.g. with `resumo_conteudo()` and `zona_do_painel()`) actually correct?**
  _`Zona` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Editor da parede e geometria` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._