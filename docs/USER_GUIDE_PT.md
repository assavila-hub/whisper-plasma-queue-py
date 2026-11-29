# 📖 Manual do Usuário - Whisper AI Queue 2.0

[🇺🇸 English](USER_GUIDE.md) | [🇧🇷 Português (Brasil)](USER_GUIDE_PT.md) | [🇪🇸 Español](USER_GUIDE_ES.md)

Bem-vindo ao **Manual Completo do Usuário** do **Whisper AI Queue**. Este guia explica como instalar, configurar e utilizar todos os recursos do aplicativo de forma simples e direta, mesmo para iniciantes no Linux.

---

## 📑 Índice
1. [Instalação Fácil em 1 Clique (Para Iniciantes)](#1-instalação-fácil-em-1-clique-para-iniciantes)
2. [Visão Geral da Interface](#2-visão-geral-da-interface)
3. [Adicionando Arquivos e Pastas](#3-adicionando-arquivos-e-pastas)
4. [Integração com o Botão Direito do Mouse](#4-integração-com-o-botão-direito-do-mouse)
5. [Gerenciamento e Reordenação da Fila](#5-gerenciamento-e-reordenação-da-fila)
6. [Modelos Whisper e Modos de Precisão](#6-modelos-whisper-e-modos-de-precisão)
7. [Formatos de Exportação e Padrão de Legendas](#7-formatos-de-exportação-e-padrão-de-legendas)
8. [Editor Integrado e Pré-Visualização em Tempo Real](#8-editor-integrado-e-pré-visualização-em-tempo-real)
9. [Resumos com IA Local (Ollama)](#9-resumos-com-ia-local-ollama)
10. [Ações Automáticas Pós-Fila (Suspender / Desligar)](#10-ações-automáticas-pós-fila-suspender--desligar)
11. [Perguntas Frequentes & Resolução de Problemas](#11-perguntas-frequentes--resolução-de-problemas)

---

## 1. Instalação Fácil em 1 Clique (Para Iniciantes)

Disponibilizamos um instalador totalmente automatizado que configura pacotes do sistema, ambiente virtual Python, dependências e atalhos do sistema.

1. Abra o terminal na pasta do projeto.
2. Execute o comando:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
3. Digite sua senha caso o sistema solicite a instalação do `ffmpeg` e `kdialog`.
4. Pronto! O aplicativo estará disponível no **Menu de Aplicativos** do seu sistema pesquisando por **"Whisper AI"**, ou executando `./run.sh`.

---

## 2. Visão Geral da Interface

A interface foi projetada com o tema escuro moderno (Catppuccin Mocha):

- **Barra Superior:** Botões de ação (`Adicionar Arquivos`, `Adicionar Pasta`, `Limpar Concluídos`, `Pausar/Retomar`, `📜 Histórico`), seletor de **Idioma do App** (`Português`, `English`, `Español`) e campo de busca rápida.
- **Barra de Resumo do Lote:** Mostra contadores em tempo real de itens aguardando, processando e concluídos, duração total da mídia e tempo restante estimado.
- **Painel de Opções & IA (Expansível):** Permite configurar modelos Whisper, precisão (Rápido vs Alta Precisão), motor de aceleração (GPU CUDA ou CPU), quebra de legendas (`Máx. Chars/Linha`), `🗣️ Diarização (Locutores)`, `Perfis` de configuração, `Prompt Inicial`, `URL/Modelo Ollama` (com atualização `🔄`) e pasta de saída personalizada.
- **Área Central (Dropzone e Tabela):** Se a fila estiver vazia, exibe uma área central pontilhada para arrastar arquivos. Quando há arquivos, exibe a tabela com progresso, velocidade (`x`), tempo gasto, restante (ETA), CPU e RAM.
- **Preview em Tempo Real:** Exibe o texto reconhecido instantaneamente com os timestamps conforme a IA transcreve.
- **Rodapé:** Exibe o motor ativo (`🚀 Motor: CUDA (float16)` ou `⚙️ Motor: CPU (int8)`) e o consumo total de hardware.

---

## 3. Adicionando Arquivos e Pastas

Você pode adicionar arquivos de áudio ou vídeo de 3 formas:

1. **Arrastar e Soltar:** Arraste arquivos ou pastas inteiras diretamente para dentro da janela do aplicativo.
2. **Botões da Barra Superior:** Clique em `➕ Adicionar Arquivos` ou `📁 Adicionar Pasta` para abrir o seletor nativo do KDE Plasma.
3. **Menu do Botão Direito:** Clique com o botão direito nos arquivos no gerenciador de arquivos (Dolphin, Nautilus ou Nemo).

> **Formatos de Mídia Suportados:**
> - **Vídeo:** `.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`, `.flv`, `.wmv`, `.ts`, `.m4v`, `.3gp`, `.ogv`
> - **Áudio:** `.mp3`, `.wav`, `.m4a`, `.aac`, `.flac`, `.ogg`, `.opus`, `.wma`, `.aiff`, `.alac`, `.m4b`

---

## 4. Integração com o Botão Direito do Mouse

Após executar o instalador, você pode transcrever arquivos diretamente pelo gerenciador de arquivos:

- **KDE Plasma (Dolphin):** Selecione os arquivos ➔ Botão direito ➔ `Ações` ➔ `Transcrever com Whisper AI`.
- **GNOME (Nautilus):** Selecione os arquivos ➔ Botão direito ➔ `Scripts` ➔ `Transcrever com Whisper AI`.
- **Cinnamon (Nemo):** Selecione os arquivos ➔ Botão direito ➔ `Transcrever com Whisper AI`.

Se o aplicativo já estiver aberto, os arquivos serão automaticamente colocados na fila existente sem abrir outra janela.

---

## 5. Gerenciamento e Reordenação da Fila

- **Ordenação por Colunas:** Clique no cabeçalho de qualquer coluna (**Duração**, **Tamanho**, **Arquivo**, etc.) para ordenar a fila. O motor transcreverá os arquivos pendentes **estritamente na nova ordem**!
- **Botões Manuais de Prioridade:** Na coluna de ações rápidas, utilize `▲` (Subir) e `▼` (Descer) para alterar a posição de qualquer item em espera.
- **Ações Rápidas por Linha:**
  - `👁️`: Abre o Visualizador, Editor e Resumo IA.
  - `📁`: Abre o arquivo diretamente na pasta correspondente no Dolphin.
  - `📋`: Copia todo o texto da transcrição para a área de transferência.
  - `✕`: Cancela ou remove o item da fila.
  - `🔄`: Reprocessa um item com erro ou cancelado sem precisar adicioná-lo novamente.

> **Dica:** A leitura de duração (`ffprobe`) ocorre de forma assíncrona em segundo plano ao adicionar pastas grandes, e alterações feitas em `Opções & IA` passam a valer automaticamente para os itens ainda pendentes.

---

## 6. Modelos Whisper e Modos de Precisão

No painel `⚙️ Opções & IA`, você pode configurar:

- **Modelos Disponíveis:**
  - `large-v3-turbo` *(Recomendado)*: Alta velocidade com excelente precisão.
  - `large-v3`: Precisão máxima para áudios difíceis, sotaques ou ruído de fundo.
  - `medium` / `small` / `base` / `tiny`: Modelos mais leves para CPUs modestas.
- **Modos de Precisão:**
  - `⚡ Rápido (Beam 1)`: Velocidade máxima de transcrição.
  - `🎯 Alta Precisão (Beam 5)`: Máxima fidelidade em termos técnicos e vocabulário difícil.
- **Seleção de Dispositivo:**
  - `🤖 Automático`: Seleciona automaticamente GPU NVIDIA CUDA se detectada, ou CPU.
  - `🚀 GPU (CUDA)`: Força uso da GPU com aceleração `float16`.
  - `⚙️ CPU`: Processamento otimizado em múltiplos núcleos com quantização `int8`.
- **Diarização de Locutores, Perfis & Prompt Inicial:**
  - `🗣️ Diarização (Locutores)`: Identificação offline de locutores (`[Speaker 1]`, `[Speaker 2]`, ...) em todos os formatos exportados.
  - **Perfis (Presets):** Perfis prontos (*Meeting PT-BR + AI*, *YouTube Subtitles (42 chars)*, *Fast Podcast*) além dos botões `💾` Salvar e `🗑️` Excluir para seus próprios perfis.
  - **Prompt Inicial:** Informe nomes próprios, siglas ou termos técnicos para aumentar a precisão do reconhecimento.

---

## 7. Formatos de Exportação e Padrão de Legendas

O Whisper AI Queue pode gerar múltiplos formatos simultaneamente:

- **`.srt` (Legendas):** Padrão de legendas com **Quebra Inteligente de Linhas** (máx. 42 caracteres por linha e 2 linhas por bloco, padrão profissional de YouTube/Netflix).
- **`.vtt` (WebVTT):** Formato para players web e HTML5.
- **`.txt` (Texto Puro):** Transcrição contínua em parágrafos limpos.
- **`.md` (Markdown):** Documento estruturado com cabeçalho de metadados e timestamps clicáveis.
- **`.csv` (Planilhas):** Tabela estruturada com colunas `[ID, Inicio, Fim, Texto]`.
- **`.json` (Dados Completos):** JSON estruturado contendo timestamps por palavra (*Word Timestamps*).

---

## 8. Editor Integrado e Pré-Visualização em Tempo Real

Ao dar duplo clique em um item concluído (ou clicar em `👁️`), abre-se o **Visualizador e Editor**:

- **Contador em Tempo Real:** Palavras e caracteres contabilizados dinamicamente.
- **Localizar no Texto:** Campo de busca (`🔍 Localizar`) para encontrar termos rapidamente.
- **Edição e Salvamento Direto:** Altere o texto diretamente e clique em `💾 Salvar Alterações` para atualizar o arquivo ativo (`.txt`, `.md`, `.srt` ou `.vtt`) no disco.
- **Cópia Rápida:** Botão `📋 Copiar Texto` para enviar tudo para a área de transferência.
- **Histórico Persistente (`📜 Histórico`):** Botão na barra superior para buscar, reabrir, editar ou resumir qualquer uma das últimas 200 transcrições concluídas.

---

## 9. Resumos com IA Local (Ollama)

Gere resumos executivos, tópicos principais e ações sem enviar dados para a internet:

1. Instale o Ollama:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```
2. Baixe um modelo local (ex: Llama 3.2):
   ```bash
   ollama pull llama3.2
   ```
3. Selecione a URL e o modelo instalado no seletor **Modelo Ollama** (clique em `🔄` para atualizar via `GET /api/tags`).
4. Abra qualquer transcrição concluída no Whisper AI Queue e clique em **`🤖 Gerar Resumo com IA`**.
5. Transcrições longas (> 12.000 caracteres) são resumidas automaticamente por etapas (*map-reduce*), e o resumo é salvo como `<nome_do_arquivo>_summary.md`.

---

## 10. Ações Automáticas Pós-Fila (Suspender / Desligar)

Para filas longas e processamentos noturnos, selecione uma opção em **Ação ao Concluir Fila**:
- `🔔 Tocar Som`: Toca um aviso sonoro ao finalizar.
- `😴 Suspender Computador`: Coloca o computador em modo de suspensão 10 segundos após o término.
- `🔌 Desligar Computador`: Desliga o computador 10 segundos após o término.
- `⚪ Nenhuma Ação`: Mantém o sistema ligado normalmente.

---

## 11. Perguntas Frequentes & Resolução de Problemas

#### Como alterar o idioma da interface?
Use o seletor **`🌐 Idioma do App`** no topo da barra de ferramentas para alternar entre **Português**, **Inglês** e **Espanhol**.

#### Onde ficam salvas as configurações?
As preferências e o histórico de transcrições ficam salvos em `~/.config/whisper_queue/`.

#### Como saber se a GPU está sendo utilizada?
Observe a barra de rodapé do aplicativo: quando a GPU estiver ativa, será exibido `🚀 Motor: CUDA (float16)`.
