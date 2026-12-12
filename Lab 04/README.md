# Lab 4 – BLE Challenges

## Part 1: Challenge "GATT log"
### What I did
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

## Part 2: Challenge "Smart lock"
### What I did
For the second part, I had to reverse-engineer the lock's command frame. The lock expects an 11-byte frame (opcode, counter, challenge, and CRC-32) "encrypted" with a secret key. By analyzing the PCAP with Wireshark, I found out the encryption is just a simple 11-byte XOR pad.

I recovered the secret key from the very first connection in the capture:
1. I extracted the clear-text counter, the random challenge, and the status frame.
2. I XORed these known values with the encrypted command frame to get the 11-byte key.
3. I calculated the real CRC-32 to recover the remaining bytes of the key.

For the live part, I wrote a TCP server listening on port 9101. When the checker sends a new random challenge, my server builds a valid 11-byte frame on the spot. It uses a very high counter (to avoid replay errors), calculates the CRC-32, XORs everything with the recovered key, and sends it back to open the door.

## Files
- `lab4.py` – script for Part 1
- `lab4_2.py` – script for Part 2
- `capture-5.pcap` – the capture given by the challenge
- `README.md` – this file

## Result
The Part 1 script prints the rebuilt log and the first flag:
`netsec{d099ad383654593d3334e593a0664915}`

The Part 2 script successfully talks to the live checker, passes the validation, and opens the smart lock.
`netsec{cr32_1s_n0t_4_m4c_f9e081b9}`
