# TelaTorre

Gerencia as janelas da parede de painéis da torre de controle. Você define **o que roda em cada região da
parede** e o TelaTorre abre tudo, põe cada janela no lugar e **mantém assim sozinho**: reabre o que fechou
ou travou e devolve ao lugar o que saiu.

A parede tem 8 painéis Full HD (2 filas de 4). Para o Windows são 2 telas de 3840×2160, cada uma com 4
painéis (2×2):

```
        Tela 1                        Tela 2
   ┌─────────┬─────────┐   ┌─────────┬─────────┐
   │    1    │    2    │   │    3    │    4    │
   ├─────────┼─────────┤   ├─────────┼─────────┤
   │    5    │    6    │   │    7    │    8    │
   └─────────┴─────────┘   └─────────┴─────────┘
```

## Instalar na máquina da torre

1. Crie a pasta `C:\TelaTorre` e copie para ela o `TelaTorre.exe`.
2. Abra um PowerShell nessa pasta e rode `.\TelaTorre.exe instalar`. Assim ele sobe sozinho quando o usuário
   entra no Windows. (`.\TelaTorre.exe desinstalar` desfaz.)
3. Dê dois cliques no `TelaTorre.exe`. Aparece um ícone com 8 quadradinhos perto do relógio.
4. Clique com o botão direito no ícone > **Configurar…**. Na primeira vez ele pede para **criar a senha**.
5. Na aba **Parede**, confira se aparecem as duas telas de 3840×2160 e a numeração 1, 2, 5, 6 / 3, 4, 7, 8.
   Se a Tela 1 do Windows não for a metade esquerda da parede, troque os números.
6. Na aba **Layouts**, o layout "Operação padrão" já vem com as zonas A (painel 1), B (5), C (2+6), D (3+7)
   e E (4+8). Clique em cada zona e escolha o conteúdo:
   - **Site:** o endereço. O perfil (onde ficam os logins salvos) é preenchido sozinho.
   - **Programa:** o executável, os argumentos, a pasta de trabalho e, se precisar, um trecho do título da
     janela para reconhecê-la. Um script Python pode ir direto no campo do executável (`.py`, ou `.pyw` para
     rodar sem a janela preta do console): o TelaTorre usa o `.venv` do projeto se houver (na pasta do script
     ou até duas acima), senão o Python instalado, e roda na pasta do script se a pasta de trabalho ficar vazia.
   - **Imagem** ou **Vídeo:** o arquivo (no PC ou numa pasta da rede) e o ajuste: *Encaixar* (inteiro, com
     faixas pretas) ou *Preencher* (ocupa tudo e corta as sobras). No vídeo: repetir sem parar, mostrar os
     controles (pausar, voltar, volume) e com som (vem desligado). Formatos: JPG, PNG, GIF, WEBP, BMP; MP4, WEBM.
     O TelaTorre mostra o arquivo numa janela do Edge e a vigia como um site; se o arquivo sumir, a zona avisa e
     tenta de novo a cada 30 segundos.
7. Clique **Salvar**. As janelas abrem e vão para o lugar.

Na primeira vez, **feche os sites que estavam abertos à mão**: o TelaTorre só cuida das janelas que ele mesmo
abre (os sites) ou do programa configurado.

Os sites abrem no Edge sem abas e sem barra de endereço. Na primeira abertura de cada site faça o login
nele; o login fica guardado para as próximas vezes.

## Uso no dia a dia

Menu do ícone (botão direito):

| Item | O que faz | Senha |
|------|-----------|-------|
| Arrumar tudo agora | reabre o que falta e põe tudo no lugar na hora | não |
| Configurar… | abre a configuração (o vigia fica parado e as janelas "sempre no topo" saem do topo enquanto ela está aberta) | sim |
| Trocar layout | ativa outro layout; janelas que não fazem parte dele são fechadas | sim |
| Modo manutenção | para o vigia por 15 minutos para alguém mexer nas janelas (as "sempre no topo" também saem do topo) | sim |
| Sair | fecha o TelaTorre e as janelas das zonas que ele abriu | sim |

