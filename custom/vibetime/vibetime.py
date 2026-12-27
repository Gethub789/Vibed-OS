#!/usr/bin/env python3
"""
VibeTime — Zero-server local-host video & voice calling for Vibed OS.

- Host a Call: starts a local HTTPS WebRTC signaling server right on this machine
  (self-signed cert via openssl) and shows a 6-character VibeTime Code for other
  Vibed OS computers plus a direct HTTPS URL for Windows/macOS/phone browsers.
- Join by Code: discovers the host on the LAN via UDP broadcast and opens the call.
- Internet Call: optional Jitsi Meet / custom self-hosted URL mode.

Note: Cross-internet calls without port forwarding require an external relay/server
(such as meet.jit.si where hosts must sign in, or a self-hosted Jitsi/TURN server).
"""

import hashlib
import http.server
import json
import os
import random
import secrets
import shutil
import socket
import ssl
import string
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QApplication,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

DISCOVERY_PORT = 47831
DEFAULT_HTTP_PORT = 8443
STATE_DIR = Path.home() / ".config" / "vibetime"

# Minimal, dependency-free WebRTC room page served over HTTPS by the host
ROOM_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>VibeTime Call</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
  body { margin:0; font-family:Inter,system-ui,sans-serif; background:#050816; color:#f1f5f9; display:flex; flex-direction:column; height:100vh; }
  header { padding:12px 20px; background:rgba(15,23,42,.85); border-bottom:1px solid rgba(255,255,255,.12); display:flex; justify-content:space-between; align-items:center; }
  .badge { background:rgba(56,189,248,.2); color:#7dd3fc; padding:4px 10px; border-radius:999px; font-weight:600; letter-spacing:2px; }
  .grid { flex:1; display:grid; grid-template-columns:1fr 1fr; gap:12px; padding:12px; }
  video { width:100%; height:100%; object-fit:cover; background:#0f172a; border-radius:18px; border:1px solid rgba(255,255,255,.14); }
  footer { padding:12px; display:flex; gap:10px; justify-content:center; background:rgba(15,23,42,.85); }
  button { padding:10px 18px; border-radius:12px; border:1px solid rgba(255,255,255,.18); background:#1e293b; color:#fff; cursor:pointer; font-size:14px; }
  button.hangup { background:#ef4444; border-color:#f87171; }
  #status { font-size:13px; color:#94a3b8; }
</style>
</head>
<body>
<header>
  <div><strong>VibeTime</strong> &nbsp;<span id="status">Connecting...</span></div>
  <div class="badge" id="roomCode"></div>
</header>
<div class="grid">
  <video id="localVideo" autoplay muted playsinline></video>
  <video id="remoteVideo" autoplay playsinline></video>
</div>
<footer>
  <button id="toggleMic">Mute Mic</button>
  <button id="toggleCam">Hide Cam</button>
  <button id="shareScreen">Share Screen</button>
  <button class="hangup" id="leave">Leave</button>
</footer>
<script>
const code = decodeURIComponent(location.pathname.split("/").pop() || "LOCAL");
document.getElementById("roomCode").textContent = code;
const peerId = Math.random().toString(36).slice(2, 10);
const statusEl = document.getElementById("status");
let pc, localStream, micOn = true, camOn = true, lastSeq = 0;

async function sendSignal(payload) {
  await fetch(`/api/signal/${encodeURIComponent(code)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ from: peerId, ...payload })
  });
}

async function init() {
  localStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
  document.getElementById("localVideo").srcObject = localStream;

  pc = new RTCPeerConnection({ iceServers: [] }); // Pure LAN P2P (no external server!)
  localStream.getTracks().forEach(t => pc.addTrack(t, localStream));
  pc.ontrack = e => {
    document.getElementById("remoteVideo").srcObject = e.streams[0];
    statusEl.textContent = "Connected (Direct P2P)";
  };
  pc.onicecandidate = e => {
    if (e.candidate) sendSignal({ type: "ice", candidate: e.candidate });
  };

  statusEl.textContent = "Waiting for peer...";
  setInterval(poll, 700);
  await sendSignal({ type: "hello" });
}

async function poll() {
  const res = await fetch(`/api/poll/${encodeURIComponent(code)}?peer=${peerId}&since=${lastSeq}`);
  const data = await res.json();
  for (const msg of data.messages) {
    lastSeq = Math.max(lastSeq, msg.seq);
    if (msg.type === "hello") {
      if (peerId > msg.from) {
        const offer = await pc.createOffer();
        await pc.setLocalDescription(offer);
        await sendSignal({ type: "offer", sdp: offer });
      }
    } else if (msg.type === "offer") {
      await pc.setRemoteDescription(msg.sdp);
      const answer = await pc.createAnswer();
      await pc.setLocalDescription(answer);
      await sendSignal({ type: "answer", sdp: answer });
    } else if (msg.type === "answer") {
      await pc.setRemoteDescription(msg.sdp);
    } else if (msg.type === "ice" && msg.candidate) {
      await pc.addIceCandidate(msg.candidate).catch(() => {});
    }
  }
}

document.getElementById("toggleMic").onclick = e => {
  micOn = !micOn;
  localStream.getAudioTracks().forEach(t => t.enabled = micOn);
  e.target.textContent = micOn ? "Mute Mic" : "Unmute Mic";
};
document.getElementById("toggleCam").onclick = e => {
  camOn = !camOn;
  localStream.getVideoTracks().forEach(t => t.enabled = camOn);
  e.target.textContent = camOn ? "Hide Cam" : "Show Cam";
};
document.getElementById("shareScreen").onclick = async () => {
  try {
    const scr = await navigator.mediaDevices.getDisplayMedia({ video: true });
    const track = scr.getVideoTracks()[0];
    const sender = pc.getSenders().find(s => s.track && s.track.kind === "video");
    if (sender) sender.replaceTrack(track);
    track.onended = () => {
      const camTrack = localStream.getVideoTracks()[0];
      if (sender && camTrack) sender.replaceTrack(camTrack);
    };
  } catch (err) {
    statusEl.textContent = "Screen share cancelled";
  }
};
document.getElementById("leave").onclick = () => {
  if (localStream) localStream.getTracks().forEach(t => t.stop());
  if (pc) pc.close();
  statusEl.textContent = "Call ended";
};

init().catch(err => { statusEl.textContent = "Camera/Mic error: " + err.message; });
</script>
</body>
</html>
"""


def get_lan_ip() -> str:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("10.255.255.255", 1))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return "127.0.0.1"


def generate_code() -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(6))


def ensure_tls_cert() -> tuple[Path, Path]:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    cert = STATE_DIR / "vibetime-cert.pem"
    key = STATE_DIR / "vibetime-key.pem"
    if not (cert.exists() and key.exists()):
        ip = get_lan_ip()
        cmd = [
            "openssl", "req", "-x509", "-newkey", "rsa:2048",
            "-keyout", str(key), "-out", str(cert),
            "-days", "365", "-nodes",
            "-subj", "/CN=vibetime.local",
            "-addext", f"subjectAltName=IP:{ip},IP:127.0.0.1,DNS:localhost",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return cert, key


class SignalingHost:
    def __init__(self, code: str, port: int = DEFAULT_HTTP_PORT):
        self.code = code.upper()
        self.port = port
        self.lan_ip = get_lan_ip()
        self.lock = threading.Lock()
        self.messages: list[dict] = []
        self.seq = 0
        self.running = False
        self.httpd = None
        self.udp_sock = None

    def start(self):
        cert, key = ensure_tls_cert()
        host_ref = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                pass

            def _send_json(self, obj, status=200):
                raw = json.dumps(obj).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                parsed = urllib.parse.urlparse(self.path)
                if parsed.path.startswith("/api/poll/"):
                    qs = urllib.parse.parse_qs(parsed.query)
                    peer = qs.get("peer", [""])[0]
                    since = int(qs.get("since", ["0"])[0])
                    with host_ref.lock:
                        msgs = [m for m in host_ref.messages if m["seq"] > since and m["from"] != peer]
                    self._send_json({"messages": msgs})
                    return
                if parsed.path.startswith("/room/"):
                    body = ROOM_HTML.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                self._send_json({"app": "VibeTime", "code": host_ref.code})

            def do_POST(self):
                if self.path.startswith("/api/signal/"):
                    length = int(self.headers.get("Content-Length", "0"))
                    payload = json.loads(self.rfile.read(length) or b"{}")
                    with host_ref.lock:
                        host_ref.seq += 1
                        payload["seq"] = host_ref.seq
                        host_ref.messages.append(payload)
                        if len(host_ref.messages) > 200:
                            host_ref.messages = host_ref.messages[-200:]
                    self._send_json({"ok": True, "seq": payload["seq"]})
                    return
                self._send_json({"error": "not found"}, 404)

        self.httpd = http.server.ThreadingHTTPServer(("0.0.0.0", self.port), Handler)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(str(cert), str(key))
        self.httpd.socket = ctx.wrap_socket(self.httpd.socket, server_side=True)
        self.running = True

        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        threading.Thread(target=self._discovery_responder, daemon=True).start()

    def _discovery_responder(self):
        self.udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.udp_sock.bind(("", DISCOVERY_PORT))
            self.udp_sock.settimeout(0.5)
        except OSError:
            return
        while self.running:
            try:
                data, addr = self.udp_sock.recvfrom(512)
            except socket.timeout:
                continue
            except OSError:
                break
            text = data.decode("utf-8", errors="ignore").strip()
            if text == f"VIBETIME_FIND:{self.code}":
                reply = json.dumps({"code": self.code, "url": self.room_url()}).encode("utf-8")
                self.udp_sock.sendto(reply, addr)

    def room_url(self) -> str:
        return f"https://{self.lan_ip}:{self.port}/room/{self.code}"

    def stop(self):
        self.running = False
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
        if self.udp_sock:
            self.udp_sock.close()


def discover_room_url(code: str, timeout: float = 2.0) -> str | None:
    code = code.strip().upper()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.settimeout(timeout)
    try:
        msg = f"VIBETIME_FIND:{code}".encode("utf-8")
        sock.sendto(msg, ("255.255.255.255", DISCOVERY_PORT))
        data, _ = sock.recvfrom(1024)
        obj = json.loads(data.decode("utf-8"))
        return obj.get("url")
    except OSError:
        return None
    finally:
        sock.close()


class VibeTimeWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.host: SignalingHost | None = None
        self.setWindowTitle("VibeTime — Free Local Calls & Jitsi")
        self.resize(560, 400)

        tabs = QTabWidget()
        self.setCentralWidget(tabs)

        # Tab 1: Local P2P Call (Zero paid servers)
        local_tab = QWidget()
        ll = QVBoxLayout(local_tab)
        host_box = QGroupBox("Host a Call on This Computer (Free — No Server Needed)")
        hl = QVBoxLayout(host_box)
        self.host_btn = QPushButton("Start Hosting a Call")
        self.host_btn.clicked.connect(self._toggle_host)
        self.code_lbl = QLabel("Code: —")
        self.code_lbl.setStyleSheet("font-size: 24px; font-weight: bold; letter-spacing: 3px;")
        self.url_lbl = QLabel("Windows/macOS/Phone URL: —")
        self.url_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        hl.addWidget(self.host_btn)
        hl.addWidget(self.code_lbl)
        hl.addWidget(self.url_lbl)
        ll.addWidget(host_box)

        join_box = QGroupBox("Join a VibeTime Code (Same Wi-Fi / LAN)")
        jl = QHBoxLayout(join_box)
        self.join_input = QLineEdit()
        self.join_input.setPlaceholderText("Enter 6-char code (e.g. A7K9PQ)")
        join_btn = QPushButton("Join Call")
        join_btn.clicked.connect(self._join_by_code)
        jl.addWidget(self.join_input)
        jl.addWidget(join_btn)
        ll.addWidget(join_box)
        ll.addWidget(QLabel(
            "<small>Other Vibed OS computers just enter the 6-char code. "
            "Windows, macOS, or phones can open the HTTPS URL (accept the local self-signed cert once).</small>"
        ))
        tabs.addTab(local_tab, "VibeTime Code (Local)")

        # Tab 2: Internet Call (Jitsi / Custom Server)
        web_tab = QWidget()
        wl = QVBoxLayout(web_tab)
        wl.addWidget(QLabel(
            "For calls over the internet without port forwarding, use Jitsi Meet or a self-hosted URL.\n"
            "Note: meet.jit.si requires hosts to sign in (Google/GitHub/Facebook); guests join via link."
        ))
        self.server_input = QLineEdit("https://meet.jit.si")
        self.room_input = QLineEdit()
        self.room_input.setPlaceholderText("Room name (leave blank for random)")
        open_jitsi_btn = QPushButton("Open Jitsi Call")
        open_jitsi_btn.clicked.connect(self._open_jitsi)
        wl.addWidget(QLabel("Server URL:"))
        wl.addWidget(self.server_input)
        wl.addWidget(QLabel("Room Name:"))
        wl.addWidget(self.room_input)
        wl.addWidget(open_jitsi_btn)
        wl.addStretch()
        tabs.addTab(web_tab, "Internet (Jitsi)")

    def _toggle_host(self):
        if self.host is None:
            code = generate_code()
            try:
                self.host = SignalingHost(code)
                self.host.start()
            except Exception as exc:
                self.host = None
                QMessageBox.critical(self, "VibeTime", f"Could not start host server:\n{exc}")
                return
            self.host_btn.setText("Stop Hosting")
            self.code_lbl.setText(f"Code: {code}")
            self.url_lbl.setText(f"Windows/macOS/Phone URL: {self.host.room_url()}")
            webbrowser.open(self.host.room_url())
        else:
            self.host.stop()
            self.host = None
            self.host_btn.setText("Start Hosting a Call")
            self.code_lbl.setText("Code: —")
            self.url_lbl.setText("Windows/macOS/Phone URL: —")

    def _join_by_code(self):
        code = self.join_input.text().strip().upper()
        if not code:
            return
        url = discover_room_url(code)
        if not url:
            QMessageBox.warning(
                self, "VibeTime",
                f"No VibeTime host found on your local network for code '{code}'.\n"
                "Make sure both devices are on the same Wi-Fi/LAN."
            )
            return
        webbrowser.open(url)

    def _open_jitsi(self):
        server = self.server_input.text().strip().rstrip("/")
        room = self.room_input.text().strip() or f"vibetime-{generate_code().lower()}"
        webbrowser.open(f"{server}/{urllib.parse.quote(room)}")

    def closeEvent(self, event):
        if self.host:
            self.host.stop()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    win = VibeTimeWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
