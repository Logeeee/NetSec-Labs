# Lab 3: KEY Reinstallation

In this lab the goal was to find the password of an employee. The company uses a WPA2-Personal Wi-Fi network, but it is vulnerable to the KRACK attack (Key Reinstallation Attack). We were given a network capture file (`capture-5(1).pcap`) and the public expense form (`expense-form.txt`) that the employee uploaded to the intranet right before the attack.

## How the attack works

The KRACK attack forces the Wi-Fi client to reinstall the same encryption key. When this happens, the Packet Number (PN) is reset to a low value. In the CCMP protocol (which uses AES in counter mode), the keystream is generated using the key and the PN. If the PN is reused, the keystream is exactly the same.

So, if we have two frames encrypted with the same PN, we can use a simple XOR attack. If the first frame is the upload of the known file (C1 = P1 XOR K) and the second frame is the login with the password (C2 = P2 XOR K), doing C1 XOR C2 removes the keystream K. The result is P1 XOR P2. Since we already know P1 (the content of the expense form), we can easily find P2 (the login request with the password) by doing (C1 XOR C2) XOR P1.

## The solution

To solve the challenge, I wrote a Python script using the Scapy library. The script reads the pcap file and looks for all the data frames. It extracts the raw bytes, skips the RadioTap and Dot11 headers, and reads the PN from the CCMP header. 

Then, it groups all the frames by their PN. The script looks for a PN that is used more than one time (nonce reuse) and focuses on the larger frames, because they contain the actual HTTP data. Once it finds the right pair of frames, it does the XOR operation with the known plaintext file to decrypt the second frame and find the flag.

## The Python script

Here is the code I used to decrypt the traffic and get the flag:
<img width="937" height="510" alt="image" src="https://github.com/user-attachments/assets/1d36d316-ea99-4580-8b12-9677d2db9e69" />

## Result

When I run the script in the terminal, it successfully finds the reused PN, decrypts the login frame, and prints the final flag. 

<img width="332" height="61" alt="image" src="https://github.com/user-attachments/assets/2fd4fb7d-8704-4db8-8eec-bc8d4b825fdf" />


The final flag is **`netsec{07fe98579a43d845136a7995a309ce35}`**. 

This lab shows how dangerous it is when a Wi-Fi client does not reset the PN correctly after a key reinstallation. It allows an attacker to decrypt sensitive data like passwords using just a basic XOR operation.