A cor do ícone mostra o estado: **verde** vigiando; **amarelo** em manutenção ou configuração aberta;
**vermelho** as telas não batem com a configuração (parede desligada ou resolução diferente). No vermelho o
TelaTorre não mexe em nada e volta sozinho quando as telas voltarem.

O que o vigia faz a cada 5 segundos:
- janela fechou → reabre;
- janela fora do lugar ou minimizada → devolve;
- janela "não respondendo" por 60 segundos → fecha e reabre;
- se alguém arrastar uma janela com o mouse, ele espera 2 minutos antes de devolvê-la;
- programa que fecha logo depois de abrir → espera cada vez mais entre tentativas (até 5 minutos).

Os tempos podem ser mudados em Configurar > **Ajustes**.

As telas seguem o visual padrão dos sistemas da TCM (pacote [tcm-ui](https://github.com/ErikDeFreitas/Tcm-ui)).
O botão de sol/lua no canto da configuração troca entre tema claro e escuro, e a escolha fica salva.

## Atualização automática

O TelaTorre procura uma versão nova nas Releases do GitHub (`ErikDeFreitas/Sistema-TelaTorre`) ao abrir e
a cada 6 horas. Achou, mostra por cima de tudo, no monitor da esquerda, uma barra com o progresso do
download, confere o arquivo pelo `.sha256`, troca o `TelaTorre.exe` e reinicia sozinho. As janelas da parede
continuam abertas: a versão nova só as retoma.

- Em modo manutenção ou com a configuração aberta, espera e atualiza depois.
- Sem internet ou com arquivo corrompido: registra no log e tenta de novo na próxima vez; nada muda na parede.
- Menu do ícone → **Procurar atualização agora…** (pede a senha) procura na hora e diz o resultado.
- Em **Configurar → Ajustes** dá para desligar a busca automática ou mudar o intervalo, e ver a versão instalada.
- Para lançar uma versão: suba `VERSAO` em `telatorre/__init__.py`, gere o exe e publique uma Release com a tag
  `vX.Y.Z` contendo `TelaTorre.exe` e `TelaTorre.exe.sha256`.

## Esqueci a senha

No PowerShell, na pasta do TelaTorre: `.\TelaTorre.exe redefinir-senha`. A próxima abertura da
configuração pede uma senha nova.

## Arquivos

Tudo fica em `C:\TelaTorre\dados\`:
- `config.json`: layouts, parede e ajustes (com a senha só em forma de hash);
- `estado.json`: quais janelas o TelaTorre está cuidando;
- `perfis\`: logins salvos dos sites (uma pasta por site) e os perfis das imagens e vídeos;
- `midia\`: as páginas que mostram as imagens e os vídeos das zonas;
- `logs\telatorre.log`: o que foi aberto, reaberto e reposicionado e os erros (guarda 7 dias).

Se o `config.json` estragar, o TelaTorre sobe com a configuração inicial e guarda o arquivo estragado como
`config.json.corrompido-<data>`.

## Limitações

- Programas abertos **como administrador** não podem ser movidos pelo TelaTorre, que roda como usuário comum.
- Uma zona usa painéis inteiros que formem um retângulo. Ela pode juntar painéis das duas telas (ex.: 2, 3, 6 e 7 num mosaico só).
- Se o programa Python for de **console** (janela preta), a janela pode não ser reconhecida pelo nome do
  processo; nesse caso use o campo "Título contém" e confira no log.

## Para desenvolver

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m pytest              # testes (inclui os que abrem o Bloco de Notas)
.venv\Scripts\python -m pytest -m "not windows"   # só os testes sem janelas reais
.venv\Scripts\python -m telatorre.app       # roda usando a pasta dados-dev
powershell -ExecutionPolicy Bypass -File scripts\gerar_exe.ps1   # gera dist\TelaTorre.exe
```

O `requirements.txt` instala o tcm-ui direto do GitHub (precisa de `git` no PATH). O exe leva o tema junto
(`--collect-data tcm_ui` no `gerar_exe.ps1`).
