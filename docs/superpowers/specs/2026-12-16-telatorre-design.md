# TelaTorre: gerenciador de janelas da torre de controle

Data: 16/12/2026. Status: aprovado pelo usuário em 17/12/2026.

## Por que existe

A torre de controle tem uma parede de **8 painéis Full HD** (2 filas de 4). Para o Windows, porém, são só
**2 monitores de 3840×2160**, cada um formado por um bloco 2×2 de painéis (o controlador de vídeo da parede
faz a divisão). Hoje cada programa é aberto e posicionado **na mão**: quando o computador reinicia, um site
trava ou alguém mexe numa janela sem querer, o responsável (o usuário) arruma tudo de novo manualmente.

O TelaTorre resolve isso: você define uma vez **o que roda em cada região da parede**, e o programa abre tudo,
põe cada janela no lugar e **mantém assim sozinho**. Novos arranjos da parede (layouts) devem ser fáceis
de criar e trocar.

Sucesso = depois de ligar o computador ninguém precisa encostar nas janelas da parede; quando algo cai,
volta sozinho em segundos.

## A parede

```
        Monitor 1 (3840×2160)          Monitor 2 (3840×2160)
   ┌───────────┬───────────┐   ┌───────────┬───────────┐
   │ Painel 1  │ Painel 2  │   │ Painel 3  │ Painel 4  │   fila de cima
   ├───────────┼───────────┤   ├───────────┼───────────┤
   │ Painel 5  │ Painel 6  │   │ Painel 7  │ Painel 8  │   fila de baixo
   └───────────┴───────────┘   └───────────┴───────────┘
   cada painel = 1920×1080 pixels reais
```

Configuração de hoje, que deve virar o primeiro layout ("Operação padrão"):

| Zona | Painéis | Conteúdo |
|------|---------|----------|
| A | 1 | site da internet |
| B | 5 | programa em Python (janela própria) |
| C | 2 + 6 | site |
| D | 3 + 7 | site |
| E | 4 + 8 | site |

## Objetivos

1. **Configuração da parede:** detectar os monitores e suas resoluções reais; para cada monitor, definir a
   grade de painéis (padrão 2×2, editável) e a numeração dos painéis como aparecem na parede física
   (para o caso de o Monitor 1 do Windows não ser a metade esquerda da parede).
2. **Layouts com nome:** criar, duplicar, renomear, apagar e ativar layouts. Um layout ativo por vez.
3. **Editor visual:** desenho dos 8 painéis; selecionar painéis vizinhos para formar uma zona; escolher o
   conteúdo de cada zona. Zona = qualquer retângulo de painéis inteiros e vizinhos **dentro do mesmo
   monitor** (1, 2 em pé, 2 deitados, 4). Painéis sem zona ficam vazios (o programa não mexe neles).
4. **Tipos de conteúdo:**
   - **Site:** URL. Abre no Microsoft Edge em modo aplicativo (`--app=URL`, sem abas e sem barra de endereço),
     com um **perfil próprio por site** (`--user-data-dir` próprio; ver "Decisões do assistente"), para os
     sites não se misturarem e os logins ficarem salvos entre um dia e outro.
   - **Programa:** caminho do executável (ou do Python), argumentos e pasta de trabalho; mais uma regra para
     reconhecer a janela (nome do processo e/ou trecho do título), porque há programas que abrem por um
     lançador e criam a janela em outro processo.
   - Opções por zona: tirar barra de título e bordas; manter sempre no topo.
5. **Abrir e posicionar:** ao ativar um layout, abrir o que falta, reaproveitar o que já está aberto e certo,
   fechar o que o TelaTorre abriu e não faz mais parte do layout, e colocar cada janela exatamente no
   retângulo da zona (pixels reais).
6. **Vigia:** a cada poucos segundos (padrão 5 s, configurável), para cada zona:
   - janela sumiu → reabrir;
   - janela fora do lugar ou minimizada → devolver;
   - janela travada (não responde) por mais de um tempo (padrão 60 s) → fechar e reabrir;
   - programa que cai repetidamente → esperar cada vez mais entre tentativas e registrar no log, em vez de
     ficar num ciclo de abre e fecha.
