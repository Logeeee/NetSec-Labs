import re, struct
from scapy.all import rdpcap
from scapy.layers.bluetooth import ATT_Handle_Value_Notification
from scapy.layers.bluetooth4LE import BTLE

# scapy opens the capture and already understands the Bluetooth packets
logs = {}   # one bag of pieces per connection (one per sensor)
for p in rdpcap("capture-5.pcap"):
    if ATT_Handle_Value_Notification in p:
        v = p[ATT_Handle_Value_Notification].value   # number (2 bytes) + text
        n = struct.unpack("<H", v[:2])[0]
        logs.setdefault(p[BTLE].access_addr, {})[n] = v[2:]   # twice? same place

# put the pieces in number order; the good log is the one with the flag
for pieces in logs.values():
    log = b"".join(pieces[n] for n in sorted(pieces)).decode(errors="replace")
    if "netsec{" in log:
        print(log)
        print(re.search(r"netsec\{[^}]*\}", log).group(0))
