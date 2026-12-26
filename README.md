تمام! هكتبلك ملف README.md كامل في بلوك واحد، انسخيه وحطيه في ملف `README.md` في المشروع:

```markdown
# Bad-USB C2 Framework

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.0-black?logo=flask&logoColor=white)
![Arduino](https://img.shields.io/badge/Arduino-Leonardo-00878F?logo=arduino&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)

---

> **DISCLAIMER:** This project is developed strictly for **educational purposes** and **authorized security testing** (e.g., university projects, CTFs, or penetration testing with explicit written permission). The authors are not responsible for any misuse or illegal activities.

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Key Features](#key-features)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage Guide](#usage-guide)
- [Technical Details](#technical-details)
- [Troubleshooting](#troubleshooting)
- [Security Considerations](#security-considerations)
- [Future Improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

**Bad-USB C2 Framework** is an automated, modular attack framework that leverages an **Arduino Leonardo** to execute a payload on a target Linux (Kali) machine. Once executed, it establishes a **Command and Control (C2)** channel back to an attacker's Windows machine, providing a real-time web dashboard to run reconnaissance, exploitation, and persistence scripts.

The framework is designed for:
- **Educational cybersecurity research**
- **Authorized penetration testing**
- **Capture The Flag (CTF) competitions**
- **Security awareness demonstrations**

---

## Architecture

The project operates in a seamless **3-stage pipeline**:

### Stage 1: The Trigger (Arduino Leonardo)
- Plugged into the target machine via USB
- Waits **3 minutes** (to allow the user to connect to the network)
- Simulates keyboard input (HID attack) to open a terminal and execute the bootstrap script

### Stage 2: The Target (Kali Linux)
- Downloads and runs `loader.sh` from this GitHub repository
- `loader.sh` clones the repo, installs dependencies, and starts `server.py` (listening on port **4444**)

### Stage 3: The Attacker (Windows Dashboard)
- Runs a **Flask + SocketIO** web server (`web_server.py`) on port **5000**
- Automatically detects its own IP and sends it to the Kali server
- Provides a real-time UI to execute payloads, view JSON-parsed results, and manage reverse shells

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    ATTACK FLOW                                   │
└─────────────────────────────────────────────────────────────────┘

[ Arduino Leonardo ]
       │
       │ (HID Keystrokes after 3 min delay)
       ▼
[ Target: Kali Linux ] ──── runs loader.sh ────► starts server.py (Port 4444)
       ▲                                              │
       │                                      (Socket Connection)
       │                                              ▼
[ Attacker: Windows ] ◄────────────────── web_server.py (Port 5000) + Web UI
```

---

## Key Features

### Dynamic IP Handling
No need to hardcode IPs. The Windows dashboard automatically discovers its IP and informs the Kali server, ensuring reverse shells and callbacks always reach the right place.

### Real-time Web Dashboard
Clean, responsive UI built with **Flask**, **SocketIO**, and vanilla **JavaScript/CSS**. Updates are pushed to the browser in real-time via WebSockets.

### Modular Payloads
Easily extendable Bash scripts that output structured **JSON** for the dashboard to parse and display beautifully.

### Persistent History
All command outputs and script results are saved in a local **SQLite database** (`kali_results.db`) for later review and analysis.

### Stealthy Execution
Background execution for long-running tasks (like persistence or reverse shells) to avoid blocking the C2 channel.

---

## Project Structure

```
Bad-USB/
│
├── arduino_payload/
│   └── arduino_payload.ino       # HID attack script
│
├── payloads/
│   ├── atk_recon_heavy.sh        # System, network, and hardware enumeration
│   ├── atk_bruteforce.sh         # SSH brute-forcing using Hydra
│   ├── atk_persist_heavy.sh      # Backdoor user + Cron job reverse shell
│   ├── atk_privesc_heavy.sh      # SUID, Sudo, and Kernel vulnerability checks
│   ├── atk_exfil_heavy.sh        # Browser data and SSH key extraction
│   └── atk_shell.sh              # Initiates reverse shell to attacker
│
├── windows_dashboard/
│   ├── web_server.py             # Flask + SocketIO backend
│   ├── requirements.txt          # Python dependencies
│   ├── templates/index.html      # Dashboard UI
│   ├── static/app.js             # Frontend logic
│   └── static/style.css          # Professional styling
│
├── loader.sh                     # Bootstrap script (runs on Kali)
├── server.py                     # C2 Server (runs on Kali, Port 4444)
└── .gitignore                    # Excludes DB, cache, and local configs
```

---

## Prerequisites

### Hardware
- **Arduino Leonardo** (or compatible HID-capable board like Digispark/Rubber Ducky)
- USB cable for connection

### Target Machine
- **Kali Linux** (or any Debian-based distro)
- Active internet connection (for first-time repo cloning)

### Attacker Machine
- **Windows/Linux/macOS**
- **Python 3.8+** installed
- Web browser (Chrome, Firefox, Edge)

---

## Installation

### Step 1: Setup the Windows Dashboard (Attacker)

