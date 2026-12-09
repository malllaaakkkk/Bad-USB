markdown
# Bad-USB Arduino Project

## Architecture
Arduino Leonardo
-> opens terminal on Kali
-> runs loader.sh (clones repo from GitHub)
-> starts server.py on Kali (port 4444)

Windows Dashboard (dashboard.py)
-> Tab 1: Run Script (RUN <script> -> Kali :4444)
-> Tab 2: Terminal (CMD <command> -> Kali :4444)
-> Tab 3: Shell Listener (listens on :4445 for reverse shell)

text

## Files
- `arduino_payload.ino` - Arduino sketch
- `loader.sh`           - Clones repo + starts server (runs on Kali)
- `server.py`           - Command server (runs on Kali, port 4444)
- `dashboard.py`        - Control dashboard (runs on Windows, NOT uploaded)
- `payloads/`           - Attack scripts (run on Kali)

## Setup

### 1. Find IPs
- Windows IP: `ipconfig`  -> set this in `payloads/atk_shell.sh` as `ATTACKER_IP`
- Kali IP:    `ip a`      -> set this in `dashboard.py` as `KALI_IP`

### 2. Upload to GitHub
Upload these:
- `loader.sh`
- `server.py`
- `payloads/*.sh`
- `arduino_payload.ino`

`dashboard.py` runs locally on Windows - do NOT upload.

### 3. Flash Arduino
Open `arduino_payload.ino` in Arduino IDE, select Arduino Leonardo, upload.

### 4. Run Dashboard on Windows
```powershell
python dashboard.py
It retries until Kali is up.

5. Plug Arduino into Kali
Arduino waits 3 minutes

Opens terminal, runs loader.sh

loader clones repo, starts server.py

Dashboard connects automatically

Usage
Tab 1 - Run Script
Select a script

Click "Run Selected"

Output appears in dashboard + saved to kali_outputs/script_*.txt

Tab 2 - Terminal
Type any Linux command

Press Enter

Output appears + saved to kali_outputs/terminal_*.txt

Tab 3 - Shell Listener
Click "Start Listener" (binds port 4445)

Go to Tab 1, run atk_shell.sh

Reverse shell connects to Tab 3

Type commands in the shell> input

