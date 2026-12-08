#!/bin/bash
REPORT="/tmp/recon_report_$(date +%s).txt"
{
echo "=== KERNEL & OS ==="
uname -a
cat /etc/os-release
echo -e "\n=== USERS ==="
cat /etc/passwd | grep -v "nologin"
echo -e "\n=== SUDOERS ==="
sudo cat /etc/sudoers 2>/dev/null
echo -e "\n=== NETWORK ==="
ip a
ss -tunp
ip route
echo -e "\n=== CRON JOBS ==="
ls -la /etc/cron* 2>/dev/null
crontab -l 2>/dev/null
echo -e "\n=== SUID BINARIES ==="
find / -perm -4000 -type f 2>/dev/null
echo -e "\n=== WRITABLE FILES ==="
find / -writable -type f 2>/dev/null | head -n 20
echo -e "\n=== SSH KEYS ==="
find / -name "id_rsa" -o -name "authorized_keys" 2>/dev/null
} > $REPORT
echo "[+] Recon complete. Report saved at $REPORT"