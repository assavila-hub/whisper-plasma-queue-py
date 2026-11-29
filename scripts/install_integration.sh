#!/usr/bin/env bash
# ==============================================================================
# Script de Instalação e Integração com o Menu de Contexto (Botão Direito)
# Suporte: KDE Plasma (Dolphin), GNOME (Nautilus), Cinnamon (Nemo) e Menu de Apps
# ==============================================================================

set -e

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT_PATH="$APP_DIR/queue_whisper.py"

# Garante permissão de execução no script principal
chmod +x "$SCRIPT_PATH"

echo "🎙️ Instalando integrações do Whisper AI Queue..."

# Detecta se existe ambiente virtual no diretório ou usa python3 do sistema
if [ -f "$APP_DIR/venv/bin/python" ]; then
    PYTHON_EXEC="$APP_DIR/venv/bin/python"
elif [ -f "$APP_DIR/.venv/bin/python" ]; then
    PYTHON_EXEC="$APP_DIR/.venv/bin/python"
elif [ -f "$HOME/whisper-env/bin/python" ]; then
    PYTHON_EXEC="$HOME/whisper-env/bin/python"
else
    PYTHON_EXEC="$(which python3)"
fi

echo "🐍 Executável Python selecionado: $PYTHON_EXEC"

# 1. Integração com o Menu de Aplicativos (Desktop Entry)
APPS_DIR="$HOME/.local/share/applications"
mkdir -p "$APPS_DIR"
rm -f "$APPS_DIR/whisper-ai.desktop"
cat <<EOF > "$APPS_DIR/whisper-ai-pi.desktop"
[Desktop Entry]
Type=Application
Version=1.0
Name=Whisper AI - PI
Name[pt_BR]=Whisper AI - PI
Name[es]=Whisper AI - PI
Comment=Smart Batch Audio & Video Transcription (Python)
Comment[pt_BR]=Transcrição inteligente de áudios e vídeos em lote (Python)
Exec=$PYTHON_EXEC "$SCRIPT_PATH" %F
Icon=audio-x-generic
Terminal=false
Categories=AudioVideo;Audio;AudioVideoEditing;Utility;
MimeType=audio/mp4;audio/mpeg;audio/ogg;audio/flac;audio/x-wav;video/mp4;video/x-matroska;video/quicktime;video/webm;video/x-msvideo;
EOF
chmod +x "$APPS_DIR/whisper-ai-pi.desktop"
echo "✅ Atalho no menu de aplicativos instalado em: $APPS_DIR/whisper-ai-pi.desktop"

# 2. Integração com o Botão Direito no KDE Plasma (Dolphin / Konqueror)
KDE_MENU_DIR="$HOME/.local/share/kio/servicemenus"
mkdir -p "$KDE_MENU_DIR"
cat <<EOF > "$KDE_MENU_DIR/whisper_transcribe.desktop"
[Desktop Entry]
Type=Service
ServiceTypes=KonqPopupMenu/Plugin
MimeType=audio/*;video/*;application/ogg;application/x-ogg;
Actions=TranscribeWhisper;
X-KDE-Priority=TopLevel

[Desktop Action TranscribeWhisper]
Name=Transcrever com Whisper AI - PI
Name[pt_BR]=Transcrever com Whisper AI - PI
Name[en]=Transcribe with Whisper AI - PI
Name[es]=Transcribir con Whisper AI - PI
Icon=audio-x-generic
Exec=$PYTHON_EXEC "$SCRIPT_PATH" %F
EOF
chmod +x "$KDE_MENU_DIR/whisper_transcribe.desktop"
echo "✅ Ação do botão direito (KDE Dolphin) instalada em: $KDE_MENU_DIR/whisper_transcribe.desktop"

# 3. Integração com o Botão Direito no GNOME (Nautilus Scripts)
NAUTILUS_SCRIPTS_DIR="$HOME/.local/share/nautilus/scripts"
mkdir -p "$NAUTILUS_SCRIPTS_DIR"
cat <<EOF > "$NAUTILUS_SCRIPTS_DIR/Transcrever com Whisper AI"
#!/usr/bin/env bash
$PYTHON_EXEC "$SCRIPT_PATH" "\$@"
EOF
chmod +x "$NAUTILUS_SCRIPTS_DIR/Transcrever com Whisper AI"
echo "✅ Script de botão direito (GNOME Nautilus) instalado em: $NAUTILUS_SCRIPTS_DIR"

# 4. Integração com o Botão Direito no Cinnamon (Nemo Actions)
NEMO_ACTIONS_DIR="$HOME/.local/share/nemo/actions"
mkdir -p "$NEMO_ACTIONS_DIR"
cat <<EOF > "$NEMO_ACTIONS_DIR/whisper_transcribe.nemo_action"
[Nemo Action]
Name=Transcrever com Whisper AI
Comment=Transcrever arquivos de áudio e vídeo selecionados
Exec=$PYTHON_EXEC "$SCRIPT_PATH" %F
Icon-Name=audio-x-generic
Selection=notnone
Extensions=mp4;mkv;avi;mov;webm;mp3;wav;m4a;flac;aac;ogg;opus;
EOF
echo "✅ Ação de botão direito (Cinnamon Nemo) instalada em: $NEMO_ACTIONS_DIR"

# Atualiza bancos de dados de desktop se disponíveis
which update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS_DIR" || true
which kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 || true
which kbuildsycoca5 >/dev/null 2>&1 && kbuildsycoca5 || true

echo ""
echo "🎉 Instalação concluída com sucesso!"
echo "Agora você pode clicar com o botão direito em qualquer vídeo/áudio e selecionar 'Transcrever com Whisper AI'."
