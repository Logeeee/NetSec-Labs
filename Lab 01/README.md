# Lab 1 – TCP and HTTP servers

## Part 1: TCP line-based server
### What I did
I wrote `lab1_1.py`, a small TCP server that listens on port 9001 and speaks the text protocol of the challenge. I used only the Python standard library (`socket` and `threading`), so there was nothing to install.

To get to the final code I followed the protocol rules one by one:
1. **Lines, not packets.** A command can arrive split in two TCP segments, or many commands can arrive together in one segment. So the server reads the bytes into a buffer and cuts a line only when it sees `\n`. The leftover bytes stay in the buffer for the next round.
2. **One answer per command, in order.** When a line is complete the server answers immediately with one line terminated by `\n`, so the order of the answers matches the order of the commands.
3. **Simple parsing.** The command is the text before the first space, the argument is everything after it. This gives PING -> PONG, ECHO -> the rest of the line (spaces included), and ERR for unknown commands.
4. **Key-value store.** A single global dictionary holds the pairs, so a value written by one connection is visible from another one. SET without a value and GET without a key answer ERR, and GET of a missing key answers NOT_FOUND.
5. **Many clients at once.** Every accepted connection runs in its own thread, and the loop on a connection stops only when the client closes it.

Before running the checker I tested the server locally with `netcat`, sending a few commands in one shot to check the answers, the errors and the framing.

## Part 2: HTTP mini API
### What I did
I wrote `lab1_2.py`, a small HTTP server that listens on port 8080. Again I used only the Python standard library (`http.server`, `json` and `urllib.parse`), so there was nothing to install.

The server implements the three parts of the API:
1. **Routing.** `GET /` answers 200, and any unknown path answers 404.
2. **JSON echo.** `GET /echo?msg=<text>` answers 200 with `Content-Type: application/json` and body `{"msg": "<text>"}`, where `<text>` is the URL-decoded value of the parameter.
3. **REST resource /notes.** `POST /notes` reads a JSON body with a `text` field, saves the note and answers 201 with its new integer id. `GET /notes/<id>` returns the note as JSON, and `DELETE /notes/<id>` removes it and answers 204.

The error cases follow the rules of the challenge: a missing note or a non-numeric id answers 404, an unsupported method on /notes (for example PUT) answers 405, a malformed JSON body or a missing/non-string `text` answers 400, and a Content-Type different from `application/json` answers 415. Every JSON answer is sent with the correct Content-Type.

To keep the server simple and safe I used `ThreadingHTTPServer` (one thread per client), a global dictionary for the notes, and I always send the Content-Length header so keep-alive connections work correctly. Before the checker I tested every case locally with `curl`.

## Part 3: HTTPS, session and mTLS
### What I did
I wrote `lab1_3.py`. First I created a self-signed server certificate with OpenSSL, valid for one year and with `server.netsec.lab` in the Subject Alternative Names, because the checker connects using that name.

The script runs two HTTPS servers that share the same certificate:
1. **Port 8443, normal TLS.** `GET /` answers 200. `POST /login` with the JSON body `{"user": "<name>", "password": "netsec"}` answers 200 and sets a session cookie with the `Secure` and `HttpOnly` attributes; a wrong password answers 401 without setting any cookie. `GET /me` with the cookie answers 200 and `{"user": "<name>"}`, while without a valid cookie it answers 401.
2. **Port 8444, mutual TLS.** The TLS context loads the course CA (`ca.crt`) and sets `CERT_REQUIRED`, so a client without a certificate or with a certificate from another CA is rejected during the handshake. `GET /whoami` answers 200 with the Common Name (CN) of the client certificate as plain text.

The sessions are kept in a global dictionary that maps the cookie token to the user name, and both servers use threads, so many clients can connect at the same time.

## Part 4: HTTP/3 over QUIC
### What I did
I wrote `lab 1_4.py`. QUIC is too complex to implement by hand, so I used Hypercorn with the aioquic library: Hypercorn already speaks HTTP/1.1 and HTTP/2 over TCP and HTTP/3 over QUIC/UDP, and my file only contains the small application logic (an ASGI app).

The app does three things:
1. **Routes.** `GET /` answers 200, `GET /proto` answers with the protocol used by the request, and `POST /hash` answers 200 with the SHA-256 of the received body in hexadecimal.
2. **Protocol detection.** `/proto` reads the protocol version from the request scope: "3" means HTTP/3 over QUIC, "2" means HTTP/2 over TCP, anything else means HTTP/1.1 over TCP.
3. **Alt-Svc.** Every response carries the header `Alt-Svc: h3=":4433"`, so a client connected over TCP can discover the HTTP/3 server.

The server runs on port 4433 twice: once over TCP (TLS) and once over UDP (QUIC), reusing the self-signed certificate of Part 3, which already has the right Subject Alternative Name and is still valid. I also opened port 4433 for both TCP and UDP in the firewall. For the concurrent streams, aioquic and asyncio handle the parallel requests on the same QUIC connection, and the app reads the body in chunks until it is complete, so bodies up to 256 KB work fine.

## Files
- `lab1_1.py` – the TCP server of Part 1
- `lab1_2.py` – the HTTP server of Part 2
- `lab1_3.py` – the HTTPS and mTLS server of Part 3
- `lab 1_4.py` – the HTTP/3 (QUIC) server of Part 4
- `server.crt`, `server.key` – the self-signed certificate generated with OpenSSL
- `ca.crt` – the course CA given by the challenge
- `README.md` – this file

