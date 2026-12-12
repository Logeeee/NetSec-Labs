import hashlib

async def app(scope, receive, send):
    body = b""
    while True:
        m = await receive()
        body += m.get("body", b"")
        if not m.get("more_body"):
            break

    ver = scope.get("http_version", "1.1")
    proto = {"2": "HTTP/2", "3": "HTTP/3"}.get(ver, "HTTP/1.1")
    path = scope["path"]

    if path == "/":
        out, status = b"ok", 200
    elif path == "/proto":
        out, status = proto.encode(), 200
    elif path == "/hash":
        out, status = hashlib.sha256(body).hexdigest().encode(), 200
    else:
        out, status = b"not found", 404

    await send({"type": "http.response.start", "status": status, "headers": [
        (b"content-type", b"text/plain"),
        (b"alt-svc", b'h3=":4433"'),
    ]})
    await send({"type": "http.response.body", "body": out})
