# 🎙️ Whisper AI - PI

**Whisper AI - PI** is a modern, fast, and feature-rich desktop, web, and terminal application for batch audio and video transcription on **Linux**, powered by **Python**, **Faster-Whisper (CTranslate2)**, and the shared **Fyne** desktop frontend, featuring GPU (CUDA) / CPU acceleration, native **KDE Plasma (Dolphin)** integration, offline speaker diarization, local AI summarization via **Ollama**, and professional subtitle formatting.

[![Linux](https://img.shields.io/badge/Platform-Linux-orange.svg)](https://kernel.org)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Fyne](https://img.shields.io/badge/GUI-Fyne-blueviolet.svg)](https://fyne.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Twin Versions Available:**
> - 🐍 **Python (`Whisper AI - PI`):** [github.com/assavila-hub/whisper-plasma-queue-py](https://github.com/assavila-hub/whisper-plasma-queue-py) *(This repository)*
> - 🐹 **Golang (`Whisper AI - GO`):** [github.com/assavila-hub/whisper-plasma-queue-go](https://github.com/assavila-hub/whisper-plasma-queue-go)

---

## 🌟 Key Features (100% Parity with Whisper AI - GO)

- 🖥️ **3 Interfaces Sharing One Core:**
  - **Fyne Desktop (`queue_whisper.py`):** Shared Catppuccin Mocha desktop GUI (`whisper-fyne`) backed by Python `QueueEngine` *(100% identical to Whisper AI - GO)*.
  - **Web UI (`queue_whisper_web.py`):** Modern Catppuccin Mocha HTML/CSS/JS local web app *(twin of Wails Desktop)*.
  - **Terminal TUI (`queue_whisper_tui.py`):** Ultra-lightweight `curses` terminal UI *(twin of Bubble Tea TUI)*.
- ⚡ **Extreme Performance:** Direct in-memory FFmpeg stream decoding (no loading massive 4K video containers into RAM).
- 🖱️ **Right-Click Context Menu:** Select files in Dolphin (KDE), Nautilus (GNOME), or Nemo and send them straight to the queue.
- 🌐 **Multi-Language Interface:** Switch between **English (US)**, **Português (Brasil)**, and **Español** in real time.
- 🔀 **Dynamic Queue & Priority Sorting:** Sort by duration, size, or name to change processing sequence, or use `▲` / `▼` priority buttons.
- 🖼️ **Native KDE Dialogs:** 100% native file and folder pickers (`kdialog`) with bookmarks and Dolphin integration.
- 🤖 **Local AI Summaries (Ollama):** Generate executive summaries and action items using local models like `llama3.2` or `qwen2.5` (with automatic map-reduce chunking for long transcripts and dynamic model discovery).
- 🗣️ **Offline Speaker Diarization:** Identify and label speakers (`[Speaker 1]`, `[Speaker 2]`) across `.txt`, `.md`, `.srt`, `.vtt`, `.csv`, and `.json` exports with zero external dependencies.
- 📜 **Persistent History Browser:** Search, reopen, edit, or summarize past transcriptions from `~/.config/whisper_queue/history.json`.
- 🎛️ **Configuration Presets & Retry:** Save/load quick presets (e.g. *Meeting PT-BR + AI*, *YouTube Subtitles*, *Fast Podcast*) and retry failed/canceled items in one click.
- 📝 **Integrated Editor & Live Preview:** Real-time stream viewing, word counter, in-text search, and direct file editing.
- 📦 **Multi-Format Export:** `.srt` (with professional 42-character line wrapping), `.vtt`, `.txt`, `.md` (Markdown), `.csv`, and `.json` (with Word Timestamps).
- 🔌 **Post-Batch Automations:** Play notification sound, suspend (`systemctl suspend`), or power off (`systemctl poweroff`) when batch finishes.
- 💾 **Session Persistence:** Remembers user preferences and transcription history in `~/.config/whisper_queue/`.

---

## 🚀 One-Click Quick Installation (Beginner Friendly)

We provide an automated setup script that installs all system packages, creates a virtual environment, installs dependencies, and configures the desktop menu and right-click actions:

```bash
git clone https://github.com/assavila-hub/whisper-plasma-queue-py.git
cd whisper-plasma-queue-py
chmod +x setup.sh
./setup.sh
```

Once installed, launch any of the **3 Python interfaces**:
```bash
# 1. Fyne Desktop (Default, backed by Python Faster-Whisper)
./run.sh

# 2. Local Web UI (http://127.0.0.1:8765)
.venv/bin/python queue_whisper_web.py

# 3. Terminal TUI (curses)
.venv/bin/python queue_whisper_tui.py
```

---

## 🐧 Linux Distribution Compatibility

| Distribution | Supported Versions | Desktop Environments |
| :--- | :--- | :--- |
| **Arch Linux / Manjaro / EndeavourOS** | Rolling Release (All) | KDE Plasma 5/6, GNOME, XFCE, Cinnamon |
| **Ubuntu / Pop!_OS / Linux Mint** | 22.04 LTS, 24.04 LTS+ | KDE Plasma, GNOME, Cinnamon, XFCE |
| **Debian** | 11 (Bullseye), 12 (Bookworm)+ | KDE Plasma, GNOME, XFCE |
| **Fedora / RHEL / AlmaLinux** | Fedora 38, 39, 40+, RHEL 9+ | KDE Plasma, GNOME |
| **openSUSE** | Leap 15.5+, Tumbleweed | KDE Plasma, GNOME |

---

## 📖 Documentation & User Guide

For a complete walkthrough of all features, workflows, and configuration options, read the **[Complete User Manual (docs/USER_GUIDE.md)](docs/USER_GUIDE.md)** (also available in [Português](docs/USER_GUIDE_PT.md) and [Español](docs/USER_GUIDE_ES.md)).

---

## 🗂️ Project Structure

```text
whisper-plasma-queue-py/
├── queue_whisper.py              # Fyne Desktop launcher (QueueEngine HTTP backend)
├── queue_whisper_web.py          # Local Web UI entrypoint
├── queue_whisper_tui.py          # curses TUI entrypoint
├── setup.sh / run.sh             # Automated installer & launcher
├── docs/                         # Multi-language user manuals (EN, PT-BR, ES)
├── scripts/                      # Desktop & file manager integration scripts
└── whisper_app/                  # core/, workers/, ui/, web/, tui/
```

---

## 🛠️ Manual Installation (For Advanced Users)

### 1. Install System Dependencies
- **Arch / Manjaro:** `sudo pacman -S ffmpeg kdialog python python-pip`
- **Ubuntu / Debian / Mint:** `sudo apt install -y ffmpeg kdialog python3 python3-pip python3-venv`
- **Fedora:** `sudo dnf install -y ffmpeg kdialog python3 python3-pip`

### 2. Setup Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Install Desktop Shortcuts & Context Menu
```bash
chmod +x scripts/install_integration.sh
./scripts/install_integration.sh
```

---

## 🧹 Uninstallation

To remove desktop shortcuts and file manager context menus:
```bash
chmod +x scripts/uninstall_integration.sh
./scripts/uninstall_integration.sh
```

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for details.
