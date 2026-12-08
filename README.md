# Bad-USB Arduino Project

## Overview
This project demonstrates a Bad USB attack using an Arduino Leonardo. It simulates a keyboard that executes a series of commands on a target machine (Kali Linux) to establish a reverse shell and perform various post-exploitation tasks.

## File Tree
```text
Bad-USB/
│
├── README.md                  (Project documentation and setup guide)
├── loader.sh                  (Downloads the menu and all payload scripts from GitHub)
├── menu.py                    (Interactive menu to select and execute payloads)
│
└── payloads/                  (Directory containing all attack scripts)
    ├── atk_shell.sh           (Establishes an interactive reverse shell)
    ├── atk_persist_heavy.sh   (Creates a backdoor user, adds SSH key, and sets a cron job)
    ├── atk_recon_heavy.sh     (Gathers extensive system, network, and user information)
    ├── atk_exfil_heavy.sh     (Extracts and packages browser data, cookies, and SSH keys)
    └── atk_privesc_heavy.sh   (Scans for privilege escalation vectors)