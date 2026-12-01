# Network Security Lab 2 - Task 1: Who is behind the NAT?

## Methodology

To identify the specific PC behind the NAT, I used the **SYN signature (p0f-style)** technique. Since all PCs in the office share the same public IP address (198.51.100.7), IP-based filtering is not enough. Instead, I analyzed the initial TCP SYN packet of the admin login connection. The initial TTL, window size, and MSS values depend on the operating system and act as a unique digital fingerprint. By extracting these values, I could isolate the target PC from the others.

## Implementation

### Step 1: Locate the admin login request

First, I used Wireshark to find the single `POST /admin/login` request in the capture by applying the following display filter:

```
http.request.method == "POST" && http.request.uri == "/admin/login"
```

This filter returned exactly one packet (frame 2616), confirming the login event. The HTTP request already carried one `X-Trace` piece (`3-4c99a5`), which served as my anchor.

![Step 1 - POST /admin/login with X-Trace header](https://github.com/user-attachments/assets/e2ec8833-91a5-489b-9f47-c50a2ef3f893)

### Step 2: Extract the SYN signature of the admin's PC

I inspected the initial SYN packet of the same TCP stream (stream 260) and extracted the three key values that form the PC's fingerprint:

- **Initial TTL:** 63
- **Window Size:** 64240
- **MSS:** 1420

These values are characteristic of the operating system and network configuration of that specific machine.

### Step 3: Isolate all connections from the same PC

Using the signature found above, I built a new display filter to find *every* connection initiated by the same PC throughout the 30-minute capture:

```
ip.ttl == 63 && tcp.window_size_value == 64240 && tcp.options.mss_val == 1420
```

This reduced the capture to a small set of SYN packets, all originating from the admin's PC (each with a different source port rewritten by the NAT).

![Step 3 - Filtered SYN packets from the admin's PC](https://github.com/user-attachments/assets/fbab1b63-cf1f-4e77-88bf-b07b36ce010a)

### Step 4: Extract and assemble the X-Trace pieces

For each of these connections, I used Wireshark's *Follow → TCP Stream* feature to inspect the HTTP requests. Each request carried an `X-Trace` header in the form `<n>-<6 hex digits>`, where `n` ranges from 1 to 8. Every PC sends its own set of pieces, so only the ones belonging to the admin's PC are relevant.

![Step 4 - Follow TCP Stream showing X-Trace header](https://github.com/user-attachments/assets/aebfe978-23ac-42b8-9914-d3a5039c7292)

I collected all 8 pieces, sorted them by their numeric index (from 1 to 8), and concatenated the hexadecimal parts to form a single 48-character token.

## Flag

```
netsec{f27fda8972074c99a50e0a12fbe9c86c7ec211ef18c3daf2}
```
