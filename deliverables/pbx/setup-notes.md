# Setup notes

## Steps
1. VirtualBox: Linux (Ubuntu 64-bit) VM, 30 GB disk, network adapter 1 = Bridged Adapter on the Wi-Fi card.
2. Boot the Ubuntu Server 26.04.1 ISO. Guided storage (entire disk, LVM, no encryption). Tick "Install OpenSSH server". Reboot and remove the ISO.
3. `sudo apt update && sudo apt upgrade -y`
4. `sudo apt install -y asterisk tshark` (answer Yes to non-superuser capture), then `sudo usermod -aG wireshark <vm-user>`.
5. Back up the defaults, then replace `/etc/asterisk/pjsip.conf` and `/etc/asterisk/extensions.conf` with the files in this folder and add one password per account.
6. Reload: `sudo asterisk -rx "module reload res_pjsip.so"` and `sudo asterisk -rx "dialplan reload"`.
7. Check: `pjsip show endpoints` lists 6 objects (1000 to 1005).
8. Clients: in Linphone choose "Third-party SIP account", enter username, password, domain 192.168.178.188, transport UDP.
9. Capture: `sudo tshark -i enp0s3 -f "udp port 5060" -w /tmp/<name>.pcapng`, then log a client out and in.

## Configuration decisions
- Cleartext SIP over UDP 5060, so the corpus can be analyzed. No TLS or SRTP.
- Accounts come from three templates (endpoint, auth, AOR). Max 2 contacts per account.
- Codecs ulaw and alaw. `direct_media=no`, so the PBX stays in the media path.
- `[internal]` context, pattern `_100X`, rings the registered device for 30 s.
- `message_context=messages`; the `[messages]` context forwards MESSAGE requests with `MessageSend`.
- No qualify, so `pjsip show contacts` shows `NonQual`.
- `ufw` inactive (isolated lab network).

## Accounts
| Account | Role | Device |
|---|---|---|
| 1000 | Administrator (SIP account) | Laptop |
| 1001 | User | Phone |
| 1002, 1003 to 1005 | Users | Configured, not in use |


The server itself is administered through the OS account with sudo.

## Observed registration (RFC 3261 §10, §22)
REGISTER, 401 Unauthorized, REGISTER with credentials, 200 OK. De-registration is a REGISTER with Expires 0 and `200 OK (0 bindings)`. Linphone's PUBLISH (presence) gets 401 and then 489 Bad Event, because presence is not configured.

## Change for MS3 (12 Dec 2026): busy handling

The `[internal]` dial plan now checks the device state of the called endpoint
before dialing. If it is already in a call (`INUSE` or `BUSY`), the PBX runs
`Busy()` and answers the caller with **486 Busy Here** and
`Reason: Q.850;cause=17`, without ringing the callee. Before this change, the
second call rang the busy phone, and Linphone declined it with 603. Applied with
`asterisk -rx "dialplan reload"`; used by the test case `callee-busy`.

