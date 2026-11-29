#!/usr/bin/env bash
# ==============================================================================
#  🎙️ Whisper AI Queue - One-Click Automated Installer for Linux
# ==============================================================================

set -e

# Colors for terminal output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

clear
echo -e "${CYAN}====================================================================${NC}"
echo -e "${CYAN}     🎙️ Whisper AI - Transcription Center & Smart Queue 2.0        ${NC}"
echo -e "${CYAN}               Automated Linux Installation Script                  ${NC}"
echo -e "${CYAN}====================================================================${NC}"
echo ""

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"

# 1. Detect Linux Distribution
echo -e "${BLUE}[1/5] Detecting Linux distribution and package manager...${NC}"
DISTRO=""
if [ -f /etc/os-release ]; then
    . /etc/os-release
    DISTRO=$ID
fi

echo -e "Detected OS: ${YELLOW}$NAME ($DISTRO)${NC}"

# 2. Check and Install System Dependencies (ffmpeg, kdialog, python3-venv)
echo ""
echo -e "${BLUE}[2/5] Checking and installing required system packages (ffmpeg, kdialog, python3)...${NC}"

install_packages() {
    case "$DISTRO" in
        arch|manjaro|endeavouros|garuda)
            echo "Installing packages using pacman..."
            sudo pacman -S --needed --noconfirm ffmpeg kdialog python python-pip
            ;;
        ubuntu|debian|linuxmint|pop|elementary|zorin)
            echo "Installing packages using apt..."
            sudo apt-get update
            sudo apt-get install -y ffmpeg kdialog python3 python3-pip python3-venv libxcb-cursor0
            ;;
        fedora|rhel|centos|almalinux|rocky)
            echo "Installing packages using dnf..."
            sudo dnf install -y ffmpeg kdialog python3 python3-pip
            ;;
        opensuse*|suse)
            echo "Installing packages using zypper..."
            sudo zypper install -y ffmpeg kdialog python3 python3-pip
            ;;
        *)
            echo -e "${YELLOW}Warning: Distribution not automatically recognized. Please ensure 'ffmpeg', 'kdialog' and 'python3-venv' are installed.${NC}"
            ;;
    esac
}

# Prompt user for system package installation if sudo is required
if ! command -v ffmpeg &> /dev/null || ! command -v kdialog &> /dev/null; then
    echo -e "${YELLOW}System packages (ffmpeg/kdialog) are missing. Running package manager with sudo...${NC}"
    install_packages
else
    echo -e "${GREEN}✓ System utilities (ffmpeg, kdialog) are already installed.${NC}"
fi

# 3. Create Python Virtual Environment (.venv)
echo ""
echo -e "${BLUE}[3/5] Setting up dedicated Python Virtual Environment (.venv)...${NC}"
VENV_DIR="$APP_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo -e "${GREEN}✓ Virtual environment created at $VENV_DIR${NC}"
else
    echo -e "${GREEN}✓ Existing virtual environment found.${NC}"
fi

# 4. Install Python Dependencies
echo ""
echo -e "${BLUE}[4/5] Installing Python dependencies (Faster-Whisper, CTranslate2, etc.)...${NC}"
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$APP_DIR/requirements.txt"
echo -e "${GREEN}✓ Python dependencies successfully installed.${NC}"

# 5. Setup Desktop Shortcuts and Right-Click Context Menu
echo ""
echo -e "${BLUE}[5/5] Configuring system integration (App Launcher & Right-Click menu)...${NC}"
chmod +x "$APP_DIR/queue_whisper.py"
chmod +x "$APP_DIR/scripts/install_integration.sh"
chmod +x "$APP_DIR/scripts/uninstall_integration.sh"

bash "$APP_DIR/scripts/install_integration.sh"
chmod +x "$APP_DIR/run.sh"

echo ""
echo -e "${GREEN}====================================================================${NC}"
echo -e "${GREEN}               🎉 INSTALLATION COMPLETED SUCCESSFULLY!              ${NC}"
echo -e "${GREEN}====================================================================${NC}"
echo ""
echo -e "You can now launch the application in any of the following ways:"
echo -e "  1. Search for ${CYAN}'Whisper AI'${NC} in your Linux Application Menu"
echo -e "  2. Right-click any audio/video in Dolphin/Nautilus/Nemo and select ${CYAN}'Transcribe with Whisper AI'${NC}"
echo -e "  3. Run ${CYAN}./run.sh${NC} inside this folder"
echo ""
