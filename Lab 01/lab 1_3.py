import json, os, ssl, threading, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__)) + "/"
sessions = {}

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _reply(self, code, body=b"", ctype="text/plain", cookie=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, obj, cookie=None):
        self._reply(code, json.dumps(obj).encode(), "application/json", cookie)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            self._reply(200, b"ok")
        elif p == "/me":
            user = sessions.get(self._cookie())
            self._json(200, {"user": user}) if user else self._json(401, {"error": "unauthorized"})
        elif p == "/whoami":
            cn = self._cn()
            self._reply(200, cn.encode()) if cn else self._reply(401, b"no client cert")
        else:
            self._reply(404, b"not found")

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path.split("?")[0] != "/login":
            return self._reply(404, b"not found")
        try:
            d = json.loads(raw)
            ok = d["password"] == "netsec"
        except Exception:
            ok = False
        if not ok:
            return self._json(401, {"error": "wrong password"})
        tok = uuid.uuid4().hex
        sessions[tok] = d["user"]
        self._json(200, {"ok": True}, cookie=f"session={tok}; Secure; HttpOnly; Path=/")

    def _cookie(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "session":
                return v

    def _cn(self):
        for rdn in (self.connection.getpeercert() or {}).get("subject", ()):
            for k, v in rdn:
                if k == "commonName":
                    return v

    def log_message(self, *a):
        pass

class S(ThreadingHTTPServer):
    def handle_error(self, *a):
        pass

def serve(port, ctx):
    srv = S(("0.0.0.0", port), H)
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    srv.serve_forever()

c1 = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
c1.load_cert_chain(BASE + "server.crt", BASE + "server.key")

c2 = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
c2.load_cert_chain(BASE + "server.crt", BASE + "server.key")
c2.load_verify_locations(BASE + "ca.crt")
c2.verify_mode = ssl.CERT_REQUIRED

threading.Thread(target=serve, args=(8443, c1), daemon=True).start()
threading.Thread(target=serve, args=(8444, c2), daemon=True).start()
print("ready on 8443 and 8444")
threading.Event().wait()
