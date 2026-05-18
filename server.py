#!/usr/bin/env python3
"""
SaaS Stack 2026 — Auth + Static + Pricing Server
Run locally: python server.py  →  http://localhost:8000
Railway:     automatically uses PORT env variable + binds to 0.0.0.0
"""

import http.server
import socketserver
import json
import hashlib
import uuid
import datetime
import threading
import os                                              # ← ADDED for PORT env var
from pathlib import Path
from urllib.parse import urlparse, parse_qs

# ── Railway injects PORT automatically. Locally defaults to 8000 ──────────────
PORT      = int(os.environ.get("PORT", 8000))         # ← CHANGED (was: PORT = 8000)
DIRECTORY = Path(__file__).parent

USERS_FILE    = DIRECTORY / "data" / "users.json"
SESSIONS_FILE = DIRECTORY / "data" / "sessions.json"
LOGINS_FILE   = DIRECTORY / "data" / "logins.json"

ADMIN_EMAIL    = "purple123@gmail.com"
ADMIN_PASSWORD = "123456"

# ── helpers ───────────────────────────────────────────────────────────────────

def ensure_data_dir():
    (DIRECTORY / "data").mkdir(exist_ok=True)
    for f, d in [(USERS_FILE, "{}"), (SESSIONS_FILE, "{}"), (LOGINS_FILE, "[]")]:
        if not f.exists():
            f.write_text(d)

