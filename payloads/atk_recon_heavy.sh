#!/bin/bash
echo "[*] Starting Advanced Recon (OS, WiFi, Bluetooth, Network)..."

DATA_FILE="/tmp/recon_data.txt"
HTML_FILE="/tmp/recon_report.html"

{
echo "=== OPERATING SYSTEM ==="
lsb_release -a 2>/dev/null || cat /etc/os-release
uname -a
echo ""

echo "=== HARDWARE INFO ==="
lscpu | grep "Model name"
free -h
echo ""

echo "=== CURRENT USER & PRIVILEGES ==="
whoami
id
echo ""

echo "=== NETWORK INTERFACES & IPs ==="
ip -brief address
echo ""

echo "=== ROUTING TABLE ==="
ip route
echo ""

echo "=== WIFI NETWORKS (NEARBY) ==="
if command -v nmcli &> /dev/null; then
    # ضفنا timeout 5 عشان ميعملش بلوك لو كارت الواي فاي مش موجود
    timeout 5 nmcli -t -f SSID,BSSID,SIGNAL,SECURITY dev wifi list --rescan yes 2>/dev/null || echo "WiFi scan skipped (Timeout or no adapter)."
else
    echo "nmcli not installed."
fi
echo ""

echo "=== BLUETOOTH DEVICES (KNOWN) ==="
if command -v bluetoothctl &> /dev/null; then
    # ضفنا timeout 5 هنا كمان
    timeout 5 bluetoothctl devices 2>/dev/null || echo "Bluetooth scan skipped (Timeout)."
else
    echo "bluetoothctl not installed."
fi
echo ""

echo "=== ACTIVE USB DEVICES ==="
lsusb
echo ""

echo "=== LOGGED IN USERS ==="
who
echo ""

echo "=== TOP 10 PROCESSES ==="
ps aux --sort=-%cpu | head -n 11
} > "$DATA_FILE"

# توليد تقرير HTML
python3 -c "
import datetime

data_file = '$DATA_FILE'
html_file = '$HTML_FILE'

try:
    with open(data_file, 'r', errors='replace') as f:
        raw_data = f.read()
except Exception as e:
    print(f'Error reading data: {e}')
    exit(1)

html = f'''<!DOCTYPE html>
<html>
<head>
    <title>Kali Recon Report</title>
    <style>
        body {{ font-family: 'Courier New', Courier, monospace; background-color: #1a0000; color: #ff4d4d; padding: 20px; }}
        h1 {{ color: #ff4d4d; border-bottom: 2px solid #ff4d4d; padding-bottom: 10px; }}
        .container {{ max-width: 1000px; margin: auto; background: #0d0000; padding: 30px; border-radius: 10px; border: 1px solid #330000; }}
        .meta {{ color: #999; margin-bottom: 20px; }}
        pre {{ background: #000; color: #00ff00; padding: 15px; border-radius: 5px; overflow-x: auto; border: 1px solid #333; }}
    </style>
</head>
<body>
    <div class='container'>
        <h1>KALI TARGET - ADVANCED RECON REPORT</h1>
        <div class='meta'>Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
        <pre>{raw_data}</pre>
    </div>
</body>
</html>'''

with open(html_file, 'w') as f:
    f.write(html)

print('[+] Recon complete!')
print(f'[+] Report saved to: {html_file}')
"

echo ""
echo "=== RAW DATA ==="
cat "$DATA_FILE"
