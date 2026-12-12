from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

token = ""

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self._send(200, b"ok")
        elif self.path == "/claim":
            self._send(200, token.encode())
        else:
            self._send(404, b"not found")

    def do_POST(self):
        global token
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/claim":
            token = body.decode()
            self._send(200, b"ok")
        else:
            self._send(404, b"not found")

    def log_message(self, *a):
        pass

ThreadingHTTPServer(("0.0.0.0", 8090), H).serve_forever()
