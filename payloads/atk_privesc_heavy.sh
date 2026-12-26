#!/bin/bash
# Privilege escalation checks
# Outputs JSON for dashboard
OUT_JSON="/tmp/privesc_result.json"

echo "[*] Checking for privilege escalation vectors..."

# Collect data
SUDO_VERSION=$(sudo -V 2>/dev/null | head -n 1)
SUDO_PERMS=$(sudo -l 2>/dev/null | head -20)
SUID_BINS=$(find / -perm -4000 -type f 2>/dev/null | head -20 | tr '\n' '|')
KERNEL=$(uname -r)
DOCKER=$(docker ps 2>/dev/null && echo "Docker is present" || echo "Docker not found")

# Build JSON - pass variables as arguments
python3 - "$SUDO_VERSION" "$SUDO_PERMS" "$SUID_BINS" "$KERNEL" "$DOCKER" << 'PYEOF'
import json, datetime, sys

sudo_ver, sudo_perms, suid_bins, kernel, docker = sys.argv[1:6]

result = {
    "script": "atk_privesc_heavy.sh",
    "timestamp": datetime.datetime.now().isoformat(),
    "status": "success",
    "sections": {
        "privesc": {
            "sudo_version": sudo_ver,
            "sudo_permissions": sudo_perms[:1000],
            "suid_binaries": suid_bins.replace('|', '\n')[:1000],
            "kernel": kernel,
            "docker": docker
        }
    }
}

with open("/tmp/privesc_result.json", "w") as f:
    json.dump(result, f, indent=2)

print(json.dumps(result))
PYEOF

echo "[+] Privilege escalation check complete: $OUT_JSON"