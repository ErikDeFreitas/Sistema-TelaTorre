# Atualizador automático do TelaTorre — desenho curto

Status: aprovado pelo usuário em 17/12/2026 ("Pode seguir").

## Por quê
A máquina da torre fica sozinha e ligada por dias. Versões novas precisam chegar sem alguém ir até ela
trocar o exe. Quando o TelaTorre achar uma versão nova, mostra uma barra com o progresso do download.

## Objetivos
- Procurar a última Release pública de `ErikDeFreitas/Sistema-TelaTorre` ao abrir e a cada N horas (padrão 6).
- Achou versão maior: janela por cima de tudo, no monitor mais à esquerda, "Atualizando o TelaTorre para a
  versão X", barra de progresso e MB baixados. Sem senha, sem confirmação, sem cancelar.
- Confere o `.sha256` da Release, troca o exe, reinicia. As janelas da parede continuam abertas e o vigia novo
  as retoma pelo estado salvo.
- Falha (sem internet, hash errado, sem permissão): registra no log, fecha a janela, tenta na próxima verificação.
- Menu da bandeja: "Procurar atualização agora" (pede senha) com resposta "já está na versão mais nova" ou o erro.
- Ajustes: liga/desliga a verificação automática e o intervalo em horas.
- Em modo manutenção ou com a configuração aberta, a atualização automática espera.

## Fora do escopo
- Voltar para uma versão anterior; canal de testes (pre-release); repositório privado/token.
- Atualizar quando rodando pelo Python (só o exe se atualiza).

## Abordagens
1. **Reaproveitar o atualizador do Tcm-ui** (`tcm_ui/atualizador.py` + `atualizacao_ui.py`), copiando para
   `telatorre/atualizador.py` e adaptando a interface (bandeja em vez de janela principal). **Escolhida:** já
   provado em produção, mesmo formato de Release (exe + .sha256), sem dependência nova.
2. Depender do pacote `tcm_ui`: traria a biblioteca visual inteira e o tema para um programa de bandeja. Descartada.
3. Atualizador separado (exe auxiliar que troca o principal): mais um arquivo para distribuir. Descartada —
   o Windows deixa renomear o exe em uso, então o próprio programa se troca.

## Decisões de como
- Troca: o exe em uso vira `TelaTorre.exe.antigo`, o baixado (`.novo`) assume o nome; `.antigo` é apagado na
  próxima abertura. Falhou a segunda troca: desfaz a primeira.
- Reinício: o novo processo recebe `--apos-atualizar` e espera (até 15 s) a instância antiga liberar o nome da
  instância única antes de seguir; sem isso ele acharia a antiga ainda viva e fecharia.
- Antes de sair, a instância antiga para o observador de movimento e salva o estado do vigia.
- Downloads só de hosts do GitHub, só https; tamanho entre 5 MB e 300 MB; arquivo precisa começar com `MZ`.

## Deixado ao construtor
- Textos exatos das mensagens; layout da janelinha.
