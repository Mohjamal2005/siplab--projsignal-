# Core tests (P2)

## Test table

| ID | Preconditions | Steps | Expected | Observed | Pass/Fail | Capture |
| --- | --- | --- | --- | --- | --- | --- |
| C7 | 1001 (Linphone iPhone, 172.20.10.5) and 1000 (Linphone Windows, 172.20.10.2) registered to Asterisk at 172.20.10.3; `direct_media=no`; capture running on the PBX | 1001 calls 1000, 1000 answers, ~30 s talk, 1001 hangs up, `pjsip show endpoints` | 200 + ACK and BYE/200 on both legs; RTP both ways; endpoints idle | Both parties heard each other; 200/ACK frames 50–52, 104; BYE/200 frames 6414–6420; 4 RTP streams (PCMU, 0 % loss); endpoints(screenshot ) | Pass | `c7-mobile-desktop` |
| C8 | 1005 (Linphone iPhone, 172.20.10.5) and 1004 (Linphone iPhone, 172.20.10.4) registered to Asterisk at 172.20.10.3; capture running on the PBX | 1005 calls 1004, 1004 answers, ~15 s talk, 1005 hangs up | 200 + ACK and BYE/200 on both legs; RTP both ways | Both parties heard each other; 200 frames 46, 48; ACKs 47, 72; BYE/200 frames 3031–3037; 4 RTP streams (PCMU, 0 % loss) | Pass | `c9-mobile-mobile` |
| C9 | All 6 users (1000–1005) configured | One call per user, see the C9 table below | Every user completes at least one voice session | All users have a completed call, see the C9 table below | Pass | `c7-mobile-desktop`, `c9-mobile-mobile`, `c9-1002-1003` |
| C10 | 1001 (Linphone iPhone, 192.168.178.175) and 1002 (Linphone Windows, 192.168.178.187) registered to Asterisk at 192.168.178.188; messaging context configured | 1001 sends "hey" to 1002, 1002 replies "hello" | MESSAGE accepted and relayed in both directions; text shown on the recipient | Both messages arrived. 1001→1002: MESSAGE 8, 202 9, relayed 10, 200 11. 1002→1001: MESSAGE 27, 202 28, relayed 29, 200 30 | Pass | `c10-messaging` |
| C11 | Capture running before 1002 registers | Start Linphone for 1002 | REGISTER → 401 → REGISTER with credentials → 200 with granted expiry | 401 (frame 4), 200 OK with expires=3599 (frame 6); see *Registration* below | Pass | `c7-mobile-desktop` |
| C12 | Same call as C7 | Same as C7 | INVITE with SDP offer, 200 with SDP answer, ACK, BYE/200 on both legs | Offer frame 44, answers frames 50 and 52, ACKs 51 and 104, BYE/200 6414–6420; see *Call setup and teardown* below | Pass | `c7-mobile-desktop` |
| C13 | 1001 registered (Linphone iPhone, 172.20.10.4); 1005 configured but not registered | 1001 calls 1005 | PBX rejects the INVITE; no client is contacted | iPhone ended the call; INVITE (frame 49) answered by the PBX with 404 Not Found + Reason Q.850 cause 3 (frame 51), ACKed (52) | Pass | `c13-unregistered-callee` |

### C9 — one voice session per configured user

| User | Device | Call partner | Capture | Audio confirmed |
| --- | --- | --- | --- | --- |
| 1000 | Linphone Windows | 1001 | `c7-mobile-desktop` | yes |
| 1001 | Linphone iPhone | 1000 | `c7-mobile-desktop` | yes |
| 1002 | Linphone Windows | 1003 | `c9-1002-1003` | yes |
| 1003 | Linphone iPhone | 1002 | `c9-1002-1003` | yes |
| 1004 | Linphone iPhone | 1005 | `c9-mobile-mobile` | yes |
| 1005 | Linphone iPhone | 1004 | `c9-mobile-mobile` | yes |

## Signaling walkthroughs

Registration and call setup use `corpus/c7-mobile-desktop.pcapng` (sanitized: the first call attempt, rejected with 488 and carrying an SRTP key in its SDP, was removed). PBX: Asterisk 22.5.2 at 172.20.10.3.

