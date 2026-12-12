import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

notes = {}
lock = __import__("threading").Lock()
next_id = [1]

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, code, obj=None):
        body = b"" if obj is None else json.dumps(obj).encode()
        self.send_response(code)
        if obj is None:
            self.send_header("Content-Length", "0")
        else:
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _drain(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            self.rfile.read(n)

    def _route(self):
        p = urlparse(self.path).path
        if p == "/":       return ("root", None)
        if p == "/echo":   return ("echo", None)
        if p == "/notes":  return ("notes", None)
        m = re.fullmatch(r"/notes/(.+)", p)
        if m:              return ("note", m.group(1))
        return (None, None)

    def do_GET(self):
        kind, arg = self._route()
        if kind == "root":
            self._send(200, {"ok": True})
        elif kind == "echo":
            msg = parse_qs(urlparse(self.path).query).get("msg", [""])[0]
            self._send(200, {"msg": msg})
        elif kind == "note":
            if not arg.isdigit():
                return self._send(404, {"error": "not found"})
            with lock:
                txt = notes.get(int(arg))
            self._send(200, {"id": int(arg), "text": txt}) if txt is not None \
                else self._send(404, {"error": "not found"})
        elif kind == "notes":
            self._send(405, {"error": "method not allowed"})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        kind, _ = self._route()
        if kind != "notes":
            return self._send(405 if kind else 404, {"error": "not allowed"})
        ct = (self.headers.get("Content-Type") or "").split(";")[0].strip()
        if ct != "application/json":
            return self._send(415, {"error": "unsupported media type"})
        try:
            data = json.loads(raw)
        except Exception:
            return self._send(400, {"error": "malformed json"})
        if not isinstance(data, dict) or not isinstance(data.get("text"), str):
            return self._send(400, {"error": "missing or non-string text"})
        with lock:
            i = next_id[0]
            next_id[0] += 1
            notes[i] = data["text"]
        self._send(201, {"id": i})

    def do_DELETE(self):
        self._drain()
        kind, arg = self._route()
        if kind != "note":
            return self._send(405 if kind else 404, {"error": "not allowed"})
        if not arg.isdigit():
            return self._send(404, {"error": "not found"})
        with lock:
            gone = notes.pop(int(arg), None) is not None
        self._send(204) if gone else self._send(404, {"error": "not found"})

    def do_PUT(self):
        self._wrong()
    def do_PATCH(self):
        self._wrong()

    def _wrong(self):
        self._drain()
        kind, _ = self._route()
        self._send(405 if kind else 404, {"error": "method not allowed"})

    def log_message(self, *a):
        pass

ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
