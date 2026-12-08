#!/bin/bash
echo "[*] Checking for privilege escalation vectors..."
echo -e "\n=== SUDO VERSION ==="
sudo -V 2>/dev/null | head -n 1
echo -e "\n=== SUDO PERMISSIONS ==="
sudo -l 2>/dev/null
echo -e "\n=== SUID BINARIES ==="
find / -perm -4000 -type f 2>/dev/null
echo -e "\n=== KERNEL VERSION ==="
uname -r
echo -e "\n=== DOCKER ==="
docker ps 2>/dev/null && echo "[!] Docker is present"
echo -e "\n[*] Manual analysis required."