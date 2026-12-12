import socket, zlib


counter_val = bytes.fromhex("d4ca")
chal_val = bytes.fromhex("528c0a48")
cmd = bytes.fromhex("4dd4cad775f129545a9967")
status = bytes.fromhex("4cd4cad775f129e051eec1")
xor = lambda a, b: bytes(x ^ y for x, y in zip(a, b))

key = bytearray(11)
key[0] = status[0]
key[1:3] = xor(cmd[1:3], counter_val)
key[3:7] = xor(cmd[3:7], chal_val)
OPEN_OPCODE = cmd[0] ^ key[0]
crc = zlib.crc32(bytes([OPEN_OPCODE]) + counter_val + chal_val).to_bytes(4, "little")
key[7:11] = xor(cmd[7:11], crc)
key = bytes(key)
print("key:", key.hex(), "opcode:", hex(OPEN_OPCODE))

HANDLE = "0x0037"
counter = 62000

server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 9101))
server.listen()
print("Ready. Waiting...")

while True:
    conn, _ = server.accept()
    line = conn.recv(4096).decode().strip()
    challenge = bytes.fromhex(line.split()[2])
    start = bytes([OPEN_OPCODE]) + counter.to_bytes(2, "little") + challenge
    message = start + zlib.crc32(start).to_bytes(4, "little")
    frame = bytes(message[i] ^ key[i] for i in range(11))
    conn.sendall(("WRITE " + HANDLE + " " + frame.hex() + "\n").encode())
    counter += 100
    print("Lock:", conn.recv(4096).decode().strip())
    conn.close()
