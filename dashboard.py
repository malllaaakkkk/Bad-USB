import tkinter as tk
from tkinter import scrolledtext
import socket
import threading
import time

# ==========================================
# ===== DASHBOARD CONFIGURATION ============
# ==========================================
HOST_IP = "0.0.0.0"
PORT_MENU = 4444
PORT_SHELL = 4445

class YellowDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("KALI TARGET - CONTROL CENTER")
        self.root.geometry("850x650")
        self.root.configure(bg="#1a1a00") # Dark Yellow Background
        
        self.menu_conn = None
        self.shell_conn = None
        self.shell_reader_active = False

        # --- Styles ---
        font_main = ("Consolas", 11)
        font_title = ("Consolas", 14, "bold")
        
        # --- Header ---
        header = tk.Frame(root, bg="#333300", pady=10)
        header.pack(fill=tk.X)
        tk.Label(header, text="⚡ KALI TARGET - CONTROL CENTER", bg="#333300", fg="#ffff4d", font=font_title).pack()

        # --- Main Layout ---
        main_frame = tk.Frame(root, bg="#1a1a00")
        main_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # --- Output Screen ---
        tk.Label(main_frame, text="Terminal Output:", bg="#1a1a00", fg="#ffff4d", font=font_main).pack(anchor="w")
        self.output_area = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, bg="#0d0d00", fg="#ffff4d", font=font_main, insertbackground="#ffff4d")
        self.output_area.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.output_area.insert(tk.END, "[*] Dashboard initialized. Waiting for target...\n")
        self.output_area.configure(state='disabled') # Make read-only

        # --- Command Input ---
        cmd_frame = tk.Frame(main_frame, bg="#1a1a00")
        cmd_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(cmd_frame, text="Shell >", bg="#1a1a00", fg="#ffff4d", font=font_main).pack(side=tk.LEFT)
        
        self.cmd_entry = tk.Entry(cmd_frame, font=font_main, bg="#0d0d00", fg="#ffff4d", insertbackground="#ffff4d")
        self.cmd_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.cmd_entry.bind("<Return>", self.send_command)
        
        self.send_btn = tk.Button(cmd_frame, text="SEND", bg="#cccc00", fg="black", font=font_main, activebackground="#ffff4d", command=self.send_command)
        self.send_btn.pack(side=tk.LEFT)

        # --- Control Buttons ---
        btn_frame = tk.Frame(main_frame, bg="#1a1a00")
        btn_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_frame, text="[1] Start Menu Listener (4444)", bg="#999900", fg="black", font=font_main, activebackground="#ffff4d", command=self.start_menu_listener).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="[2] Start Shell Listener (4445)", bg="#999900", fg="black", font=font_main, activebackground="#ffff4d", command=self.start_shell_listener).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="[X] Clear", bg="#666600", fg="white", font=font_main, activebackground="#ffff4d", command=self.clear_screen).pack(side=tk.LEFT, padx=5)

    def log(self, message):
        self.output_area.configure(state='normal')
        self.output_area.insert(tk.END, message + "\n")
        self.output_area.see(tk.END)
        self.output_area.configure(state='disabled')

    def clear_screen(self):
        self.output_area.configure(state='normal')
        self.output_area.delete(1.0, tk.END)
        self.output_area.configure(state='disabled')

    def start_menu_listener(self):
        self.log(f"[*] Starting Menu Listener on port {PORT_MENU}...")
        threading.Thread(target=self.listen_for_connection, args=(PORT_MENU,), daemon=True).start()

    def start_shell_listener(self):
        self.log(f"[*] Starting Shell Listener on port {PORT_SHELL}...")
        threading.Thread(target=self.listen_for_connection, args=(PORT_SHELL,), daemon=True).start()

    def listen_for_connection(self, port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((HOST_IP, port))
            s.listen(1)
            self.log(f"[*] Listening on port {port}...")
            
            conn, addr = s.accept()
            self.log(f"[+] Connection established from {addr[0]}:{addr[1]} on port {port}")
            
            if port == PORT_MENU:
                self.menu_conn = conn
            elif port == PORT_SHELL:
                self.shell_conn = conn
                if not self.shell_reader_active:
                    self.shell_reader_active = True
                    threading.Thread(target=self.read_shell_output, args=(conn,), daemon=True).start()
                
        except Exception as e:
            self.log(f"[-] Error on port {port}: {e}")

    def read_shell_output(self, conn):
        while True:
            try:
                data = conn.recv(8192).decode(errors="ignore")
                if not data:
                    break
                self.log(data)
            except:
                break
        self.shell_reader_active = False
        self.log("\n[-] Shell connection closed.")

    def send_command(self, event=None):
        if not self.shell_conn:
            self.log("[-] No Shell connection (4445) established yet.")
            return
            
        cmd = self.cmd_entry.get()
        if not cmd:
            return
            
        self.cmd_entry.delete(0, tk.END)
        self.log(f"Shell > {cmd}")
        
        try:
            self.shell_conn.send((cmd + "\n").encode())
        except Exception as e:
            self.log(f"[-] Error sending command: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = YellowDashboard(root)
    root.mainloop()