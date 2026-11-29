# 📖 Whisper AI Queue - Complete User Manual

[🇺🇸 English](USER_GUIDE.md) | [🇧🇷 Português (Brasil)](USER_GUIDE_PT.md) | [🇪🇸 Español](USER_GUIDE_ES.md)

Welcome to the **Whisper AI Queue** user manual. This guide will walk you through installing, configuring, and using all the advanced features of the transcription center in simple steps, even if you are a beginner on Linux.

---

## 📑 Table of Contents
1. [Quick 1-Click Installation (For Beginners)](#1-quick-1-click-installation-for-beginners)
2. [Interface Overview](#2-interface-overview)
3. [Adding Files & Folders](#3-adding-files--folders)
4. [Right-Click Context Menu Integration](#4-right-click-context-menu-integration)
5. [Queue Management & Priority Ordering](#5-queue-management--priority-ordering)
6. [Whisper Models & Precision Modes](#6-whisper-models--precision-modes)
7. [Export Formats & Subtitle Standards](#7-export-formats--subtitle-standards)
8. [Integrated Text Editor & Live Stream Preview](#8-integrated-text-editor--live-stream-preview)
9. [Local AI Summarization with Ollama](#9-local-ai-summarization-with-ollama)
10. [Automated Post-Queue Actions (Sleep / Shutdown)](#10-automated-post-queue-actions-sleep--shutdown)
11. [Troubleshooting & FAQ](#11-troubleshooting--faq)

---

## 1. Quick 1-Click Installation (For Beginners)

We provide a **1-Click automated installer** that sets up everything (system packages, Python virtual environment, dependencies, and desktop shortcuts).

1. Open your Linux terminal in the project folder.
2. Run:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
3. Type your password when prompted to install `ffmpeg` and `kdialog` (if not already installed).
4. That's it! You can now start the app by searching **"Whisper AI"** in your application launcher or by running `./run.sh`.

---

## 2. Interface Overview

The interface is built using a dark aesthetic (Catppuccin Mocha) designed to be easy on the eyes:

- **Top Toolbar:** Quick action buttons (`Add Files`, `Add Folder`, `Clear Completed`, `Pause/Resume Queue`, `📜 History`), UI Language Selector (`English`, `Português`, `Español`), and real-time Search Box.
- **Batch Summary Bar:** Dynamic counters showing items pending, processing, completed, total audio duration, and estimated remaining time.
- **Options & AI Panel (Expandable):** Customize models, hardware engine (GPU/CPU), subtitle wrapping (`Max Chars/Line`), `🗣️ Speaker Diarization`, configuration `Presets`, `Initial Prompt`, `Ollama URL`/`Model` (with `🔄` auto-discovery), output folders, and post-batch actions.
- **Dropzone & Main Table:** When the queue is empty, a welcoming dashed dropzone is displayed. When files are loaded, an interactive table tracks progress, ETA, speed multiplier, and hardware resource usage.
- **Live Stream Preview:** Displays recognized text in real time with timestamps as the AI processes each segment.
- **Footer:** Monitors real-time CPU/RAM usage and current AI engine backend.

---

## 3. Adding Files & Folders

There are 3 ways to add audio and video files:

1. **Drag and Drop:** Simply drag files or entire folders directly into the application window.
2. **Top Toolbar Buttons:** Click `➕ Add Files` or `📁 Add Folder` to open the native KDE Plasma file picker with Dolphin bookmarks and search.
3. **Right-Click Context Menu:** Right-click files directly inside your file manager (Dolphin, Nautilus, Nemo).

> **Supported Formats:**
> - **Video:** `.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`, `.flv`, `.wmv`, `.ts`, `.m4v`, `.3gp`, `.ogv`
> - **Audio:** `.mp3`, `.wav`, `.m4a`, `.aac`, `.flac`, `.ogg`, `.opus`, `.wma`, `.aiff`, `.alac`, `.m4b`

---

## 4. Right-Click Context Menu Integration

Once installed, you can transcribe any media file without opening the application manually:

- **KDE Plasma (Dolphin):** Select your media files ➔ Right-Click ➔ `Actions` ➔ `Transcribe with Whisper AI`.
- **GNOME (Nautilus):** Select files ➔ Right-Click ➔ `Scripts` ➔ `Transcribe with Whisper AI`.
- **Cinnamon (Nemo):** Select files ➔ Right-Click ➔ `Transcribe with Whisper AI`.

If the app is already open, new files will be automatically appended to the active queue!

---

## 5. Queue Management & Priority Ordering

- **Sorting by Columns:** Click on any table column header (**Duration**, **Size**, **Filename**, etc.) to immediately reorder the entire queue. The engine will automatically process pending items in the exact sorted order!
- **Manual Priority Buttons:** In the `Quick Actions` column, use `▲` (Move Up) and `▼` (Move Down) to reorder any pending item manually.
- **Quick Row Actions:**
  - `👁️`: Open Integrated Editor & AI Summary dialog.
  - `📁`: Open the media file's folder in Dolphin.
  - `📋`: Copy full transcript text to clipboard.
  - `✕`: Cancel or remove task from queue.
  - `🔄`: Retry a failed or canceled item without re-adding it.

> **Tip:** Metadata probing (`ffprobe`) runs asynchronously in the background when adding large folders, and any changes made in `Options & AI` automatically apply to pending items when their turn starts.

---

## 6. Whisper Models & Precision Modes

Under `⚙️ Options & AI`, you can configure:

- **Whisper Models:**
  - `large-v3-turbo` *(Recommended)*: Maximum speed with near-perfect accuracy.
  - `large-v3`: Highest precision for difficult accents and background noise.
  - `medium` / `small` / `base` / `tiny`: Lightweight models ideal for low-end CPUs.
- **Precision Modes:**
  - `⚡ Fast (Beam 1)`: Ultra-fast transcription.
  - `🎯 High Precision (Beam 5)`: Maximum accuracy for complex speech.
- **Device Engine:**
  - `🤖 Automatic`: Automatically selects NVIDIA CUDA GPU if available, or CPU otherwise.
  - `🚀 GPU (CUDA)`: Forces GPU hardware acceleration (`float16`).
  - `⚙️ CPU`: Optimized multi-threaded CPU inference (`int8`).
- **Speaker Diarization, Presets & Initial Prompt:**
  - `🗣️ Speaker Diarization`: Offline speaker labeling (`[Speaker 1]`, `[Speaker 2]`, ...) across all exported formats.
  - **Presets:** Built-in profiles (*Meeting PT-BR + AI*, *YouTube Subtitles (42 chars)*, *Fast Podcast*) plus `💾` Save and `🗑️` Delete for your own custom presets.
  - **Initial Prompt:** Provide names, acronyms, or domain-specific terms to boost Whisper recognition accuracy.

---

## 7. Export Formats & Subtitle Standards

Whisper AI Queue can export multiple formats simultaneously:

- **`.srt` (Subtitles):** Standard subtitle format with **Smart Line Wrapping** (automatically splits lines to stay under 42 characters per line and 2 lines max, respecting Netflix/YouTube broadcast standards).
- **`.vtt` (WebVTT):** Web-compatible subtitle format.
- **`.txt` (Plain Text):** Clean paragraph text without timestamps.
- **`.md` (Markdown):** Formatted documentation with metadata headers and clickable timestamp links.
- **`.csv` (Spreadsheet):** Tabular data with `[ID, Start, End, Text]` columns.
- **`.json` (Data & Timestamps):** Complete JSON structure including word-level timestamps (*Word Timestamps*).

---

## 8. Integrated Text Editor & Live Stream Preview

Double-clicking any completed task in the table (or clicking `👁️`) opens the **Integrated Viewer & Editor**:

- **Real-Time Word Counter:** Live count of words and characters.
- **Find in Text:** Fast search box (`🔍 Find`) to locate keywords inside long transcripts.
- **Direct Editing & Saving:** Edit text directly and click `💾 Save Changes` to update the active transcript file (`.txt`, `.md`, `.srt`, or `.vtt`) on disk.
- **Quick Copy:** Click `📋 Copy Text` to send the whole text to the clipboard.
- **Persistent History (`📜 History`):** Open the History dialog from the top toolbar to search, reopen, edit, or summarize any of your last 200 completed transcriptions.

---

## 9. Local AI Summarization with Ollama

You can generate executive summaries, key bullet points, and action items locally without sending data to external servers:

1. Install Ollama:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```
2. Pull your preferred model (e.g. Llama 3.2):
   ```bash
   ollama pull llama3.2
   ```
3. Select your Ollama URL and installed model from the **Ollama Model** dropdown (click `🔄` to refresh from `GET /api/tags`).
4. Open any completed transcript in Whisper AI Queue and click **`🤖 Generate AI Summary`**.
5. Long transcripts (> 12,000 characters) are automatically summarized using **map-reduce chunking**, and the result is saved as `<media_name>_summary.md`.

---

## 10. Automated Post-Queue Actions (Sleep / Shutdown)

For large batch processing (such as overnight queues), select an option in **On Queue Completion**:
- `🔔 Play Sound`: Plays a notification sound when all files finish.
- `😴 Suspend Computer`: Puts the computer into sleep mode 10 seconds after completion.
- `🔌 Shutdown Computer`: Powers off the system 10 seconds after completion.
- `⚪ No Action`: Leaves the system running normally.

---

## 11. Troubleshooting & FAQ

#### Q: How do I change the interface language?
**A:** Use the `🌐 App Language` dropdown on the top toolbar to switch between **English**, **Português**, and **Español** instantly.

#### Q: Where are configuration files stored?
**A:** Your settings and transcription history are saved in `~/.config/whisper_queue/`.

#### Q: Why is my GPU not being used?
**A:** Ensure your NVIDIA proprietary drivers and CUDA toolkit are installed (`nvidia-smi`). If CUDA is detected, the engine badge in the footer will show `🚀 Engine: CUDA (float16)`.