### Registration

User 1002 (Linphone iOS, 172.20.10.4).

| Frame | Direction | Message | Key fields |
| --- | --- | --- | --- |
| 3 | 1002 → PBX | REGISTER | Call-ID xxiJIzbMqj, CSeq 20, Expires 3600, no credentials |
| 4 | PBX → 1002 | 401 Unauthorized | WWW-Authenticate: Digest, realm "asterisk", algorithm MD5 |
| 5 | 1002 → PBX | REGISTER | same Call-ID, CSeq 21, Authorization (username 1002) |
| 6 | PBX → 1002 | 200 OK | Contact …;expires=3599, Expires 3600 |

- **3 → 4:** the REGISTER binds sip:1002@172.20.10.3 to the contact 172.20.10.4:57406 (RFC 3261 §10.2). The registrar answers with a digest challenge (RFC 3261 §22.2, §22.4; RFC 7616). The 401 is the expected first step, not a failure.
- **5:** the client retries with an Authorization header (username plus a digest computed from the password and nonce; the password is never sent). It keeps the same Call-ID and increments CSeq (RFC 3261 §10.2.4).
- **6:** the registrar accepts and returns the **granted expiry, 3599 s**, in the Contact expires parameter (RFC 3261 §10.3 step 8). The client must re-register before it expires.
- **De-registration, 6424–6427:** at the end, 1002 sends REGISTER with Expires 0, is challenged again (401), retries, and gets 200 OK with 0 bindings. That removes the binding (RFC 3261 §10.2.2) and is not a failure.

### Call setup and teardown

1001 (Linphone iOS, 172.20.10.5) calls 1000 (Linphone Windows, 172.20.10.2). Asterisk is a back-to-back user agent, so there are two legs with different Call-IDs.

| Frame | Leg | Message | Notes |
| --- | --- | --- | --- |
| 41 | A: 1001 → PBX | INVITE (CSeq 20) | **SDP offer:** c=172.20.10.5, audio 55564, RTP/AVP, opus, speex, PCMU (0), PCMA (8), … |
| 42 | A | 401 Unauthorized | INVITE is challenged too |
| 43 | A | ACK (CSeq 20) | ACK for a non-2xx response: same transaction (RFC 3261 §17.1.1.3) |
| 44 | A | INVITE (CSeq 21) | with Authorization, same offer |
| 45 | A | 100 Trying | |
| 46 | B: PBX → 1000 | INVITE (CSeq 988) | PBX's own offer: c=172.20.10.3, audio 15862, PCMU, PCMA |
| 47–48 | B | 100, 180 Ringing | 1000 rings |
| 49 | A | 180 Ringing | relayed to 1001 |
| 50 | B | 200 OK | **SDP answer** from 1000: audio 64554, PCMU, PCMA |
| 51 | B | ACK | |
| 52 | A | 200 OK | **SDP answer** to 1001: c=172.20.10.3, audio 10258, PCMU, PCMA |
| 93 | A | 200 OK (retransmission) | 500 ms later, ACK not yet received (T1, RFC 3261 §13.3.1.4) |
| 104 | A | ACK (CSeq 21) | ACK for a 2xx: a new transaction (RFC 3261 §13.2.2.4) |
| 6414 / 6416 | A | BYE / 200 OK | 1001 hangs up (RFC 3261 §15.1) |
| 6417 / 6420 | B | BYE / 200 OK | PBX ends leg B |

- **Offer/answer (RFC 3264 §5–6):** the offer is in the INVITE and the answer in the 200 OK. The common codec is **PCMU**, and every RTP stream uses PCMU. Because `direct_media=no`, both answers point the media at the PBX (172.20.10.3).
- **Media:** 4 RTP streams, 1001 ↔ PBX ↔ 1000, about 34 s each, 0 % loss, so audio flowed in both directions. The users confirmed they could hear each other.
- **Teardown:** each BYE got a 200 OK, so both dialogs ended cleanly.

### Messaging

