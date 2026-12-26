#!/usr/bin/env python3
"""
Kali Web Dashboard - Flask + SocketIO
- Auto-detects Windows IP and sends to Kali
- Dynamic Kali IP (changeable from UI)
- SQLite for history
"""
import os
import json
import time
import socket
import threading
import datetime
import sqlite3
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit

# ============================================
# Configuration
# ============================================
CONFIG_FILE = "config.json"
DB_PATH = "kali_results.db"
OUTPUT_DIR = "kali_outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_config():
    default = {"kali_ip": "192.168.153.129", "kali_port": 4444}
    try:
        with open(CONFIG_FILE) as f:
            return {**default, **json.load(f)}
    except:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(default, f, indent=4)
        return default

def save_config():
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(CONFIG, f, indent=4)
    except Exception as e:
        print(f"[!] Failed to save config: {e}")

CONFIG = load_config()
KALI_IP = CONFIG["kali_ip"]
KALI_PORT = CONFIG["kali_port"]
END_MARKER = b"<<<END_OF_OUTPUT>>>"

app = Flask(__name__)
app.config["SECRET_KEY"] = "kali-dashboard-secret"
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# ============================================
# Database
# ============================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        script TEXT,
        timestamp TEXT,
        status TEXT,
        json_data TEXT
    )""")
    conn.commit()
    conn.close()

def save_result(script, data):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO results (script, timestamp, status, json_data) VALUES (?,?,?,?)",
        (script, datetime.datetime.now().isoformat(),
         data.get("status", "unknown"), json.dumps(data))
    )
    conn.commit()
    conn.close()

def get_history(limit=100):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, script, timestamp, status FROM results ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_result(rid):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT json_data FROM results WHERE id=?", (rid,))
    row = c.fetchone()
    conn.close()
    return json.loads(row[0]) if row else None

# ============================================
# Kali Client
# ============================================
class KaliClient:
    def __init__(self):
        self.sock = None
        self.connected = False
        self.buffer = b""
        self.scripts = []
        self.lock = threading.Lock()

    def get_my_ip(self):
        """اكتشاف IP الـ Windows تلقائياً"""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(('10.255.255.255', 1))
            IP = s.getsockname()[0]
        except Exception:
            IP = '127.0.0.1'
        finally:
            s.close()
        return IP

    def connect_loop(self):
        global KALI_IP, KALI_PORT
        while True:
            if not self.connected:
                try:
                    self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    self.sock.settimeout(5)
                    self.sock.connect((KALI_IP, KALI_PORT))
                    self.sock.settimeout(None)
                    self.connected = True
                    print(f"[+] Connected to Kali {KALI_IP}:{KALI_PORT}")
                    
                    # 🔥 إرسال IP الـ Windows للـ Kali
                    my_ip = self.get_my_ip()
                    self.sock.sendall(f"SET_ATTACKER_IP {my_ip}\n".encode())
                    print(f"[+] Sent attacker IP: {my_ip}")
                    
                    socketio.emit("kali_status", {"connected": True, "ip": KALI_IP})
                    threading.Thread(target=self._recv_loop, daemon=True).start()
                except Exception as e:
                    socketio.emit("kali_status", {"connected": False, "error": str(e)})
                    time.sleep(3)
            else:
                time.sleep(2)

    def _recv_loop(self):
        while self.connected:
            try:
                data = self.sock.recv(8192)
                if not data:
                    break
                self.buffer += data
                while END_MARKER in self.buffer:
                    raw, self.buffer = self.buffer.split(END_MARKER, 1)
                    self._handle_message(raw.decode(errors="ignore"))
            except Exception as e:
                print(f"[-] Recv error: {e}")
                break
        self.connected = False
        socketio.emit("kali_status", {"connected": False})
        self.connect_loop()

    def _handle_message(self, raw):
        if not raw.startswith("JSON:"):
            return
        try:
            msg = json.loads(raw[5:])
        except Exception as e:
            print(f"[!] JSON parse error: {e}")
            return
        
        t = msg.get("type")
        if t == "init":
            self.scripts = msg.get("scripts", [])
            socketio.emit("scripts_list", {"scripts": self.scripts})
        elif t == "scripts":
            self.scripts = msg.get("scripts", [])
            socketio.emit("scripts_list", {"scripts": self.scripts})
        elif t == "result":
            data = msg.get("data", {})
            script = data.get("script", "?")
            save_result(script, data)
            socketio.emit("result", data)
            if "recon" in script:
                socketio.emit("recon_data", data)
        elif t == "info":
            print(f"[i] {msg.get('message')}")
        elif t == "error":
            socketio.emit("error", {"error": msg.get("error")})

    def send(self, text):
        if not self.connected:
            return False
        try:
            self.sock.sendall(text.encode())
            return True
        except Exception as e:
            print(f"[-] Send error: {e}")
            return False

    def run_script(self, script):
        return self.send(f"RUN {script}")

    def send_command(self, cmd):
        return self.send(f"CMD {cmd}")

    def refresh(self):
        return self.send("REFRESH")

    def reconnect(self, new_ip, new_port):
        """Reconnect to a different Kali IP"""
        global KALI_IP, KALI_PORT
        KALI_IP = new_ip
        KALI_PORT = new_port
        CONFIG["kali_ip"] = new_ip
        CONFIG["kali_port"] = new_port
        save_config()
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
        self.connected = False
        print(f"[*] Reconnecting to {new_ip}:{new_port}...")

kali = KaliClient()

# ============================================
# Routes
# ============================================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/status")
def api_status():
    return jsonify({
        "connected": kali.connected,
        "kali_ip": KALI_IP,
        "scripts": kali.scripts
    })

@app.route("/api/settings", methods=["POST"])
def api_settings():
    """Update Kali IP and reconnect"""
    data = request.json
    new_ip = data.get("kali_ip")
    if new_ip:
        kali.reconnect(new_ip, KALI_PORT)
        return jsonify({"ok": True, "message": f"Reconnecting to {new_ip}..."})
    return jsonify({"ok": False, "error": "No IP provided"}), 400

@app.route("/api/scripts")
def api_scripts():
    return jsonify({"scripts": kali.scripts})

@app.route("/api/run", methods=["POST"])
def api_run():
    script = request.json.get("script")
    if not script:
        return jsonify({"error": "no script"}), 400
    ok = kali.run_script(script)
    return jsonify({"ok": ok})

@app.route("/api/cmd", methods=["POST"])
def api_cmd():
    cmd = request.json.get("cmd")
    if not cmd:
        return jsonify({"error": "no cmd"}), 400
    ok = kali.send_command(cmd)
    return jsonify({"ok": ok})

@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    return jsonify({"ok": kali.refresh()})

@app.route("/api/history")
def api_history():
    return jsonify({"results": get_history()})

@app.route("/api/result/<int:rid>")
def api_result(rid):
    data = get_result(rid)
    return jsonify(data or {"error": "not found"})

@app.route("/api/latest_recon")
def api_latest_recon():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT json_data FROM results WHERE script LIKE '%recon%' ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    return jsonify(json.loads(row[0]) if row else None)

# ============================================
# SocketIO events
# ============================================
@socketio.on("connect")
def on_connect():
    emit("kali_status", {"connected": kali.connected, "ip": KALI_IP})
    emit("scripts_list", {"scripts": kali.scripts})

@socketio.on("request_refresh")
def on_refresh():
    kali.refresh()

# ============================================
# Main
# ============================================
if __name__ == "__main__":
    init_db()
    threading.Thread(target=kali.connect_loop, daemon=True).start()
    print(f"[*] Dashboard: http://localhost:5000")
    print(f"[*] Target Kali: {KALI_IP}:{KALI_PORT}")
    socketio.run(app, host="0.0.0.0", port=5000, debug=False, allow_unsafe_werkzeug=True)