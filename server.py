#!/usr/bin/env python3
"""
Kali Server:
- Listens on 4444 for the Windows dashboard
- Handles: RUN <script>, CMD <command>, REFRESH, EXIT
- Every response is terminated by END_MARKER
"""
import socket
import subprocess
import threading
import os

HOST = "0.0.0.0"
PORT = 4444
REPO_DIR = "/tmp/Bad-USB"
PAYLOAD_DIR = os.path.join(REPO_DIR, "payloads")
END_MARKER = b"<<<END_OF_OUTPUT>>>"


def execute(cmd, timeout=600):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True,
                           text=True, timeout=timeout)
        return r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        return "[!] Timeout"
    except Exception as e:
        return f"[!] Error: {e}"


def list_payloads():
    try:
        return sorted([f for f in os.listdir(PAYLOAD_DIR) if f.endswith(".sh")])
    except Exception:
        return []


def send_response(conn, text):
    conn.sendall(text.encode() + END_MARKER)


def handle_client(conn, addr):
    print(f"[+] Windows connected: {addr[0]}:{addr[1]}")
    try:
        send_response(conn, "SCRIPTS:" + ",".join(list_payloads()))

        while True:
            data = conn.recv(8192)
            if not data:
                break
            line = data.decode(errors="ignore").strip()
            if not line:
                continue
            print(f"[>] {line}")

            if line == "EXIT":
                send_response(conn, "[*] Bye")
                break

            elif line == "REFRESH":
                send_response(conn, "SCRIPTS:" + ",".join(list_payloads()))

            elif line.startswith("RUN "):
                script = line[4:].strip()
                path = os.path.join(PAYLOAD_DIR, script)
                if not os.path.exists(path):
                    send_response(conn, f"[!] Script not found: {script}")
                else:
                    out = f"[*] Running {script}...\n"
                    out += execute(f"bash {path}")
                    send_response(conn, out)

            elif line.startswith("CMD "):
                cmd = line[4:].strip()
                send_response(conn, execute(cmd))

            else:
                send_response(conn, "[!] Unknown. Use RUN/CMD/REFRESH/EXIT")

    except Exception as e:
        print(f"[-] Error: {e}")
    finally:
        conn.close()
        print(f"[-] Disconnected: {addr}")


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(1)
    print(f"[*] Kali Server listening on {HOST}:{PORT}")
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()