## Result
The Part 1 server passed all the checks: basic commands, key-value store shared between connections, commands split or grouped in TCP segments, and multiple clients at the same time. The flag is:
`netsec{0n3_l1n3_4t_4_t1m3_aff411fc}`

The Part 2 server passed all the checks: routing, JSON echo, and the REST resource with all the error codes (404, 405, 400, 415). The flag is:
`netsec{1m_4_t34p0t_418_af3675f1}`

The Part 3 server passed all the checks: TLS with the correct SAN, session cookie with Secure and HttpOnly, and client certificate validation on the mTLS port. The flag is:
`netsec{mTLS_wh0_4r3_y0u_ae375470}`

The Part 4 server passed all the checks: HTTP/3 responses over QUIC, Alt-Svc and protocol negotiation over TCP, and concurrent streams with the body hash. The flag is:
`netsec{UDP_bu7_w1th_f33l1ng5_d2579dc7}`# Lab 1 – TCP and HTTP servers

## Part 1: TCP line-based server
### What I did
I wrote `lab1_1.py`, a small TCP server that listens on port 9001 and speaks the text protocol of the challenge. I used only the Python standard library (`socket` and `threading`), so there was nothing to install.

To get to the final code I followed the protocol rules one by one:
1. **Lines, not packets.** A command can arrive split in two TCP segments, or many commands can arrive together in one segment. So the server reads the bytes into a buffer and cuts a line only when it sees `\n`. The leftover bytes stay in the buffer for the next round.
2. **One answer per command, in order.** When a line is complete the server answers immediately with one line terminated by `\n`, so the order of the answers matches the order of the commands.
3. **Simple parsing.** The command is the text before the first space, the argument is everything after it. This gives PING -> PONG, ECHO -> the rest of the line (spaces included), and ERR for unknown commands.
4. **Key-value store.** A single global dictionary holds the pairs, so a value written by one connection is visible from another one. SET without a value and GET without a key answer ERR, and GET of a missing key answers NOT_FOUND.
5. **Many clients at once.** Every accepted connection runs in its own thread, and the loop on a connection stops only when the client closes it.

Before running the checker I tested the server locally with `netcat`, sending a few commands in one shot to check the answers, the errors and the framing.

## Part 2: HTTP mini API
### What I did
I wrote `lab1_2.py`, a small HTTP server that listens on port 8080. Again I used only the Python standard library (`http.server`, `json` and `urllib.parse`), so there was nothing to install.

The server implements the three parts of the API:
1. **Routing.** `GET /` answers 200, and any unknown path answers 404.
2. **JSON echo.** `GET /echo?msg=<text>` answers 200 with `Content-Type: application/json` and body `{"msg": "<text>"}`, where `<text>` is the URL-decoded value of the parameter.
3. **REST resource /notes.** `POST /notes` reads a JSON body with a `text` field, saves the note and answers 201 with its new integer id. `GET /notes/<id>` returns the note as JSON, and `DELETE /notes/<id>` removes it and answers 204.

The error cases follow the rules of the challenge: a missing note or a non-numeric id answers 404, an unsupported method on /notes (for example PUT) answers 405, a malformed JSON body or a missing/non-string `text` answers 400, and a Content-Type different from `application/json` answers 415. Every JSON answer is sent with the correct Content-Type.

To keep the server simple and safe I used `ThreadingHTTPServer` (one thread per client), a global dictionary for the notes, and I always send the Content-Length header so keep-alive connections work correctly. Before the checker I tested every case locally with `curl`.

## Part 3: HTTPS, session and mTLS
### What I did
I wrote `lab1_3.py`. First I created a self-signed server certificate with OpenSSL, valid for one year and with `server.netsec.lab` in the Subject Alternative Names, because the checker connects using that name.

The script runs two HTTPS servers that share the same certificate:
1. **Port 8443, normal TLS.** `GET /` answers 200. `POST /login` with the JSON body `{"user": "<name>", "password": "netsec"}` answers 200 and sets a session cookie with the `Secure` and `HttpOnly` attributes; a wrong password answers 401 without setting any cookie. `GET /me` with the cookie answers 200 and `{"user": "<name>"}`, while without a valid cookie it answers 401.
2. **Port 8444, mutual TLS.** The TLS context loads the course CA (`ca.crt`) and sets `CERT_REQUIRED`, so a client without a certificate or with a certificate from another CA is rejected during the handshake. `GET /whoami` answers 200 with the Common Name (CN) of the client certificate as plain text.

The sessions are kept in a global dictionary that maps the cookie token to the user name, and both servers use threads, so many clients can connect at the same time.

## Files
- `lab1_1.py` – the TCP server of Part 1
- `lab1_2.py` – the HTTP server of Part 2
- `lab1_3.py` – the HTTPS and mTLS server of Part 3
- `server.crt`, `server.key` – the self-signed certificate generated with OpenSSL
- `ca.crt` – the course CA given by the challenge
- `README.md` – this file

## Result
The Part 1 server passed all the checks: basic commands, key-value store shared between connections, commands split or grouped in TCP segments, and multiple clients at the same time. The flag is:
`netsec{0n3_l1n3_4t_4_t1m3_aff411fc}`

The Part 2 server passed all the checks: routing, JSON echo, and the REST resource with all the error codes (404, 405, 400, 415). The flag is:
`netsec{1m_4_t34p0t_418_af3675f1}`

The Part 3 server passed all the checks: TLS with the correct SAN, session cookie with Secure and HttpOnly, and client certificate validation on the mTLS port. The flag is:
`netsec{mTLS_wh0_4r3_y0u_ae375470}`