def load(path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default

def save(path, data):
    path.write_text(json.dumps(data, indent=2))

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def get_ip(handler):
    fwd = handler.headers.get("X-Forwarded-For")
    return fwd.split(",")[0].strip() if fwd else handler.client_address[0]

def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def make_token():
    return str(uuid.uuid4())

def record_login(email, ip, role):
    logins = load(LOGINS_FILE, [])
    logins.append({"email": email, "ip": ip, "role": role, "time": now()})
    save(LOGINS_FILE, logins)

# ── request handler ───────────────────────────────────────────────────────────

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIRECTORY), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        p = parsed.path
        if p == "/":
            return self._redirect("/start.html")
        if p == "/api/verify":
            return self._verify_session(parsed)
        if p == "/api/admin/users":
            return self._admin_users(parsed)
        if p == "/api/admin/stats":
            return self._admin_stats(parsed)
        if p == "/api/pricing/all":
            return self._pricing_all()
        if p == "/api/pricing/status":
            return self._pricing_status()
        if p.startswith("/api/pricing/tool/"):
            tool = p.split("/api/pricing/tool/")[1].rstrip("/")
            return self._pricing_tool(tool)
        return super().do_GET()

    def do_POST(self):
        body = self._read_body()
        p = urlparse(self.path).path
        if p == "/api/signup":
            self._signup(body)
        elif p == "/api/login":
            self._login(body)
        elif p == "/api/logout":
            self._logout(body)
        elif p == "/api/admin/scrape":
            self._trigger_scrape(body)
        else:
            self._json(404, {"error": "Not found"})

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    # ── auth routes ──────────────────────────────────────────────────────────

    def _signup(self, body):
        users = load(USERS_FILE, {})
        email = body.get("email", "").strip().lower()
        pw    = body.get("password", "")
        name  = body.get("name", "").strip()
        if not email or not pw or not name:
            return self._json(400, {"error": "All fields required"})
        if email == ADMIN_EMAIL:
            return self._json(403, {"error": "Cannot register with that email"})
        if email in users:
            return self._json(409, {"error": "Email already registered"})
        users[email] = {
            "name": name, "password": hash_pw(pw), "created_at": now(),
            "ip_addresses": [], "login_count": 0, "last_login": "Never", "last_ip": "—"
        }
        save(USERS_FILE, users)
        self._json(200, {"success": True})

    def _login(self, body):
        ip    = get_ip(self)
        email = body.get("email", "").strip().lower()
        pw    = body.get("password", "")
        if email == ADMIN_EMAIL and pw == ADMIN_PASSWORD:
            token = make_token()
            sessions = load(SESSIONS_FILE, {})
            sessions[token] = {"email": email, "role": "admin", "ip": ip, "created_at": now()}
            save(SESSIONS_FILE, sessions)
            record_login(email, ip, "admin")
            return self._json(200, {"success": True, "token": token, "role": "admin", "name": "Admin"})
        users = load(USERS_FILE, {})
        if email not in users or users[email]["password"] != hash_pw(pw):
            return self._json(401, {"error": "Invalid email or password"})
        u = users[email]
        if ip not in u.get("ip_addresses", []):
            u.setdefault("ip_addresses", []).append(ip)
        u["login_count"] = u.get("login_count", 0) + 1
        u["last_login"]  = now()
        u["last_ip"]     = ip
        save(USERS_FILE, users)
        token = make_token()
        sessions = load(SESSIONS_FILE, {})
        sessions[token] = {"email": email, "role": "user", "name": u["name"], "ip": ip, "created_at": now()}
        save(SESSIONS_FILE, sessions)
        record_login(email, ip, "user")
        self._json(200, {"success": True, "token": token, "role": "user", "name": u["name"]})

    def _logout(self, body):
        token = body.get("token", "")
        sessions = load(SESSIONS_FILE, {})
        sessions.pop(token, None)
        save(SESSIONS_FILE, sessions)
        self._json(200, {"success": True})

    # ── session verify ────────────────────────────────────────────────────────

    def _verify_session(self, parsed):
        qs    = parse_qs(parsed.query)
        token = qs.get("token", [""])[0]
        sessions = load(SESSIONS_FILE, {})
        if token in sessions:
            s = sessions[token]
            self._json(200, {"valid": True, "role": s.get("role", "user"), "name": s.get("name", "")})
        else:
            self._json(200, {"valid": False})

    # ── admin routes ──────────────────────────────────────────────────────────

    def _check_admin(self, parsed):
        qs    = parse_qs(parsed.query)
        token = qs.get("token", [""])[0]
        sessions = load(SESSIONS_FILE, {})
        return token in sessions and sessions[token].get("role") == "admin"

    def _admin_users(self, parsed):
        if not self._check_admin(parsed):
            return self._json(401, {"error": "Unauthorized"})
        users    = load(USERS_FILE, {})
        sessions = load(SESSIONS_FILE, {})
        logins   = load(LOGINS_FILE, [])
        active   = {s["email"] for s in sessions.values() if s.get("role") == "user"}
        result   = []
        for email, d in users.items():
            result.append({
                "email": email, "name": d.get("name", ""),
                "created_at": d.get("created_at", ""),
                "last_login": d.get("last_login", "Never"),
                "last_ip":    d.get("last_ip", "—"),
                "all_ips":    d.get("ip_addresses", []),
                "login_count": d.get("login_count", 0),
                "is_active":  email in active
            })
        self._json(200, {"users": result, "total": len(result), "active": len(active), "logins": logins[-100:]})

    def _admin_stats(self, parsed):
        if not self._check_admin(parsed):
            return self._json(401, {"error": "Unauthorized"})
        users    = load(USERS_FILE, {})
        sessions = load(SESSIONS_FILE, {})
        logins   = load(LOGINS_FILE, [])
        today    = datetime.date.today().isoformat()
        today_n  = sum(1 for l in logins if l.get("time", "").startswith(today))
        self._json(200, {
            "total_users":     len(users),
            "active_sessions": len([s for s in sessions.values() if s.get("role") == "user"]),
            "today_logins":    today_n,
            "total_logins":    len(logins)
        })

    # ── pricing routes ────────────────────────────────────────────────────────

    def _pricing_all(self):
        data_dir = DIRECTORY / "pricing_tracker" / "data"
        result   = {}
        tools    = ["hubspot","salesforce","zoho","pipedrive","freshsales",
                    "mailchimp","activecampaign","brevo","jira","asana","notion","zapier","make"]
        for tool in tools:
            f = data_dir / f"{tool}.json"
            if f.exists():
                try:
                    content = json.loads(f.read_text())
                    result[tool] = content[0] if isinstance(content, list) else content
                except Exception:
                    result[tool] = None
            else:
                result[tool] = None
        self._json(200, {"pricing": result, "count": len([v for v in result.values() if v])})

    def _pricing_tool(self, tool):
        safe = tool.lower().replace("-", "_").replace(" ", "_")
        f    = DIRECTORY / "pricing_tracker" / "data" / f"{safe}.json"
        if f.exists():
            try:
                content = json.loads(f.read_text())
                self._json(200, content[0] if isinstance(content, list) else content)
                return
            except Exception:
                pass
        self._json(404, {"error": f"No data for {tool}"})

    def _pricing_status(self):
        f = DIRECTORY / "pricing_tracker" / "data" / "_scrape_status.json"
        if f.exists():
            try:
                self._json(200, json.loads(f.read_text()))
                return
            except Exception:
                pass
        self._json(200, {"status": "never_run"})

    def _trigger_scrape(self, body):
        token    = body.get("token", "")
        sessions = load(SESSIONS_FILE, {})
        if token not in sessions or sessions[token].get("role") != "admin":
            return self._json(401, {"error": "Unauthorized"})
        tools = body.get("tools", None)
        def run():
            try:
                from pricing_tracker.scheduler import run_spider
                run_spider(tools)
            except Exception as e:
                print(f"[Server] Scrape trigger error: {e}")
        threading.Thread(target=run, daemon=True).start()
        self._json(200, {"success": True, "message": "Scrape started", "tools": tools or "all"})

    # ── utils ─────────────────────────────────────────────────────────────────

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length:
            try:
                return json.loads(self.rfile.read(length))
            except Exception:
                return {}
        return {}

    def _json(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.end_headers()

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        if self.path.endswith(".json"):
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def log_message(self, fmt, *args):
        print(f"[{self.client_address[0]}] {fmt % args}")

# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    ensure_data_dir()

    print(f"🚀  SaaS Stack server → http://localhost:{PORT}")
    print(f"📂  Serving: {DIRECTORY}")
    print(f"🔐  Admin: {ADMIN_EMAIL}  /  {ADMIN_PASSWORD}")
    print(f"💾  Data:   {DIRECTORY / 'data'}")

    try:
        from pricing_tracker.scheduler import start_background_scheduler
        start_background_scheduler()
    except ImportError:
        print("⚠️  pricing_tracker not found — run: pip install scrapy scrapy-playwright playwright")
        print("⚠️  Then: playwright install chromium")
    except Exception as e:
        print(f"⚠️  Scheduler error: {e}")

    print(f"\n✅  Listening on 0.0.0.0:{PORT}")
    print("Press Ctrl+C to stop\n")

    # ── 3 lines changed for Railway ───────────────────────────────────────────
    # 1. import os + PORT = int(os.environ.get("PORT", 8000))  ← top of file
    # 2. allow_reuse_address = True  → no "port already in use" on redeploy
    # 3. bind "0.0.0.0" not ""       → Railway needs this to expose the port
    socketserver.TCPServer.allow_reuse_address = True                      # ← ADDED
    with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:     # ← CHANGED
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n✅  Server stopped")