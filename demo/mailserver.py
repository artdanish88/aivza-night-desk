"""A tiny real mail server for tests: IMAP on 1143, SMTP on 1025. Mails are .eml files in demo/inbox, sent mail lands in demo/sent."""
import re, socketserver, threading, time
from pathlib import Path
H = Path(__file__).parent; IN, OUT = H / "inbox", H / "sent"; OUT.mkdir(exist_ok=True)
class Imap(socketserver.StreamRequestHandler):
    def handle(s):
        w = lambda x: s.wfile.write((x + "\r\n").encode()); w("* OK ready")
        for l in s.rfile:
            p = l.decode(errors="ignore").strip().split(" ", 2)
            if len(p) < 2: continue
            t, c = p[0], p[1].upper(); a = p[2] if len(p) > 2 else ""; f = sorted(IN.glob("*.eml"))
            if c == "CAPABILITY": w("* CAPABILITY IMAP4rev1")
            elif c in ("SELECT", "EXAMINE"): w(f"* {len(f)} EXISTS")
            elif c == "SEARCH": w("* SEARCH " + " ".join(str(i + 1) for i in range(len(f))))
            elif c == "FETCH":
                i = int(a.split()[0]); b = f[i - 1].read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                w(f"* {i} FETCH (BODY[] {{{len(b)}}}"); s.wfile.write(b); w(")")
            elif c == "LOGOUT": w("* BYE"); w(f"{t} OK"); return
            w(f"{t} OK {'[READ-ONLY] ' if c == 'EXAMINE' else ''}{c} done")
class Smtp(socketserver.StreamRequestHandler):
    def handle(s):
        w = lambda x: s.wfile.write((x + "\r\n").encode()); w("220 demo")
        while (l := s.rfile.readline()):
            c = l.decode(errors="ignore").strip().upper()
            if c.startswith(("EHLO", "HELO")): w("250 demo")
            elif c == "DATA":
                w("354 go"); b = b""
                while (x := s.rfile.readline()) not in (b".\r\n", b""): b += x
                (OUT / f"{time.strftime('%H%M%S')}_{len(list(OUT.glob('*')))}.eml").write_bytes(b); w("250 saved")
            elif c == "QUIT": w("221 bye"); return
            else: w("250 ok")
if __name__ == "__main__":
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    threading.Thread(target=socketserver.ThreadingTCPServer(("127.0.0.1", 1025), Smtp).serve_forever, daemon=True).start(); print("demo mail server on 1143 / 1025", flush=True); socketserver.ThreadingTCPServer(("127.0.0.1", 1143), Imap).serve_forever()