7. **Modo manutenção:** botão (no ícone da bandeja e na janela de configuração) que pausa o vigia, para
   alguém poder mexer nas janelas sem o programa brigar. Volta sozinho depois de um tempo (padrão 15 min)
   ou ao clicar de novo. O vigia também fica pausado enquanto a janela de configuração está aberta.
8. **Botão "Arrumar tudo agora"** no ícone da bandeja.
9. **Subir com o Windows:** comando `TelaTorre.exe instalar` registra a inicialização automática no login
   do usuário; `TelaTorre.exe desinstalar` remove. Ao subir, ativa o último layout ativo.
10. **Senha para alterar:** abrir a configuração, trocar de layout, entrar no modo manutenção e fechar o
    TelaTorre pedem senha. "Arrumar tudo agora" fica livre. A senha é criada na primeira vez que se abre a
    configuração e guardada só como hash (nunca o texto). Esqueceu: rodar `TelaTorre.exe redefinir-senha`
    no próprio computador apaga a senha e a próxima abertura pede uma nova.
11. **Registro (log):** o que foi aberto, reaberto, reposicionado e os erros, em arquivo de texto com
    rotação (guardar alguns dias).

## Fora do escopo desta versão (não-objetivos)

- Zona atravessando os dois monitores (ex.: painéis 2+3). Pode vir depois; juntar dois monitores que o
  Windows trata separados costuma dar problema de escala.
- Dividir um painel em pedaços menores (meio painel). Pode vir depois; o modelo de dados não deve impedir.
- Controlar a parede de outro computador, várias torres, acesso remoto.
- Travar o computador em modo quiosque.
- Atualização automática (como no Sistema-Cross: troca-se o exe).
- Trocar de layout por horário.

## O que tornaria isso um fracasso mesmo funcionando (anti-objetivos)

- O vigia brigar com quem está usando o computador (puxar janela de volta enquanto alguém mexe de propósito).
- Matar um site ou programa que só está demorando para carregar.
- Exigir instalar qualquer coisa além do próprio exe na máquina da torre.
- Mexer em janelas que não são do TelaTorre (outras janelas abertas no computador ficam em paz).
- Configuração que só o desenvolvedor entende (ter que editar arquivo na mão para o uso normal).

## Respostas do usuário à revisão

- **O computador não tem outra tela além da parede.** A janela de configuração e o ícone da bandeja aparecem
  na própria parede: a configuração abre centralizada no Monitor 1, por cima das zonas, e o vigia fica
  pausado enquanto ela está aberta (já previsto). Ninguém usa outros programas por cima dos painéis no dia a
  dia, então "sempre no topo" fica desligado por padrão (opção por zona).
- **Quando algo dá errado, aparece o erro do Windows** (programa parou de responder / fechou), e é raro. Isso
  já é coberto pelo vigia (janela travada ou sumida). Não haverá recarga periódica das páginas nesta versão.
- **O programa Python hoje é aberto à mão.** O usuário vai passar o caminho exato na hora de configurar; o
  campo "Programa" da zona recebe executável, argumentos e pasta. Se ele já estiver aberto, é adotado.
- **Alterar a configuração exige senha** (objetivo 10).

## Restrições

- Windows 10/11, uma máquina, 2 monitores 3840×2160. Escala do Windows pode estar em 150%: o programa deve
  ser **DPI-aware por monitor** (Per-Monitor V2) e trabalhar sempre com pixels reais.
- Navegador: Microsoft Edge (já vem no Windows). Caminho do navegador configurável, para trocar por Chrome
  se precisar.
- Programas abertos como administrador só podem ser movidos por um processo também administrador; o
  TelaTorre roda como usuário comum por padrão, e isso fica documentado.
- Nada de commit/push/release sem o usuário dizer "Salvar versão" (regra do usuário).

## Abordagens consideradas

1. **Programa próprio em Python** (PySide6 + pywin32, empacotado com PyInstaller) — **escolhida.** O usuário
   já domina e já distribui assim no Sistema-Cross. Contra: antivírus às vezes bloqueia exe do PyInstaller
   por engano.