1. Navigate to the dashboard folder:
   ```bash
   cd windows_dashboard
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the dashboard:
   ```bash
   python web_server.py
   ```

4. Open your browser and navigate to:
   ```
   http://localhost:5000
   ```

### Step 2: Flash the Arduino

1. Open `arduino_payload/arduino_payload.ino` in the **Arduino IDE**
2. Select **Board:** `Arduino Leonardo`
3. Select the correct **Port**
4. Click **Upload**

> **Note:** The script has a built-in **3-minute delay** before executing.

### Step 3: Execute on Target (Kali)

1. Plug the Arduino into the Kali machine
2. Wait for **3 minutes**
3. The Arduino will automatically:
   - Open a terminal
   - Download `loader.sh`
   - Start the C2 server
4. Watch your Windows Dashboard - the status will change to **"Connected"** automatically

---

## Usage Guide

The Dashboard is divided into **5 main tabs**:

### Tab 1: Recon
- Displays parsed, easy-to-read cards of the target's system information
- Includes: **OS**, **Hardware**, **Network**, **Users**, **Processes**
- Click **"Refresh"** to update data
- Click **"Export HTML"** to save the report

### Tab 2: Scripts
- List of available payloads
- Click **"Run"** to execute the script on the target
- Output appears below and is automatically saved

### Tab 3: Terminal
- Send raw Linux commands directly to the Kali machine
- Press **Enter** to execute
- Output appears immediately

### Tab 4: History
- Browse all previously executed commands and script results
- Saved in the local database
- Click on any item to view full details

### Tab 5: Shell
- Interface for interacting with the reverse shell
- Triggered via `atk_shell.sh` from the Scripts tab
- Type commands in the input field

> **Pro Tip:** You can change the target Kali IP dynamically from the Dashboard by clicking the **Settings** icon in the top right corner.

---

## Technical Details

### Communication Protocol

#### Commands from Windows to Kali:
| Command | Description |
|---------|-------------|
| `RUN <script_name>` | Execute a payload script |
| `CMD <command>` | Execute a raw Linux command |
| `REFRESH` | Refresh the list of available scripts |
| `SET_ATTACKER_IP <ip>` | Update the attacker's IP address |
| `EXIT` | Terminate the connection |

#### Responses from Kali to Windows:
```
JSON:<json_data><<<END_OF_OUTPUT>>>
```

### JSON Response Structure

```json
{
  "script": "atk_recon_heavy.sh",
  "timestamp": "2026-12-26T10:30:00",
  "target": "kali",
  "status": "success",
  "sections": {
    "os": {
      "name": "Kali GNU/Linux",
      "kernel": "6.5.0-kali3-amd64",
      "arch": "x86_64",
      "hostname": "kali"
    },
    "network": {
      "interfaces": [
        {"name": "eth0", "ip": "192.168.1.100"}
      ],
      "gateway": "192.168.1.1"
    }
  }
}
```

### Database Schema (SQLite)

**Table:** `results`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Unique identifier (auto-increment) |
| `script` | TEXT | Script name |
| `timestamp` | TEXT | Execution time (ISO 8601) |
| `status` | TEXT | Execution status (success/error/timeout) |
| `json_data` | TEXT | Full result data (JSON format) |

---

## Troubleshooting

### Issue: Dashboard says "Disconnected"

**Solution:**
- Ensure `server.py` is running on Kali
- Verify no firewall is blocking port **4444**
- Check that the Kali IP is correct in Dashboard settings

### Issue: Arduino types gibberish

**Solution:**
- Ensure you selected **"Arduino Leonardo"** in the IDE, not "Arduino Uno"
- Arduino Leonardo supports **HID (Human Interface Device)** emulation

### Issue: Payloads fail to run

**Solution:**
- Ensure the Kali machine has an **active internet connection** during the first run
- `loader.sh` needs internet to clone the repository

### Issue: Reverse shell doesn't connect

**Solution:**
- Verify `ATTACKER_IP` is correct (Windows machine IP)
- Ensure port **4445** is open on Windows
- Check that `atk_shell.sh` is running on Kali

---

## Security Considerations

1. **Authorization:** Only use this project on systems you own or have explicit written permission to test
2. **Cleanup:** Remove all backdoors after testing is complete
3. **Credentials:** Never upload passwords or secret keys to GitHub
4. **Isolation:** Use isolated networks for testing
5. **Legal Compliance:** Ensure you understand local laws regarding penetration testing

---

## Future Improvements

- [ ] Add encryption for communication between Windows and Kali
- [ ] Support additional target operating systems (Windows, macOS)
- [ ] Add more payloads (credential dumping, lateral movement)
- [ ] Enhanced UI with charts and graphs
- [ ] Multi-target support (control multiple target machines)
- [ ] Notification system (email, Telegram alerts)
- [ ] Automated report generation
- [ ] Plugin architecture for custom payloads

---

## Contributing

Contributions, issues, and feature requests are welcome!

Feel free to check the [issues page](https://github.com/malllaaakkkk/Bad-USB/issues).

---

## License

This project is licensed under the **MIT License**.

---

## Acknowledgments

This project was developed as part of a **cybersecurity graduation project**.

Special thanks to the open-source community for providing the tools and libraries that made this project possible.

---

**Built for educational cybersecurity research.**

---

<div align="center">

**If you find this project useful, consider giving it a star!**

[![GitHub stars](https://img.shields.io/github/stars/malllaaakkkk/Bad-USB?style=social)](https://github.com/malllaaakkkk/Bad-USB/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/malllaaakkkk/Bad-USB?style=social)](https://github.com/malllaaakkkk/Bad-USB/network/members)

</div>
```

---

