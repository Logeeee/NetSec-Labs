import socket, threading

store = {}          # key-value condiviso tra tutte le connessioni
lock = threading.Lock()

def reply(line):
    cmd, _, rest = line.partition(" ")
    if cmd == "PING":
        return "PONG"
    if cmd == "ECHO":
        return rest                      # tutto cio' che c'e' dopo il primo spazio
    if cmd == "SET":
        key, _, value = rest.partition(" ")
        if not key or not value:
            return "ERR"                 # SET senza valore (o senza key)
        with lock:
            store[key] = value
        return "OK"
    if cmd == "GET":
        if not rest:
            return "ERR"                 # GET senza key
        with lock:
            return store.get(rest, "NOT_FOUND")
    return "ERR"                         # comando sconosciuto

def handle(conn):
    buf = b""
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            buf += data
            while b"\n" in buf:          # gestisce comandi spezzati o multipli in un segmento
                line, buf = buf.split(b"\n", 1)
                conn.sendall((reply(line.decode("latin-1")) + "\n").encode("latin-1"))
    except Exception:
        pass
    finally:
        conn.close()

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("0.0.0.0", 9001))
s.listen()
print("ready on 9001")
while True:                              # un thread per client = concorrenza
    conn, _ = s.accept()
    threading.Thread(target=handle, args=(conn,), daemon=True).start()
