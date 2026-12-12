from scapy.all import *
import struct, re

pkts = rdpcap('capture-5(1).pcap')
p1 = open('expense-form.txt', 'rb').read()

groups = {}
for p in pkts:
    raw = bytes(p)
    if len(raw) < 50: continue
    rt = struct.unpack('<H', raw[2:4])[0]
    d1 = 26 if ((raw[rt] >> 4) & 8) else 24
    off = rt + d1
    pn = (raw[off] << 48) | (raw[off+1] << 32) | (raw[off+4] << 24) | (raw[off+5] << 16) | (raw[off+6] << 8) | raw[off+7]
    payload = raw[off+8:-8]  # MIC già tolto qui
    if len(payload) > 100:
        groups.setdefault(pn, []).append(payload)

for pn, frames in groups.items():
    if len(frames) < 2: continue
    for i in range(len(frames)):
        for j in range(i+1, len(frames)):
            c1, c2 = frames[i], frames[j]
            for offset in [40, 48, 56]:
                n = min(len(c1)-offset, len(c2)-offset, len(p1))
                xor = bytes(a ^ b for a, b in zip(c1[offset:offset+n], c2[offset:offset+n]))
                p2 = bytes(a ^ b for a, b in zip(xor, p1[:n]))
                m = re.search(rb'netsec{[^}]+}', p2)
                if m:
                    print("FLAG:", m.group().decode())
