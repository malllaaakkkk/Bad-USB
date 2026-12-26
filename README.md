# Bad-USB C2 Framework

> **Disclaimer:** This project is developed strictly for educational purposes and authorized security testing only. The authors are not responsible for any misuse or illegal activities.

## Overview

Bad-USB C2 Framework is an automated Command and Control (C2) framework that uses an **Arduino Leonardo** to execute payloads on a target Kali Linux machine. The framework provides a real-time web dashboard on Windows to run reconnaissance, exploitation, and persistence scripts.

## Architecture

The project operates in three stages:

1. **Arduino Leonardo (Trigger):** Plugs into the target machine, waits 3 minutes, then simulates keyboard input to open a terminal and execute the bootstrap script.

2. **Kali Linux (Target):** Downloads and runs `loader.sh` from this GitHub repository, which clones the repo and starts `server.py` on port 4444.

3. **Windows Dashboard (Attacker):** Runs a Flask + SocketIO web server on port 5000, automatically detects its IP, and connects to the Kali server to provide a real-time control interface.

```
[ Arduino Leonardo ]
       |
       | (HID attack after 3 min delay)
       v
[ Target: Kali Linux ] ---> runs loader.sh ---> starts server.py (Port 4444)
       ^                                              |
       |                                      (Socket Connection)
       |                                              v
[ Attacker: Windows ] <------------------- web_server.py (Port 5000) + Web UI
```

## Project Structure

```
Bad-USB/
├── arduino_payload/
│   └── arduino_payload.ino       # Arduino HID attack script
├── payloads/
│   ├── atk_recon_heavy.sh        # System and network enumeration
│   ├── atk_bruteforce.sh         # SSH brute force using Hydra
│   ├── atk_persist_heavy.sh      # Backdoor user + cron reverse shell
│   ├── atk_privesc_heavy.sh      # Privilege escalation checks
│   ├── atk_exfil_heavy.sh        # Data exfiltration
│   └── atk_shell.sh              # Reverse shell
├── windows_dashboard/
│   ├── web_server.py             # Flask backend
│   ├── requirements.txt          # Python dependencies
│   ├── templates/index.html      # Dashboard UI
│   ├── static/app.js             # Frontend logic
│   └── static/style.css          # Styling
├── loader.sh                     # Bootstrap script (runs on Kali)
├── server.py                     # C2 server (runs on Kali, port 4444)
└── README.md                     # This file
```

## Prerequisites

- **Hardware:** Arduino Leonardo
- **Target Machine:** Kali Linux with internet connection
- **Attacker Machine:** Windows with Python 3.8+

## How to Run

### Step 1: Start the Windows Dashboard

Open PowerShell in the `windows_dashboard` folder:

```powershell
cd windows_dashboard
pip install -r requirements.txt
python web_server.py
```

Open your browser and go to: **http://localhost:5000**

### Step 2: Flash the Arduino

1. Open `arduino_payload/arduino_payload.ino` in Arduino IDE
2. Select **Board:** Arduino Leonardo
3. Select the correct **Port**
4. Click **Upload**

The script has a built-in 3-minute delay before executing.

### Step 3: Execute on Target (Kali)

1. Plug the Arduino into the Kali machine
2. Wait 3 minutes
3. The Arduino will automatically open a terminal, download `loader.sh`, and start the C2 server
4. The Windows Dashboard will connect automatically

## Using the Dashboard

The dashboard has 5 tabs:

| Tab | Description |
|-----|-------------|
| **Recon** | Shows system information (OS, hardware, network, users) |
| **Scripts** | Run attack payloads |
| **Terminal** | Send raw Linux commands to Kali |
| **History** | View all previous commands and results |
| **Shell** | Interact with reverse shell |

### Changing the Kali IP

Click the **Settings** icon in the top right corner to change the Kali IP address dynamically.

## Key Features

- **Dynamic IP Handling:** The Windows dashboard automatically discovers its IP and sends it to the Kali server
- **Real-time Updates:** Live updates via WebSocket
- **Modular Payloads:** JSON-structured outputs for clean UI rendering
- **Persistent History:** All results are saved in a local SQLite database

## Troubleshooting

**Dashboard says "Disconnected":**
- Ensure `server.py` is running on Kali
- Check that port 4444 is not blocked by firewall
- Verify the Kali IP is correct in Dashboard settings

**Arduino types wrong characters:**
- Make sure you selected "Arduino Leonardo" in Arduino IDE (not Uno)

**Payloads don't run:**
- Kali needs internet connection for the first run to download the repository

## Security Considerations

1. Only use this project on systems you own or have explicit written permission to test
2. Remove all backdoors after testing is complete
3. Never upload passwords or secret keys to GitHub
4. Use isolated networks for testing
5. Ensure you understand local laws regarding penetration testing

## License

MIT License - for educational use only.

---

Built for educational cybersecurity research.
