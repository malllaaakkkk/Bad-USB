#!/bin/bash
# Reconnaissance script - collects system info
# Outputs JSON for dashboard
OUT_JSON="/tmp/recon_result.json"

{
    echo "[*] Collecting recon data..."
} >&2

python3 << 'PYEOF'
import json, subprocess, datetime, os, re

def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"

data = {
    "script": "atk_recon_heavy.sh",
    "timestamp": datetime.datetime.now().isoformat(),
    "target": os.environ.get("TARGET_IP", "kali"),
    "status": "success",
    "sections": {}
}

# OS
os_release = run("cat /etc/os-release")
os_name = re.search(r'PRETTY_NAME="(.+)"', os_release)
data["sections"]["os"] = {
    "name": os_name.group(1) if os_name else "Unknown",
    "kernel": run("uname -r"),
    "arch": run("uname -m"),
    "hostname": run("hostname")
}

# Hardware
cpu = run("lscpu | grep 'Model name' | cut -d: -f2").strip()
mem = run("free -h | awk '/Mem:/ {print $2}'")
data["sections"]["hardware"] = {
    "cpu": cpu or "Unknown",
    "ram_total": mem,
    "disk": run("df -h / | awk 'NR==2 {print $2}'")
}

# User
data["sections"]["user"] = {
    "name": run("whoami"),
    "uid": run("id -u"),
    "groups": run("id -Gn").split(),
    "sudo_l": run("sudo -n -l 2>/dev/null | head -20")
}

# Network
interfaces = []
ip_out = run("ip -j address 2>/dev/null")
try:
    ip_data = json.loads(ip_out)
    for iface in ip_data:
        if iface.get("addr_info"):
            for addr in iface["addr_info"]:
                interfaces.append({
                    "name": iface.get("ifname"),
                    "ip": addr.get("local"),
                    "family": addr.get("family"),
                    "mac": iface.get("address")
                })
except:
    interfaces.append({"raw": run("ip -brief address")})

data["sections"]["network"] = {
    "interfaces": interfaces,
    "gateway": run("ip route | awk '/default/ {print $3}'"),
    "dns": run("cat /etc/resolv.conf | grep nameserver").splitlines()
}

# WiFi
wifi = []
nmcli_out = run("nmcli -t -f SSID,BSSID,SIGNAL,SECURITY dev wifi list --rescan no 2>/dev/null")
for line in nmcli_out.splitlines():
    parts = line.split(":")
    if len(parts) >= 4 and parts[0]:
        wifi.append({
            "ssid": parts[0],
            "bssid": parts[1],
            "signal": parts[2],
            "security": parts[3]
        })
data["sections"]["wifi"] = wifi

# Bluetooth
bt = []
bt_out = run("bluetoothctl devices 2>/dev/null")
for line in bt_out.splitlines():
    m = re.match(r"Device (\S+) (.+)", line)
    if m:
        bt.append({"mac": m.group(1), "name": m.group(2)})
data["sections"]["bluetooth"] = bt

# USB
usb = []
usb_out = run("lsusb 2>/dev/null")
for line in usb_out.splitlines():
    usb.append({"raw": line})
data["sections"]["usb"] = usb

# Logged in users
data["sections"]["users_logged"] = run("who").splitlines()

# Top processes
top_procs = []
ps_out = run("ps aux --sort=-%cpu | head -11 | tail -10")
for line in ps_out.splitlines():
    parts = line.split(None, 10)
    if len(parts) >= 11:
        top_procs.append({
            "user": parts[0],
            "pid": parts[1],
            "cpu": parts[2],
            "mem": parts[3],
            "cmd": parts[10][:100]
        })
data["sections"]["top_processes"] = top_procs

with open("/tmp/recon_result.json", "w") as f:
    json.dump(data, f, indent=2)

print(json.dumps(data))
PYEOF

echo "[+] Recon complete: /tmp/recon_result.json"