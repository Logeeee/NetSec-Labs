# Step 1: Analyzing the capture file

I opened the capture file in Wireshark to check what was inside before starting the attack. I applied the filter `eapol` to show only the WPA2 handshake packets. The result confirmed that the file contained several handshake attempts between the access point and the clients, which is exactly what I need to crack the password.

<img width="954" height="480" alt="Pasted image 20261120101623" src="https://github.com/user-attachments/assets/dd34b10d-1886-4e4b-97d1-17eb3f1777ad" />

# Step 2: Extracting the handshake

I needed to extract the WPA2 handshake from the capture file to crack the password later. I used `hcxpcapngtool` to convert the pcap into the hashcat format. I ran these commands in the terminal:

```bash
cd ~/Scrivania
hcxpcapngtool -o hash.hc22000 "capture-5(1).pcap"
```
The tool analyzed the file, ignored the useless packets, and found 4 valid handshakes. The most important line in the output was:

`EAPOL pairs written to 22000 hash file...: 4 (RC checked)`

This confirmed that 4 valid handshakes were successfully saved in the `hash.hc22000` file, ready for the cracking phase.

<img width="931" height="846" alt="Pasted image 20261120094354" src="https://github.com/user-attachments/assets/e39bebc0-fe57-45ab-a085-01e37ddcb449" />

# Step 3: Cracking the password

The challenge hint stated that the Wi-Fi password format was always "Acme" followed by six digits. Knowing this, I used Hashcat with a mask attack to test only this specific pattern, which is much faster than a standard dictionary attack.

I ran this command in the terminal:

```bash
hashcat -m 22000 -a 3 --force hash.hc22000 Acme?d?d?d?d?d?d
```

I used `-m 22000` to specify the WPA2 hash type, `-a 3` for the mask attack, and `--force` to bypass a minor GPU driver warning on my system.

Hashcat quickly tested the combinations and successfully recovered two valid passwords: `Acme170277` and `Acme457020`. The session aborted early because the GPU reached its temperature limit, but the credentials were already cracked.

<img width="563" height="592" alt="Schermata_20261120_115757" src="https://github.com/user-attachments/assets/518729cf-5bd8-4fb1-8b01-8a2cb33232bf" />

# Step 4: Configuring decryption in Wireshark

With the cracked passwords, I could now tell Wireshark how to decrypt the traffic. I opened the preferences and navigated to Protocols > IEEE 802.11, then enabled decryption and added the keys.

For WPA2 I used the `wpa-pwd` key type, which expects the passphrase followed by the network name separated by a colon, like `Acme170277:Acme-WiFi`. I added both passwords that Hashcat had recovered, so Wireshark could decrypt the handshakes coming from either client.

<img width="574" height="435" alt="Pasted image 20261120105632" src="https://github.com/user-attachments/assets/ac79893f-0c03-429d-aca7-0ee4dd561169" />


# Step 5: Finding the flag in the HTTP traffic

After configuring the keys, the previously encrypted traffic became readable. I applied the filter `http.request` to list all the HTTP requests exchanged inside the network.

<img width="979" height="228" alt="Pasted image 20261120110003" src="https://github.com/user-attachments/assets/20f9d7e5-96e3-4160-b916-d70331bf9029" />

I then followed the HTTP streams one by one, right-clicking on each request and selecting Follow > HTTP Stream, until I found the one containing the flag. The flag was sent by an employee to the intranet in plain text inside the request body.

**Flag recovered:** `netsec{07b881c90055562ab574a0441c36922a}`

<img width="811" height="739" alt="Pasted image 20261120105557" src="https://github.com/user-attachments/assets/b7048a41-9487-41e5-b509-3da58050832b" />

































