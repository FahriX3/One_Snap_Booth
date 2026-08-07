from flask import Flask, render_template_string, request, jsonify, send_file
import json
import socket
import os
import threading
import qrcode
import io
from zeroconf import ServiceInfo, Zeroconf

app = Flask(__name__)
CONFIG_FILE = "config.json"
PHOTO_DIR = "hasil_foto"

def get_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

def start_zeroconf():
    ip = get_ip()
    desc = {'version': '1.0'}
    info = ServiceInfo(
        "_http._tcp.local.",
        "OneSnap Admin._http._tcp.local.",
        addresses=[socket.inet_aton(ip)],
        port=5000,
        properties=desc,
        server="onesnap.local.",
    )
    zeroconf = Zeroconf()
    zeroconf.register_service(info)
    return zeroconf

def send_udp_cmd(cmd):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(cmd.encode('utf-8'), ("127.0.0.1", 9999))
    sock.close()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>OneSnap Admin Panel</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        body { 
            background: radial-gradient(circle at top left, #1e293b, #0f172a); 
            color: #f8fafc; 
            font-family: 'Outfit', sans-serif;
            min-height: 100vh;
        }
        .glass-card { 
            background: rgba(30, 41, 59, 0.7); 
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.1); 
            border-radius: 16px;
            margin-bottom: 24px;
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        }
        .form-control { 
            background: rgba(15, 23, 42, 0.6); 
            color: #fff; 
            border: 1px solid rgba(255, 255, 255, 0.1); 
            border-radius: 8px;
        }
        .form-control:focus { 
            background: rgba(15, 23, 42, 0.9); 
            color: #fff; 
            border-color: #38bdf8; 
            box-shadow: 0 0 0 0.25rem rgba(56, 189, 248, 0.25);
        }
        .btn-glass {
            border-radius: 8px;
            font-weight: 600;
            letter-spacing: 0.5px;
            transition: all 0.3s ease;
        }
        .btn-glass:hover {
            transform: translateY(-2px);
        }
        .gallery-img { 
            width: 100%; 
            height: auto; 
            border-radius: 8px; 
            margin-bottom: 15px;
            border: 2px solid rgba(255,255,255,0.05);
            transition: transform 0.3s ease;
        }
        .gallery-img:hover {
            transform: scale(1.05);
            border-color: #38bdf8;
        }
        .logo-container {
            text-align: center;
            margin: 30px 0;
        }
        .logo-container img {
            max-width: 250px;
            filter: drop-shadow(0 0 20px rgba(56, 189, 248, 0.4));
        }
        h4 { color: #e2e8f0; font-weight: 700; }
        .text-gradient {
            background: linear-gradient(to right, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
    </style>
</head>
<body>
<div class="container pb-5">
    <div class="logo-container">
        <img src="/logo" alt="OneSnap Logo">
    </div>
    
    <div class="row">
        <!-- Settings -->
        <div class="col-md-6">
            <div class="glass-card p-4 h-100">
                <h4 class="mb-4">⚙️ <span class="text-gradient">Konfigurasi</span></h4>
                <form id="configForm">
                    <div class="mb-3">
                        <label class="form-label text-secondary">Upload URL</label>
                        <input type="text" id="upload_url" class="form-control">
                    </div>
                    <div class="mb-3">
                        <label class="form-label text-secondary">QR Base URL</label>
                        <input type="text" id="base_url_qr" class="form-control">
                    </div>
                    <div class="row">
                        <div class="col-6 mb-4">
                            <label class="form-label text-secondary">Max Photos</label>
                            <input type="number" id="max_photos" class="form-control">
                        </div>
                        <div class="col-6 mb-4">
                            <label class="form-label text-secondary">QR Timeout (s)</label>
                            <input type="number" id="qr_timeout" class="form-control">
                        </div>
                    </div>
                    <button type="button" class="btn btn-primary btn-glass w-100 py-2" onclick="saveConfig()">Simpan & Terapkan</button>
                </form>
            </div>
        </div>

        <!-- Remote Control -->
        <div class="col-md-6 mt-4 mt-md-0">
            <div class="glass-card p-4 h-100">
                <h4 class="mb-3">🎮 <span class="text-gradient">Remote Control</span></h4>
                <p class="text-muted small mb-4">Kendalikan mesin dari jarak jauh tanpa menyentuh Arduino.</p>
                <div class="d-grid gap-3">
                    <button class="btn btn-success btn-glass py-2" onclick="sendCmd('SYS:ON')">🟢 MULAI SESI</button>
                    <button class="btn btn-warning btn-glass py-2 text-dark" onclick="sendCmd('TRIG:SHOOT|14830180')">📸 JEPRET (TIMER 3s)</button>
                    <button class="btn btn-info btn-glass py-2 text-dark" onclick="sendCmd('TRIG:SHOOT|14830184')">⚡ JEPRET INSTAN</button>
                    <button class="btn btn-secondary btn-glass py-2 text-light" onclick="sendCmd('TRIG:SHOOT|14830178')">🪞 FLIP (MIRROR) KAMERA</button>
                    <button class="btn btn-danger btn-glass py-2" onclick="sendCmd('SYS:OFF')">🛑 AKHIRI SESI (TAMPIL QR)</button>
                </div>
            </div>
        </div>
    </div>

    <!-- Gallery -->
    <div class="glass-card p-4 mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h4 class="mb-0">🖼️ <span class="text-gradient">Local Backup Gallery</span></h4>
            <button class="btn btn-outline-info btn-glass btn-sm px-3" onclick="loadGallery()">🔄 Refresh</button>
        </div>
        <div id="galleryContent" class="row"></div>
    </div>

</div>

<!-- Modal QR Code -->
<div class="modal fade" id="qrModal" tabindex="-1">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content glass-card border-0">
      <div class="modal-header border-bottom border-secondary">
        <h5 class="modal-title">QR Code Sesi: <span id="qrSessionId" class="text-info"></span></h5>
        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body text-center p-4">
        <img id="qrImage" src="" class="img-fluid shadow-lg" style="max-width:280px; background:white; padding:15px; border-radius:15px;">
        <div class="mt-4 text-break" id="qrUrlText" style="font-size: 0.9em; color:#94a3b8; padding: 10px; background: rgba(0,0,0,0.3); border-radius: 8px;"></div>
      </div>
    </div>
  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
<script>
    async function loadConfig() {
        let res = await fetch('/api/config');
        let data = await res.json();
        document.getElementById('upload_url').value = data.upload_url;
        document.getElementById('base_url_qr').value = data.base_url_qr;
        document.getElementById('max_photos').value = data.max_photos;
        document.getElementById('qr_timeout').value = data.qr_timeout;
    }

    async function saveConfig() {
        let data = {
            upload_url: document.getElementById('upload_url').value,
            base_url_qr: document.getElementById('base_url_qr').value,
            max_photos: parseInt(document.getElementById('max_photos').value),
            qr_timeout: parseInt(document.getElementById('qr_timeout').value)
        };
        await fetch('/api/config', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        alert('Config Saved! Aplikasi utama sudah terupdate otomatis.');
    }

    async function sendCmd(cmd) {
        await fetch('/api/cmd', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({cmd: cmd})
        });
    }

    function showQR(sessionId) {
        let baseUrl = document.getElementById('base_url_qr').value;
        document.getElementById('qrSessionId').innerText = sessionId;
        document.getElementById('qrUrlText').innerText = baseUrl + sessionId;
        document.getElementById('qrImage').src = '/api/qr/' + sessionId;
        var myModal = new bootstrap.Modal(document.getElementById('qrModal'));
        myModal.show();
    }

    async function loadGallery() {
        let res = await fetch('/api/gallery');
        let sessions = await res.json();
        let html = '';
        for (let s of sessions) {
            html += `<div class="col-12 mb-3">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <h5 class="text-info mb-0">📁 Sesi: ${s.session_id}</h5>
                            <button class="btn btn-sm btn-outline-info btn-glass" onclick="showQR('${s.session_id}')">📲 Tampilkan QR</button>
                        </div>
                        <div class="row">`;
            for (let img of s.images) {
                html += `<div class="col-4 col-md-2"><img src="/image/${s.session_id}/${img}" class="gallery-img shadow"></div>`;
            }
            html += `</div></div><hr class="border-secondary">`;
        }
        document.getElementById('galleryContent').innerHTML = html;
    }

    window.onload = () => {
        loadConfig();
        loadGallery();
    };
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)
    
@app.route("/logo")
def serve_logo():
    path = os.path.abspath("logo_transparant.png")
    if os.path.exists(path):
        return send_file(path)
    return "Not Found", 404

@app.route("/api/config", methods=["GET"])
def get_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return jsonify(json.load(f))
    return jsonify({})

@app.route("/api/config", methods=["POST"])
def save_config():
    data = request.json
    with open(CONFIG_FILE, 'w') as f:
        json.dump(data, f, indent=4)
    return jsonify({"status": "ok"})

@app.route("/api/cmd", methods=["POST"])
def handle_cmd():
    data = request.json
    send_udp_cmd(data.get("cmd", ""))
    return jsonify({"status": "sent"})

@app.route("/api/gallery", methods=["GET"])
def get_gallery():
    if not os.path.exists(PHOTO_DIR):
        return jsonify([])
    
    sessions = []
    try:
        dirs = [d for d in os.listdir(PHOTO_DIR) if os.path.isdir(os.path.join(PHOTO_DIR, d))]
        dirs.sort(key=lambda x: os.path.getctime(os.path.join(PHOTO_DIR, x)), reverse=True)
        
        for d in dirs:
            session_path = os.path.join(PHOTO_DIR, d)
            images = [f for f in os.listdir(session_path) if f.endswith(".jpg")]
            if images:
                sessions.append({
                    "session_id": d,
                    "images": sorted(images)
                })
    except Exception as e:
        print(f"Error reading gallery: {e}")
        
    return jsonify(sessions)

@app.route("/api/qr/<session_id>")
def generate_qr(session_id):
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            config = json.load(f)
    else:
        config = {}
        
    base_url = config.get("base_url_qr", "https://booth.404zone.web.id/gallery.php?id=")
    url = f"{base_url}{session_id}"
    
    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white")
    
    byte_stream = io.BytesIO()
    img_qr.save(byte_stream, format="PNG")
    byte_stream.seek(0)
    return send_file(byte_stream, mimetype='image/png')

@app.route("/image/<session_id>/<filename>")
def serve_image(session_id, filename):
    path = os.path.join(PHOTO_DIR, session_id, filename)
    if os.path.exists(path):
        return send_file(os.path.abspath(path))
    return "Not Found", 404

if __name__ == "__main__":
    ip = get_ip()
    print("="*50)
    print("🚀 ONESNAP ADMIN SERVER AKTIF 🚀")
    print(f"Buka di Browser/HP: http://{ip}:5000")
    print("Atau gunakan mDNS : http://onesnap.local:5000")
    print("="*50)
    
    zc = None
    try:
        zc = start_zeroconf()
    except Exception as e:
        print(f"Gagal menyalakan mDNS, silakan gunakan IP saja: {e}")
        
    try:
        app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
    finally:
        if zc:
            zc.close()