2. **Programa próprio em C# (.NET):** ferramenta nativa para controlar janelas do Windows; um único exe
   autossuficiente. Chegou a ser escolhida, mas o usuário voltou para Python ("vai ser melhor"): é a
   tecnologia que ele mantém hoje e não exige instalar o .NET SDK.
3. **PowerToys Workspaces + script vigia:** rápido de montar, mas são duas peças que não conversam, não
   distingue bem várias janelas do mesmo navegador e trocar de layout vira configurar o PowerToys na mão.
   Descartada.

## Decisões de como construir (já decididas)

- **Python 3.13** (o mesmo do Sistema-Cross). Interface e ícone da bandeja em **PySide6** (Qt), controle das
  janelas do Windows com **pywin32**/ctypes, leitura de processos e linhas de comando com **psutil**.
  Testes com **pytest**, como no Sistema-Cross.
- Distribuição: **PyInstaller** em um único `TelaTorre.exe`, com arquivo `.spec` e script
  `scripts\gerar_exe.ps1`, no mesmo esquema do Sistema-Cross. Roda copiando, sem instalar Python na torre.
- O exe precisa declarar DPI-aware por monitor (manifesto ou chamada no início, antes de criar qualquer
  janela Qt).
- Um processo só: ícone na bandeja (vigia) + janela de configuração aberta pelo ícone.
- Pasta do programa: `C:\TelaTorre\` com o exe; dados em `C:\TelaTorre\dados\` (configuração em JSON,
  perfis do Edge por site em `dados\perfis\`, logs em `dados\logs\`), seguindo o padrão do Sistema-Cross.
- Uma cópia por vez: abrir o exe de novo enquanto um já roda só traz a janela de configuração do que já está
  aberto.

As bibliotecas e a estrutura são escolhas do assistente; o usuário pode corrigir.

## Decisões do assistente após a revisão (o usuário pode corrigir)

- **Janelas que o TelaTorre não abriu:** sites são sempre abertos pelo TelaTorre (perfil próprio), e depois
  de reiniciar ele os reconhece de novo pela pasta de perfil na linha de comando do Edge. Janelas do Edge
  abertas à mão (perfil normal) nunca são tocadas; na primeira vez, feche-as. Programas (ex.: o Python) são
  **adotados** se baterem com a regra da zona (processo + título), mesmo que já estivessem abertos; uma
  vez adotados, valem as mesmas regras de reabrir, reposicionar e fechar ao trocar de layout. O que foi
  aberto/adotado é salvo em `dados\estado.json` para sobreviver a reinícios do TelaTorre.
- **Perfis do Edge (logins salvos) pertencem ao site, não à zona:** cada conteúdo do tipo Site tem um nome
  de perfil (padrão: o domínio do endereço). O mesmo site em outra zona ou outro layout usa o mesmo perfil
  e não pede login de novo. Dois sites diferentes podem compartilhar perfil se o usuário escolher.
- **Monitores mudaram ou sumiram** (controlador da parede desligado, resolução diferente): o vigia **pausa
  e espera**, avisa no ícone da bandeja e no log, e volta sozinho quando a configuração bate de novo.
  Não tenta encaixar janelas numa parede diferente da configurada.
- **Recuo automático:** se alguém mover ou redimensionar à mão uma janela gerenciada, o vigia deixa aquela
  zona em paz por 2 minutos (configurável) antes de devolvê-la. O modo manutenção continua existindo para
  pausar tudo.

## Deixado para quem construir

- Estrutura de pastas do código e organização dos testes.
- Como reconhecer a janela principal do Edge de cada zona (ex.: pelo processo iniciado com aquele
  `--user-data-dir`) e como compensar as bordas invisíveis do Windows 10/11 para a janela encaixar exato.
- Forma de registrar a inicialização automática (chave Run do registro ou Agendador de Tarefas no logon).
- Detalhes visuais do editor, desde que dê para montar o layout só clicando.
- Formato exato do JSON (deve ter versão, para mudar no futuro sem perder configurações).

## Observação de ambiente

A máquina de desenvolvimento já tem Python 3.13. A pasta do projeto ainda não é repositório git.
