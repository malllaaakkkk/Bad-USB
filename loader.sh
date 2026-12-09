#!/bin/bash
REPO="https://github.com/malllaaakkkk/Bad-USB.git"
DEST="/tmp/Bad-USB"

# Ensure git is installed
if ! command -v git &>/dev/null; then
    echo "[*] Installing git..."
    sudo apt-get update -qq && sudo apt-get install -y git
fi

# Clone or update the repo
if [ -d "$DEST/.git" ]; then
    echo "[*] Updating repo..."
    cd "$DEST" && git fetch --all && git reset --hard origin/main
else
    echo "[*] Cloning repo..."
    rm -rf "$DEST"
    git clone "$REPO" "$DEST"
fi

cd "$DEST"
chmod +x payloads/*.sh

echo "[*] Starting Kali server on port 4444..."
python3 server.py