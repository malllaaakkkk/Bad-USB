const socket = io();
let scripts = [];
let latestRecon = null;

socket.on("connect", () => console.log("[+] Socket connected"));

socket.on("kali_status", (data) => {
  const el = document.getElementById("status");
  if (data.connected) {
    el.textContent = `● Connected to ${data.ip}`;
    el.className = "status online";
  } else {
    el.textContent = "● Disconnected";
    el.className = "status offline";
  }
});

socket.on("scripts_list", (data) => {
  scripts = data.scripts || [];
  renderScripts();
});

socket.on("result", (data) => {
  const out = document.getElementById("script-output");
  out.textContent += `\n\n=== ${data.script} [${data.status}] ===\n` +
    JSON.stringify(data, null, 2);
  out.scrollTop = out.scrollHeight;
  loadHistory();
});

socket.on("recon_data", (data) => {
  latestRecon = data;
  renderRecon(data);
});

socket.on("error", (data) => {
  document.getElementById("script-output").textContent += `\n[!] ${data.error}\n`;
});

document.querySelectorAll(".tab").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

// --- Settings Modal ---
function openSettings() {
  document.getElementById("settings-modal").style.display = "flex";
  fetch("/api/status").then(r => r.json()).then(d => {
    document.getElementById("settings-ip").value = d.kali_ip;
  });
}

function closeSettings() {
  document.getElementById("settings-modal").style.display = "none";
}

function saveSettings() {
  const ip = document.getElementById("settings-ip").value.trim();
  if (!ip) {
    alert("Enter valid IP");
    return;
  }
  fetch("/api/settings", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({kali_ip: ip})
  })
  .then(r => r.json())
  .then(d => {
    alert(d.message);
    closeSettings();
  });
}

// --- Recon ---
function renderRecon(data) {
  const container = document.getElementById("recon-cards");
  if (!data || !data.sections) {
    container.innerHTML = '<div class="empty">No recon data</div>';
    return;
  }
  const s = data.sections;
  const cards = [];

  if (s.os) {
    cards.push(card("🖥 OS", [
      s.os.name || "Unknown",
      `Kernel: ${s.os.kernel || "?"}`,
      `Arch: ${s.os.arch || "?"}`,
      `Host: ${s.os.hostname || "?"}`
    ].join("\n")));
  }
  if (s.hardware) {
    cards.push(card("⚙ Hardware", [
      `CPU: ${s.hardware.cpu || "?"}`,
      `RAM: ${s.hardware.ram_total || "?"}`,
      `Disk: ${s.hardware.disk || "?"}`
    ].join("\n")));
  }
  if (s.user) {
    cards.push(card("👤 User", [
      `Name: ${s.user.name || "?"}`,
      `UID: ${s.user.uid || "?"}`,
      `Groups: ${(s.user.groups || []).join(", ")}`
    ].join("\n")));
  }
  if (s.network) {
    const ifaces = (s.network.interfaces || []).filter(i => i.ip)
      .map(i => `${i.name}: ${i.ip}`).join("\n");
    cards.push(card("🌐 Network", ifaces || "None"));
    cards.push(card("🚪 Gateway", s.network.gateway || "?"));
  }
  if (s.wifi && s.wifi.length) {
    cards.push(card("📶 WiFi Networks",
      s.wifi.slice(0, 8).map(w => `${w.ssid || "?"} (${w.signal || "?"}%)`).join("\n")));
  }
  if (s.bluetooth && s.bluetooth.length) {
    cards.push(card("🔵 Bluetooth",
      s.bluetooth.slice(0, 6).map(b => `${b.name} [${b.mac}]`).join("\n")));
  }
  if (s.usb && s.usb.length) {
    cards.push(card("🔌 USB Devices",
      s.usb.slice(0, 5).map(u => (u.raw || "").substring(0, 60)).join("\n")));
  }
  if (s.users_logged && s.users_logged.length) {
    cards.push(card("👥 Logged-in Users", s.users_logged.join("\n")));
  }
  if (s.top_processes && s.top_processes.length) {
    cards.push(card("⚡ Top Processes",
      s.top_processes.slice(0, 8).map(p =>
        `${(p.user || "?").padEnd(8)} ${(p.cpu || "?").padStart(5)}% ${(p.cmd || "").substring(0, 40)}`
      ).join("\n")));
  }
  container.innerHTML = cards.join("");
}

