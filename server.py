"""The phone page: morning brief and drafts with Approve / Edit / Skip. The only place that can send, and only after a tap."""
import desk, json, os, secrets, socket, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
PIN = os.environ.get("DESK_PIN") or f"{secrets.randbelow(10**6):06d}"; KEY = secrets.token_hex(16); LOCK = threading.Lock(); tries = [0]
load = lambda: json.loads(desk.STATE.read_text(encoding="utf-8")) if desk.STATE.exists() else {"cards": [], "brief": [], "events": []}

class H(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def out(s, code, body, kind="application/json", extra=()):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode(); s.send_response(code); s.send_header("Content-Type", kind + "; charset=utf-8"); s.send_header("Content-Length", str(len(b)))
        for k, v in extra: s.send_header(k, v)
        s.end_headers(); s.wfile.write(b)
    ok = lambda s: f"desk={KEY}" in (s.headers.get("Cookie") or "")
    def do_GET(s):
        if s.path == "/": return s.out(200, (Path(__file__).parent / "phone.html").read_bytes(), "text/html")
        if s.path == "/state": return s.out(200, load()) if s.ok() else s.out(401, {"error": "pin"})
        s.out(404, {})
    def do_POST(s):
        d = json.loads(s.rfile.read(min(int(s.headers.get("Content-Length") or 0), 20000)) or b"{}")
        if s.path == "/pin":
            if tries[0] >= 10: return s.out(429, {"error": "locked, restart the desk"})
            if secrets.compare_digest(str(d.get("pin")), PIN): tries[0] = 0; return s.out(200, {}, extra=[("Set-Cookie", f"desk={KEY}; HttpOnly; SameSite=Strict; Max-Age=86400")])
            tries[0] += 1; return s.out(403, {"error": "wrong pin"})
        if not s.ok(): return s.out(401, {"error": "pin"})
        with LOCK:
            st = load(); c = next((c for c in st["cards"] if c["id"] == d.get("id")), None)
            if s.path != "/tap" or not c or c["status"] != "waiting": return s.out(409, {"error": "already handled"})   # one tap can never send twice
            if d["do"] == "send":
                text = str(d.get("text") or c["draft"]).strip(); desk.mailbox_.send(c["addr"], c["subject"], text, c["id"]); c["draft"], c["status"] = text, "sent"; desk.say("SENT after tap ->", c["name"])
            else: c["status"] = "skipped"; desk.say("skipped", c["name"])
            desk.STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8"); s.out(200, c)

def alarm(at):                                                          # the morning alarm: runs the desk every day while this window is open
    done = ""
    while True:
        now, day = time.strftime("%H:%M"), time.strftime("%Y%m%d")
        if now == at and done != day:
            done = day; desk.say("alarm", at)
            try:
                with LOCK: desk.run()
            except Exception as e: desk.say("could not run:", e)
        time.sleep(5)

if __name__ == "__main__":
    if "--now" in sys.argv: threading.Thread(target=desk.run, daemon=True).start()          # first run right away
    if "--at" in sys.argv: threading.Thread(target=alarm, args=(sys.argv[sys.argv.index("--at") + 1],), daemon=True).start()
    port = int(os.environ.get("DESK_PORT", 8787)); host = "0.0.0.0" if "--phone" in sys.argv else "127.0.0.1"
    ip = "127.0.0.1"
    if host != ip: q = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); q.connect(("10.255.255.255", 1)); ip = q.getsockname()[0]
    print(f"Open http://{ip}:{port} on your {'phone (same Wi-Fi)' if host != '127.0.0.1' else 'computer'}   PIN {PIN}", flush=True); ThreadingHTTPServer((host, port), H).serve_forever()
