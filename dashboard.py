#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import socket
import threading
import os
import time
import datetime

# ============================================
# ==== CHANGE THIS TO YOUR KALI IP ====
KALI_IP = "192.168.1.10"
# ============================================

MENU_PORT = 4444
SHELL_PORT = 4445
END_MARKER = b"<<<END_OF_OUTPUT>>>"
OUTPUT_DIR = "kali_outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)


class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Kali Control Dashboard")
        self.root.geometry("950x750")
        self.root.configure(bg="#1a1a00")

        # Menu connection (port 4444)
        self.menu_sock = None
        self.recv_buffer = b""
        self.scripts = []
        self.menu_connected = False
        self.pending_request = None  # 'script' | 'terminal'

        # Shell listener (port 4445)
        self.shell_listener = None
        self.shell_conn = None
        self.shell_active = False

        self._build_ui()
        threading.Thread(target=self._connect_loop, daemon=True).start()

    # ============================================================
    # ===== UI =====
    # ============================================================
    def _build_ui(self):
        font = ("Consolas", 11)

        header = tk.Frame(self.root, bg="#333300", pady=8)
        header.pack(fill=tk.X)
        tk.Label(header, text="KALI CONTROL DASHBOARD",
                 bg="#333300", fg="#ffff4d",
                 font=("Consolas", 14, "bold")).pack()

        self.status_label = tk.Label(self.root, text="Connecting...",
                                     bg="#1a1a00", fg="orange", font=font)
        self.status_label.pack(pady=4)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._build_script_tab(font)
        self._build_terminal_tab(font)
        self._build_shell_tab(font)

    # ---------- Tab 1: Run Script ----------
    def _build_script_tab(self, font):
        tab = tk.Frame(self.notebook, bg="#1a1a00")
        self.notebook.add(tab, text="Run Script")

        tk.Label(tab, text="Available scripts:",
                 bg="#1a1a00", fg="#ffff4d", font=font).pack(anchor="w", padx=5, pady=5)

        self.script_listbox = tk.Listbox(tab, bg="#0d0d00", fg="#ffff4d",
                                         font=font, height=8)
        self.script_listbox.pack(fill=tk.X, padx=5)
        self.script_listbox.bind("<Double-Button-1>",
                                 lambda e: self.run_selected_script())

        btn = tk.Frame(tab, bg="#1a1a00")
        btn.pack(fill=tk.X, pady=5, padx=5)
        tk.Button(btn, text="Refresh List", command=self.refresh_scripts,
                  bg="#999900", fg="black", font=font).pack(side=tk.LEFT, padx=2)
        tk.Button(btn, text="Run Selected", command=self.run_selected_script,
                  bg="#cccc00", fg="black", font=font).pack(side=tk.LEFT, padx=2)

        self.script_output = scrolledtext.ScrolledText(tab, bg="#0d0d00",
                                                       fg="#ffff4d", font=font)
        self.script_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    # ---------- Tab 2: Terminal ----------
    def _build_terminal_tab(self, font):
        tab = tk.Frame(self.notebook, bg="#1a1a00")
        self.notebook.add(tab, text="Terminal")

        tk.Label(tab, text="Enter Linux command:",
                 bg="#1a1a00", fg="#ffff4d", font=font).pack(anchor="w", padx=5, pady=5)

        cmd_frame = tk.Frame(tab, bg="#1a1a00")
        cmd_frame.pack(fill=tk.X, padx=5)
        self.cmd_entry = tk.Entry(cmd_frame, bg="#0d0d00", fg="#ffff4d",
                                  font=font, insertbackground="#ffff4d")
        self.cmd_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.cmd_entry.bind("<Return>", lambda e: self.send_command())
        tk.Button(cmd_frame, text="Send", command=self.send_command,
                  bg="#cccc00", fg="black", font=font).pack(side=tk.LEFT, padx=2)

        self.terminal_output = scrolledtext.ScrolledText(tab, bg="#0d0d00",
                                                          fg="#ffff4d", font=font)
        self.terminal_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    # ---------- Tab 3: Shell Listener ----------
    def _build_shell_tab(self, font):
        tab = tk.Frame(self.notebook, bg="#1a1a00")
        self.notebook.add(tab, text="Shell Listener")

        top = tk.Frame(tab, bg="#1a1a00")
        top.pack(fill=tk.X, padx=5, pady=5)

        self.shell_status = tk.Label(
            top, text=f"Shell listener: STOPPED (port {SHELL_PORT})",
            bg="#1a1a00", fg="orange", font=font)
        self.shell_status.pack(side=tk.LEFT)

        self.start_btn = tk.Button(top, text="Start Listener",
                                   command=self.start_shell_listener,
                                   bg="#66cc00", fg="black", font=font)
        self.start_btn.pack(side=tk.RIGHT, padx=2)

        self.stop_btn = tk.Button(top, text="Stop Listener",
                                  command=self.stop_shell_listener,
                                  bg="#cc6600", fg="black", font=font,
                                  state=tk.DISABLED)
        self.stop_btn.pack(side=tk.RIGHT, padx=2)

        self.shell_output = scrolledtext.ScrolledText(tab, bg="#0d0d00",
                                                       fg="#00ff66", font=font)
        self.shell_output.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        cmd_frame = tk.Frame(tab, bg="#1a1a00")
        cmd_frame.pack(fill=tk.X, padx=5, pady=5)
        tk.Label(cmd_frame, text="shell>", bg="#1a1a00", fg="#00ff66",
                 font=font).pack(side=tk.LEFT)
        self.shell_entry = tk.Entry(cmd_frame, bg="#0d0d00", fg="#00ff66",
                                    font=font, insertbackground="#00ff66")
        self.shell_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.shell_entry.bind("<Return>", lambda e: self.send_shell_command())
        tk.Button(cmd_frame, text="Send", command=self.send_shell_command,
                  bg="#66cc00", fg="black", font=font).pack(side=tk.LEFT)

    # ============================================================
    # ===== MENU CONNECTION (port 4444) =====
    # ============================================================
    def _connect_loop(self):
        while not self.menu_connected:
            try:
                self.menu_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.menu_sock.settimeout(5)
                self.menu_sock.connect((KALI_IP, MENU_PORT))
                self.menu_sock.settimeout(None)
                self.menu_connected = True
                self.root.after(0, lambda: self.status_label.config(
                    text=f"Connected to {KALI_IP}:{MENU_PORT}", fg="#66ff66"))
                threading.Thread(target=self._recv_loop, daemon=True).start()
                return
            except Exception as e:
                self.root.after(0, lambda e=e: self.status_label.config(
                    text=f"Waiting for Kali... ({e})", fg="orange"))
                time.sleep(3)

    def _recv_loop(self):
        while True:
            try:
                data = self.menu_sock.recv(8192)
                if not data:
                    break
                self.recv_buffer += data
                while END_MARKER in self.recv_buffer:
                    out, self.recv_buffer = self.recv_buffer.split(END_MARKER, 1)
                    self.root.after(0, self._handle_response,
                                    out.decode(errors="ignore"))
            except Exception:
                break
        self.menu_connected = False
        self.root.after(0, lambda: self.status_label.config(
            text="Disconnected. Retrying...", fg="red"))
        self._connect_loop()

    def _handle_response(self, text):
        if text.startswith("SCRIPTS:"):
            self.scripts = [s for s in text[len("SCRIPTS:"):].split(",") if s]
            self.script_listbox.delete(0, tk.END)
            for s in self.scripts:
                self.script_listbox.insert(tk.END, s)
            return

        if self.pending_request == "script":
            self.script_output.insert(tk.END, text + "\n")
            self.script_output.see(tk.END)
            self._save_output("script", text)
        elif self.pending_request == "terminal":
            self.terminal_output.insert(tk.END, text + "\n")
            self.terminal_output.see(tk.END)
            self._save_output("terminal", text)
        self.pending_request = None

    def _save_output(self, kind, text):
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(OUTPUT_DIR, f"{kind}_{ts}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    # ============================================================
    # ===== MENU ACTIONS =====
    # ============================================================
    def refresh_scripts(self):
        if not self.menu_connected:
            messagebox.showerror("Not connected", "Not connected to Kali yet")
            return
        self.menu_sock.sendall(b"REFRESH")

    def run_selected_script(self):
        if not self.menu_connected:
            return
        sel = self.script_listbox.curselection()
        if not sel:
            messagebox.showwarning("No selection", "Select a script first")
            return
        script = self.script_listbox.get(sel[0])
        self.pending_request = "script"
        self.script_output.insert(tk.END, f"\n>>> RUN {script}\n")
        self.script_output.see(tk.END)
        try:
            self.menu_sock.sendall(f"RUN {script}".encode())
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def send_command(self):
        if not self.menu_connected:
            messagebox.showerror("Not connected", "Not connected to Kali yet")
            return
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return
        self.cmd_entry.delete(0, tk.END)
        self.pending_request = "terminal"
        self.terminal_output.insert(tk.END, f"\n>>> CMD {cmd}\n")
        self.terminal_output.see(tk.END)
        try:
            self.menu_sock.sendall(f"CMD {cmd}".encode())
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ============================================================
    # ===== SHELL LISTENER (port 4445) =====
    # ============================================================
    def start_shell_listener(self):
        if self.shell_active:
            return
        try:
            self.shell_listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.shell_listener.setsockopt(socket.SOL_SOCKET,
                                           socket.SO_REUSEADDR, 1)
            self.shell_listener.bind(("0.0.0.0", SHELL_PORT))
            self.shell_listener.listen(1)
            self.shell_active = True

            self.shell_status.config(
                text=f"Shell listener: LISTENING on {SHELL_PORT}", fg="#66ff66")
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.shell_output.insert(
                tk.END,
                f"[*] Listening on port {SHELL_PORT}...\n"
                f"[*] Now run 'atk_shell.sh' from the Run Script tab.\n")
            self.shell_output.see(tk.END)

            threading.Thread(target=self._accept_shell, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Listener error", str(e))

    def _accept_shell(self):
        try:
            self.shell_conn, addr = self.shell_listener.accept()
            self.shell_output.insert(
                tk.END, f"\n[+] Reverse shell connected from {addr[0]}:{addr[1]}\n")
            self.shell_output.see(tk.END)
            threading.Thread(target=self._shell_recv_loop, daemon=True).start()
        except Exception as e:
            self.shell_output.insert(tk.END, f"[-] Accept error: {e}\n")

    def _shell_recv_loop(self):
        while True:
            try:
                data = self.shell_conn.recv(8192)
                if not data:
                    break
                self.root.after(0, self._show_shell_data,
                                data.decode(errors="ignore"))
            except Exception:
                break
        self.root.after(0, self._shell_closed)

    def _show_shell_data(self, text):
        self.shell_output.insert(tk.END, text)
        self.shell_output.see(tk.END)

    def _shell_closed(self):
        self.shell_output.insert(tk.END, "\n[-] Shell connection closed.\n")
        self.shell_output.see(tk.END)
        self.shell_conn = None

    def stop_shell_listener(self):
        try:
            if self.shell_conn:
                self.shell_conn.close()
                self.shell_conn = None
            if self.shell_listener:
                self.shell_listener.close()
                self.shell_listener = None
        except Exception:
            pass
        self.shell_active = False
        self.shell_status.config(
            text=f"Shell listener: STOPPED (port {SHELL_PORT})", fg="orange")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def send_shell_command(self):
        cmd = self.shell_entry.get().strip()
        if not cmd:
            return
        if not self.shell_conn:
            messagebox.showwarning("No shell", "No reverse shell connected yet")
            return
        self.shell_entry.delete(0, tk.END)
        self.shell_output.insert(tk.END, f"\n$ {cmd}\n")
        self.shell_output.see(tk.END)
        try:
            self.shell_conn.sendall((cmd + "\n").encode())
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = Dashboard(root)
    root.mainloop()