Capture `c10-messaging` (home network: PBX 192.168.178.188, 1001 on Linphone iOS at .175, 1002 on Linphone Windows at .187). Asterisk relays each MESSAGE: it accepts the request from the sender and sends a new MESSAGE to the recipient's registered contact.

| Frame | Direction | Message | Key fields |
| --- | --- | --- | --- |
| 6 | 1001 → PBX | MESSAGE | Content-Type text/plain, body "hey", no credentials |
| 7 | PBX → 1001 | 401 Unauthorized | MESSAGE is challenged like REGISTER and INVITE |
| 8 | 1001 → PBX | MESSAGE | CSeq 21, with Authorization |
| 9 | PBX → 1001 | **202 Accepted** | PBX has taken the message for delivery |
| 10 | PBX → 1002 | MESSAGE | new request from the PBX to 192.168.178.187 |
| 11 | 1002 → PBX | **200 OK** | delivered to 1002 |
| 25–28 | 1002 → PBX | MESSAGE, 401, MESSAGE, **202** | reply "hello" |
| 29 | PBX → 1001 | MESSAGE | relayed to 192.168.178.175 |
| 30 | 1001 → PBX | **200 OK** | delivered to 1001 |

- **RFC 3428:** MESSAGE carries the text in its body and creates no dialog; each message is one transaction. 202 Accepted means the PBX accepted responsibility for delivery (RFC 3428 §7), and the recipient's 200 OK confirms delivery on the second hop.
- **Authentication:** the PBX challenges MESSAGE with 401 like any other request (RFC 3261 §22), so only registered users can send.
- **415 Unsupported Media Type (frames 5, 15, 19, 23, 34, 38):** Linphone also sends is-composing indicators (`application/im-iscomposing+xml`, RFC 3994) and delivery notifications (`message/imdn+xml`, RFC 5438). Asterisk relays text bodies only and rejects the rest with 415 (RFC 3261 §21.4.13). The text messages themselves were delivered, so messaging works; only the typing and read indicators are lost.

### Failed or rejected call

Capture `c13-unregistered-callee`: 1001 (172.20.10.4) calls 1005, which is configured on the PBX but has no registered contact.

| Frame | Direction | Message | Key fields |
| --- | --- | --- | --- |
| 46 | 1001 → PBX | INVITE | Call-ID lYG5eTA9Ws, CSeq 20, SDP offer (RTP/AVP) |
| 47 | PBX → 1001 | 401 Unauthorized | digest challenge |
| 48 | 1001 → PBX | ACK | ACK for the 401 (RFC 3261 §17.1.1.3) |
| 49 | 1001 → PBX | INVITE | CSeq 21, with credentials |
| 50 | PBX → 1001 | 100 Trying | |
| 51 | PBX → 1001 | **404 Not Found** | Reason: Q.850;cause=3, Server: Asterisk |
| 52 | 1001 → PBX | ACK | ACK for the 404, ends the transaction |

- **Who rejected it:** the PBX. Frame 51 carries `Server: Asterisk`, and no INVITE leaves the PBX towards any client. The PBX found no registered contact for 1005, so it could not route the call.
- **Response code:** 404 Not Found is a 4xx client-error class response: the request cannot be completed at the requested address (RFC 3261 §21.4.5). 404 is Asterisk's configured response for an endpoint that is unknown or not registered; other PBXs would answer 480 Temporarily Unavailable.
- **Cause:** `Reason: Q.850;cause=3` ("no route to destination", RFC 3326). The RFC 3398 §8.2.6.1 table maps 404 to cause 1 ("unallocated number"), but a Reason header states the cause directly and is preferred, so a PSTN gateway would release the call with an ISUP REL carrying cause 3.
- **Comparison:** a call to 1006, a number with no endpoint at all (frames 31–37), gets the same 404 with cause 3. This PBX answers an unregistered user and a non-existent number the same way.
- **Other rejection in the same capture (frames 39–45):** the iPhone's first INVITE offered only encrypted media (`RTP/SAVP`). Asterisk isn't configured for SRTP, so it answered **488 Not Acceptable Here** (RFC 3261 §21.4.26), and Linphone retried with plain RTP (frame 46). This is a media-negotiation rejection, not a routing one.
