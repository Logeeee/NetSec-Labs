# Network Security Lab 2 - Task 2: Which app is calling home?

## Methodology

To identify the malware application calling home, I used **JA4 TLS fingerprinting**. Since the infected PC also generates legitimate HTTPS traffic using its own browser, filtering by IP address is not enough. Instead, I analyzed the TLS `ClientHello` packet directed to the known C2 domain (`syncbridge.example`) to extract its unique JA4 fingerprint. This fingerprint identifies the specific application that generated the connection, allowing me to distinguish the malware from normal web browsing.

## Implementation

### Step 1: Locate the C2 connection and extract the JA4 fingerprint

First, I used `tshark` to find the single connection to the known command-and-control domain by filtering on the Server Name Indication (SNI):

```bash
tshark -r "capture-5.pcap" -Y "tls.handshake.extensions_server_name contains syncbridge" -T fields -e tls.handshake.extensions_server_name -e tls.handshake.ja4
```
<img width="936" height="76" alt="Schermata_20261201_182714" src="https://github.com/user-attachments/assets/17ba7824-8fb3-4ab1-85b3-23cbf6530e8a" />


This returned the initial malware connection and its unique JA4 fingerprint: `t13d1516h2_8daaf6152771_9829734ff3cf`.

### Step 2: Isolate all connections made by the malware

Using the JA4 fingerprint as a filter, I scanned the entire capture to find every connection initiated by the same malware application, regardless of the destination domain:

```bash
tshark -r "capture-5.pcap" -Y 'tls.handshake.ja4 == "t13d1516h2_8daaf6152771_9829734ff3cf"' -T fields -e tls.handshake.extensions_server_name
```
<img width="939" height="203" alt="Schermata_20261201_190321" src="https://github.com/user-attachments/assets/cf823f14-7007-4e7e-af0f-a1c33caf3fcd" />


This revealed exactly 8 connections made by the malware, including the C2 domain and several randomly generated domains (DGA).

### Step 3: Extract the SNI labels and build the flag

For each of the 8 connections, I extracted the SNI label. The task required taking the first label (the 6 hex digits before the first dot) of each SNI, in capture order, and joining them into a single 48-character token.

The extracted labels in order were:
1. `ecb491`
2. `695c97`
3. `148205`
4. `ba5d1c`
5. `ae38f6`
6. `4e3bdf`
7. `9d39c8`
8. `3b65a7`

## Flag

```text
netsec{ecb491695c97148205ba5d1cae38f64e3bdf9d39c83b65a7}
```