function card(title, value) {
  return `<div class="card">
    <div class="card-title">${title}</div>
    <div class="card-value">${escapeHtml(value)}</div>
  </div>`;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
}

async function loadLatestRecon() {
  const res = await fetch("/api/latest_recon");
  const data = await res.json();
  if (data) {
    latestRecon = data;
    renderRecon(data);
  }
}

function exportHTML() {
  if (!latestRecon) {
    alert("No recon data");
    return;
  }
  const html = `<!DOCTYPE html><html><head><title>Recon Report</title>
<style>body{font-family:sans-serif;background:#0f0f13;color:#e0e0e0;padding:30px}
h1{color:#00ffcc}pre{background:#000;color:#00ff66;padding:15px;border-radius:6px;overflow-x:auto}
</style></head><body><h1>Kali Recon Report</h1>
<pre>${escapeHtml(JSON.stringify(latestRecon, null, 2))}</pre></body></html>`;
  const blob = new Blob([html], { type: "text/html" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `recon_${Date.now()}.html`;
  a.click();
  URL.revokeObjectURL(url);
}

// --- Scripts ---
function renderScripts() {
  const container = document.getElementById("scripts-list");
  container.innerHTML = scripts.map(s => `
    <div class="script-card">
      <div class="script-name">${escapeHtml(s)}</div>
      <button class="script-run" onclick="runScript('${escapeHtml(s)}')">▶ Run</button>
    </div>
  `).join("");
}

async function runScript(script) {
  await fetch("/api/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ script })
  });
}

function refreshScripts() {
  fetch("/api/refresh", { method: "POST" });
}

// --- Terminal ---
async function sendCommand() {
  const input = document.getElementById("cmd-input");
  const cmd = input.value.trim();
  if (!cmd) return;
  input.value = "";
  const out = document.getElementById("terminal-output");
  out.textContent += `\n$ ${cmd}\n`;
  out.scrollTop = out.scrollHeight;
  await fetch("/api/cmd", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ cmd })
  });
}

document.getElementById("cmd-input").addEventListener("keypress", e => {
  if (e.key === "Enter") sendCommand();
});

// --- History ---
async function loadHistory() {
  const res = await fetch("/api/history");
  const data = await res.json();
  const container = document.getElementById("history-list");
  container.innerHTML = (data.results || []).map(r => {
    const [id, script, ts, status] = r;
    return `<div class="history-item" onclick="showHistoryDetail(${id})">
      <div class="script">${escapeHtml(script)}</div>
      <div class="meta">${ts} <span class="status-${status === "success" ? "ok" : "err"}">[${status}]</span></div>
    </div>`;
  }).join("") || '<div style="color:#888;padding:20px">No history yet</div>';
}

async function showHistoryDetail(id) {
  const res = await fetch(`/api/result/${id}`);
  const data = await res.json();
  document.getElementById("history-detail").textContent = JSON.stringify(data, null, 2);
  if (data && data.sections && data.script && data.script.includes("recon")) {
    latestRecon = data;
    renderRecon(data);
  }
}

// --- Shell ---
function sendShellCommand() {
  const input = document.getElementById("shell-input");
  const cmd = input.value.trim();
  if (!cmd) return;
  input.value = "";
  sendCommandFromShell(cmd);
}

async function sendCommandFromShell(cmd) {
  const out = document.getElementById("shell-output");
  out.textContent += `\n$ ${cmd}\n`;
  await fetch("/api/cmd", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ cmd })
  });
}

document.getElementById("shell-input").addEventListener("keypress", e => {
  if (e.key === "Enter") sendShellCommand();
});

// --- Init ---
loadLatestRecon();
loadHistory();