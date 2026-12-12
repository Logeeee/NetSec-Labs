# Lab 1 – Part 1: TCP line-based server

## What I did
I wrote `lab1_1.py`, a small TCP server that listens on port 9001 and speaks the text protocol of the challenge. I used only the Python standard library (`socket` and `threading`), so there was nothing to install.

To get to the final code I followed the protocol rules one by one:
1. **Lines, not packets.** A command can arrive split in two TCP segments, or many commands can arrive together in one segment. So the server reads the bytes into a buffer and cuts a line only when it sees `\n`. The leftover bytes stay in the buffer for the next round.
2. **One answer per command, in order.** When a line is complete the server answers immediately with one line terminated by `\n`, so the order of the answers matches the order of the commands.
3. **Simple parsing.** The command is the text before the first space, the argument is everything after it. This gives PING -> PONG, ECHO -> the rest of the line (spaces included), and ERR for unknown commands.
4. **Key-value store.** A single global dictionary holds the pairs, so a value written by one connection is visible from another one. SET without a value and GET without a key answer ERR, and GET of a missing key answers NOT_FOUND. A lock protects the dictionary because many threads write in it.
5. **Many clients at once.** Every accepted connection runs in its own thread, and the loop on a connection stops only when the client closes it.

Before running the checker I tested the server locally with `netcat`, sending a few commands in one shot to check the answers, the errors and the framing.

## Files
- `lab1_1.py` – the server code
- `README.md` – this file

## Result
The server passed all the checks: basic commands, key-value store shared between connections, commands split or grouped in TCP segments, and multiple clients at the same time. The flag is:
`netsec{0n3_l1n3_4t_4_t1m3_aff411fc}`
