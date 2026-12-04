# Lab 3 – Challenge "GATT log" (BLE)
## What I did
I wrote `lab4.py`. At first I tried to read the raw bytes by hand, then I let
scapy do the parsing (it already understands Bluetooth packets), so the script
stayed short. It does four things:
1. Opens the capture and keeps only the *notifications*: the small messages
   that carry the log pieces.
2. Reads each piece: a number (2 bytes, little-endian) + a bit of text.
3. Saves the pieces in a dictionary `number -> text`, one dictionary per
   connection (two sensors = two connections, so the logs don't mix).
   If a piece arrives twice it overwrites itself: duplicates disappear for free.
4. Puts the numbers in order, joins the text, and prints the log that contains
   the flag: that is the log of the right sensor.

## Files
- `lab4.py` – my script
- `capture-5.pcap` – the capture given by the challenge
- `README.md` – this file
- 
## Result
The script prints the rebuilt log and then the flag:
`netsec{d099ad383654593d3334e593a0664915}` 
