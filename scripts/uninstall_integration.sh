#!/usr/bin/env bash
# ==============================================================================
# Script de Desinstalação das Integrações do Whisper AI Queue
# ==============================================================================

echo "🧹 Removendo integrações do Whisper AI..."

rm -f "$HOME/.local/share/applications/whisper-ai.desktop"
rm -f "$HOME/.local/share/applications/whisper-ai-pi.desktop"
rm -f "$HOME/.local/share/kio/servicemenus/whisper_transcribe.desktop"
rm -f "$HOME/.local/share/nautilus/scripts/Transcrever com Whisper AI"
rm -f "$HOME/.local/share/nemo/actions/whisper_transcribe.nemo_action"

which update-desktop-database >/dev/null 2>&1 && update-desktop-database "$HOME/.local/share/applications" || true
which kbuildsycoca6 >/dev/null 2>&1 && kbuildsycoca6 || true
which kbuildsycoca5 >/dev/null 2>&1 && kbuildsycoca5 || true

echo "✅ Todas as integrações foram removidas com sucesso."
