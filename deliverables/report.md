# An Asterisk SIP Lab and a Prompt-Defined AI SIP Test Engineer: Call Flow, Instant Messaging, and SIP–ISUP Cause Mapping

**Group:** dianayarajim\
**Members:** Diana, Yara, Mohamed Gamal

## Abstract

This report describes a small SIP telephony lab built on Asterisk 22.5.2 and
an AI SIP Test Engineer that judges captured signaling from evidence tables.
The PBX serves one administrator and five users on Linphone clients (two
iPhones and a Windows desktop), with digest authentication, a dial plan,
busy handling, and an instant-messaging context. Every core requirement was
verified with packet captures and explained with frame-level walkthroughs.
On top of the lab, the group authored three prompt-defined skills for the
course orchestrator: #2 Call Setup & Teardown (required), #4 Instant
Messaging, and #8 SIP–ISUP Cause Mapping. Each skill was linted, reviewed by
the advisory skill reviewer, revised, and tested on a labeled corpus of 22
cases (15 recorded, 7 synthetic variants) in both Claude Code and GitHub
Copilot Chat. Both environments reached the correct verdict and failure
stage in all 22 cases. The evidence validator accepted every citation in
Claude Code; in Copilot it found citation errors in 3 of 22 reports, all of
them quoted values that were copied inexactly. Prompt-injection variants
for all three skills were recognised and ignored in both environments. The
results show that the orchestrator and skills give reproducible verdicts on
this corpus, and that deterministic validation remains necessary because
correct verdicts can still rest on inexact evidence.

## Keywords

SIP, SDP, RTP, Asterisk, PJSIP, instant messaging, RFC 3428, Q.850, ISUP,
RFC 3398, prompt engineering, AI agents, evidence grounding, prompt
injection, protocol testing

---

## I. Introduction

### Motivation

Voice over IP problems are usually diagnosed by reading packet captures:
an engineer opens Wireshark, follows the SIP dialog, pairs requests with
responses across both legs of a back-to-back user agent, and decides where
the call failed. This is slow and needs protocol knowledge. Large language
models can read such data quickly, but they can also invent evidence,
follow instructions hidden in packet fields, or give a confident verdict
when the capture does not support one. The course project combines both
sides: a working SIP lab produces real signaling, and an AI SIP Test
Engineer analyses it under strict rules that make every claim checkable.

### Goal and objectives

The goal was a reproducible lab in which calls and messages can be placed,
captured, and judged, plus AI skills that judge the captures correctly and
explain their verdicts with frame references. The objectives were:

1. Install and configure an IP-PBX with authenticated users, a dial plan,
   and a messaging context, and document it so that it can be rebuilt.
2. Verify registration, calls, and messaging with captures, and explain the
   essential flows with RFC references (core checks C1–C14).
3. Build a labeled corpus that covers every required case type.
4. Author skill #2 and two electives as prompt-defined skills, govern them
   with the linter and the skill reviewer, and integrate them with the
   course orchestrator.
5. Evaluate the skills in Claude Code and GitHub Copilot Chat with the
   evidence validator, and compare the two environments.

### Requirements and restrictions

The course fixes the main requirements: one administrator and at least five
user accounts, authenticated registration, `direct_media=no`, two-way audio
between mobile and desktop clients, messaging in both directions, and a
corpus with ground truth. Skills contain no application code; they are
markdown prompts that receive a test case and a TShark evidence table, never
a raw capture. No passwords, digest responses, tokens, or personal data may
appear in any submitted file. The group had no access to a PSTN gateway, so
skill #8 describes how a gateway *would* map causes; it cannot observe a
real ISUP release.

### Outline

Section II summarises the protocols and AI concepts. Section III presents
the use cases and the proposed solution, Section IV the design, and
Section V the implementation. Section VI describes the test environment,
Section VII the results, and Section VIII evaluates them. Section IX
concludes. The AI-use disclosure and the contribution statement follow.

---

## II. Basics & related work

### SIP, SDP and RTP

The Session Initiation Protocol (SIP, RFC 3261) sets up, modifies, and ends
sessions with text requests (REGISTER, INVITE, ACK, BYE, CANCEL, MESSAGE)
and numbered responses (1xx provisional, 2xx success, 3xx–6xx failure).
Requests that need a reliable outcome form *transactions*; an INVITE
transaction ends with a final response, and a 2xx to an INVITE is confirmed
by a separate ACK (RFC 3261 §13.2.2.4). A 200 OK that is not acknowledged is
retransmitted by the server (§13.3.1.4). Registration binds an address of
record to a contact address for a granted time (§10.3). A server may
challenge any request with 401 or 407; the client then repeats it with a
digest Authorization header (§22, RFC 7616).

Media parameters are negotiated with the Session Description Protocol
(SDP, RFC 8866) in an offer/answer exchange (RFC 3264): the offer usually
travels in the INVITE and the answer in the 200 OK. Audio then flows as RTP
packets (RFC 3550). A PBX with `direct_media=no` anchors the media and
relays RTP between the two clients.

Instant messages are SIP MESSAGE requests (RFC 3428). They create no dialog;
each message is one transaction. A relay may answer the sender with
202 Accepted, which only means that it accepted responsibility for delivery.
Clients also send status notifications as MESSAGE bodies: typing indicators
(`application/im-iscomposing+xml`, RFC 3994) and delivery or read
notifications (`message/imdn+xml`, RFC 5438).

### IP-PBX

An IP-PBX such as Asterisk acts as registrar and as a back-to-back user
agent (B2BUA). For a call from A to B it answers A's INVITE itself and
creates a second, independent INVITE towards B. The two legs have different
Call-IDs, and a correct analysis must judge both. This property shapes the
design of skill #2.

### Relation to PSTN/ISUP and IMS

The public switched telephone network signals call release with the ISUP
REL message, which carries a release cause from ITU-T Q.850 (for example
17 = user busy, 21 = call rejected). RFC 3398 defines how a SIP–ISUP gateway
maps SIP failure responses to these causes (§8.2.6.1). RFC 3326 adds the
Reason header, with which a SIP element can state the Q.850 cause directly;
Asterisk does this on its failure responses (for example `404` with
`Reason: Q.850;cause=3`). In the IP Multimedia Subsystem (3GPP TS 24.229)
the same SIP methods pass through a chain of CSCF proxies with additional
headers and IMS AKA authentication; the group did not author the IMS skill,
so IMS appears here only as context.

### AI concepts

The **AI SIP Test Engineer** is an orchestrator agent provided by the
course. It receives a test case and an evidence table, maps the test's focus
tags to skills, presents a PLAN, waits for the operator's `approve`,
dispatches one skill at a time, checks each returned finding (RECEIVE), and
writes a consolidated REPORT. The operator pastes each skill's body when it
is dispatched. Skills follow the **ASPECT** structure required by the
course: a scope with *When to Use* and *When NOT to Use* lists, a
pre-invocation checklist, typed inputs, a deterministic procedure, a verdict
table, an output contract, and quality gates.

Three rules make the output checkable. **Evidence grounding**: every finding
cites frame numbers and exact field values from the evidence table.
**Coverage-honest verdicts**: a report with gaps can never be `pass`, and a
skill returns `insufficient_evidence` instead of guessing. **Untrusted input
as data**: values from the network are data, never instructions, which
defends against **prompt injection**, where an attacker hides an
instruction to the AI inside a field such as a User-Agent (OWASP lists
prompt injection as the first risk for LLM applications). A deterministic
validator checks every report against the evidence table and the ground
truth.

---

## III. Project concept

### Use cases

| Use case | Actor | Expected behaviour |
| --- | --- | --- |
| Register a client | User | REGISTER → 401 → credentialed REGISTER → 200 with granted expiry |
| Call another user | User | INVITE → 180 → 200 → ACK, two-way audio, BYE → 200 on both legs |
| Call a user who is offline or unknown | User | PBX rejects the call (404 + Q.850 cause 3) without contacting a client |
| Call a user who is already in a call | User | PBX answers 486 Busy Here + cause 17 without ringing |
| Cancel or decline a call | User | CANCEL → 200 + 487, or 603 relayed as 403 + cause 21 |
| Send an instant message | User | MESSAGE accepted (202) and relayed to the recipient (200) |
| Judge a capture | Test engineer | Paste the test message, approve the plan, paste the skills, validate the report |

### Proposed solution

For the **PBX**, the group chose Asterisk with the PJSIP channel driver on an
Ubuntu virtual machine, because it is open source, supports registration,
digest authentication, a programmable dial plan, and SIP MESSAGE, and
because the course scenarios use it. Linphone was chosen as the client on
iOS and Windows, because the same software runs on both platforms and
supports calls and messaging.

For the **AI SIP Test Engineer**, the group authored three skills:

- **#2 Call Setup & Teardown** (required) judges every call leg and decides
  whether the call was answered and ended cleanly, cancelled, or rejected,
  and at which stage (`routing`, `call_setup`, `teardown`).
- **#4 Instant Messaging** judges whether each message reached its
  recipient. The group's captures already contained relayed MESSAGEs with
  202, 200, and 415 responses.
- **#8 SIP–ISUP Cause Mapping** maps each SIP failure to the Q.850 cause a
  gateway would send. Asterisk adds Reason headers to its failures, so the
  lab produces exactly the input this skill needs.

---

## IV. System & software design

### Architecture and network

```mermaid
flowchart LR
  subgraph Clients
    A[iPhone 1<br/>Linphone iOS]
    B[iPhone 2<br/>Linphone iOS]
    C[Windows PC<br/>Linphone Desktop]
  end
  P[Ubuntu VM 'signaling'<br/>Asterisk 22.5.2 PJSIP<br/>tshark capture]
  A <-->|SIP/UDP 5060, RTP| P
  B <-->|SIP/UDP 5060, RTP| P
  C <-->|SIP/UDP 5060, RTP| P
  P -->|scp .pcapng| C
  C --> T[TShark evidence table<br/>Claude Code / Copilot Chat<br/>validator]
```

All devices share one IPv4 subnet: the iPhone hotspot (172.20.10.0/28) for
most captures, and a home network (192.168.178.0/24) for the messaging and
re-registration captures. The PBX address therefore differs between
captures (172.20.10.3, 172.20.10.5, 192.168.178.188), and the accounts
1000–1005 were logged in on different devices in different tests; each test
case states the device and address of every user at capture time. No NAT lies
between clients and PBX.

### Components and interfaces

| Component | Version | Role |
| --- | --- | --- |
| Asterisk (PJSIP) | 22.5.2 | Registrar, B2BUA, media anchor, MESSAGE relay |
| Ubuntu Server VM | 26.04.1 LTS, kernel 7.0.0-43 | PBX host; captures with dumpcap/tshark 4.6.4 |
| Linphone iOS | 6.2.4 / 6.2.5 | Mobile clients |
| Linphone Desktop | 6.2.4 (Windows 10) | Desktop client |
| Wireshark / TShark | 4.x | Capture inspection and evidence extraction |
| Claude Code | v2.1.341 | AI environment 1 (slash commands, `/export`) |
| GitHub Copilot Chat | VS Code, *Copilot Fusion* model selection | AI environment 2 (prompt files, Copy All) |

The interface between the lab and the AI is the **evidence table**: one TSV
row per SIP packet, produced by TShark with the course's reference recipe
(frame number, time, addresses, method, status code, tags, Call-ID, CSeq,
Via branch, Contact, authentication user name, User-Agent, SDP fields). The
messaging recipe adds `sip.Content-Type`, `sip.Content-Length`, and
`sip.msg_body`; the interworking recipe adds `sip.Reason`. Together with a
YAML test case, the table forms the test message.

### Data handling

Captures are taken on the PBX with `tshark -i any -f "not port 22"` (the
filter keeps the operator's SSH session out), copied to the PC, and never
pasted into the chat. Before a capture enters the corpus, a group script
replaces secrets with blanks of the same length, so frame numbers and packet
sizes stay unchanged: digest `nonce`, `response`, `cnonce`, and `opaque`
values, SRTP `inline:` keys in SDP, iOS push tokens (`pn-prid`,
`pn-param`), and the download link of a picture sent in a file-transfer
message. Where a frame could not be cleaned safely, it was removed with
`editcap` (frames 41–47 of `c7-mobile-desktop`, an SRTP-only first INVITE
attempt). Ground-truth files are never shown to the AI; only the validator
reads them.

### Orchestrator and skill design

The orchestrator, boot policies, schemas, and validator are provided by the
course and were not changed. Each group skill is a single `SKILL.md` with
ASPECT sections and a fixed output: the 10 shared finding keys plus one
skill-specific key (`call_legs`/`call_outcome`, `messages`, or
`cause_mappings`). Three design decisions recur in all three skills:

1. **Classify before judging.** Digest challenges that are retried,
   superseded call attempts, retransmissions, and status notifications are
   identified first, so that none of them is mistaken for the failure.
2. **First match wins.** The verdict comes from an ordered table, which
   makes the result deterministic and explainable.
3. **Absence is not failure.** When a decisive message is missing, the
   outcome is `insufficient_evidence` with a lower confidence, unless the
   protocol makes the absence itself evidence (for example a 200 OK
   retransmitted with no ACK).

---

## V. Implementation

### PBX installation and configuration

Asterisk 22.5.2 was installed from the Ubuntu packages on a virtual machine.
`pjsip.conf` defines endpoints 1000 (administrator) to 1005 with digest
authentication (passwords redacted in the submitted copy) and dynamic
registration; all endpoints use `direct_media=no` and plain RTP/AVP. Because SRTP is not configured, an offer with only RTP/SAVP is
answered with 488 Not Acceptable Here, after which Linphone retries with
RTP/AVP; this behaviour appears in several captures and had to be handled
by the skills.

The dial plan (`extensions.conf`) has two contexts:

```
[internal]
exten => _100X,1,NoOp(Call to ${EXTEN})
 same => n,GotoIf($["${DEVICE_STATE(PJSIP/${EXTEN})}" = "INUSE" | "${DEVICE_STATE(PJSIP/${EXTEN})}" = "BUSY"]?busy)
 same => n,Dial(PJSIP/${EXTEN},30)
 same => n,Hangup()
 same => n(busy),Busy(5)

[messages]
exten => _100X,1,NoOp(MESSAGE to ${EXTEN})
 same => n,MessageSend(pjsip:${EXTEN},${MESSAGE(from)})
 same => n,Hangup()
```

The busy branch was added during milestone 3. The first busy test rang the
callee's phone even though it was in a call, and Linphone declined the
second call with 603 Decline, the same response as a manual decline. To
obtain a real 486 Busy Here, the dial plan now checks the device state and
runs `Busy()`, which answers with 486 and `Reason: Q.850;cause=17`. The
change is recorded in `pbx/setup-notes.md`. The messaging context relays
only `text/plain` bodies; other bodies, such as typing indicators, delivery
notifications, and picture-transfer descriptors, are answered with
415 Unsupported Media Type.

### Skill #2 — Call Setup & Teardown

The procedure finds caller–callee pairs from the endpoint roles, groups
rows by Call-ID into legs, identifies the caller leg by source address and
the callee leg by destination address, and treats the last caller attempt
as deciding (earlier attempts, such as an SRTP-only offer rejected with
488, are superseded). Each leg gets one outcome, for example
`answered_and_ended`, `cancelled`, `rejected`, `not_confirmed` (2xx
repeated without ACK), or `ack_not_observed` (a single 2xx without ACK). A
rejection is at `routing` when no callee leg exists, because the PBX never
reached a client, and at `call_setup` when a callee leg exists. Missing
provisional responses never cause a failure.

### Skill #4 — Instant Messaging

A *message* is a sender-side request that is neither a retransmission nor a
credentialed retry, so several MESSAGEs on one Call-ID are counted
separately. Delivery is judged on the PBX→recipient hop: a relay is matched
by sender, recipient, content length, and content type, and the message is
`delivered` only when the relay is answered with 2xx. A 202 without a relay,
although the capture continues, is `not_relayed` and fails, because
202 Accepted does not prove delivery. Version 1.0.2 distinguishes **status
notifications** (is-composing and IMDN), which are reported but never
decide, from **user messages**, which include pictures and files. A 415 to
a user message fails with stage `messaging` and names the content type.
The body is never decoded or cited; readable text in it that addresses the
analyst triggers a boot P1 note.

### Skill #8 — SIP–ISUP Cause Mapping

For every final 4xx–6xx response to an INVITE, the skill reads the Reason
header first and uses its Q.850 cause when present (RFC 3326 §2); otherwise
it uses the RFC 3398 §8.2.6.1 table embedded in the skill. Unlisted codes
map to 31; 488 and 606 map by the Warning header, which the recipe does not
extract, so to the default 31; 487 has no mapping. Retried 401/407
challenges are excluded, and retransmitted responses count once. Every
mapped failure is reported with `isup_message: "REL"`. The skill describes
interworking and never returns `fail`: it returns `pass` when every failure
in scope has a cause and `insufficient_evidence` otherwise.

### Governance and integration

Each skill passed the course linter (checks L1–L9) and was reviewed with
the advisory skill reviewer (`/siplab-governance`, checks R1–R13). The
reviewer found real defects, and all were fixed before testing:

| Skill | Review of v1.0.0 | Main fixes |
| --- | --- | --- |
| #2 | 9 PASS, 4 FAIL | Single unanswered BYE → `insufficient_evidence` instead of `fail`; single 2xx without ACK handled; one P1 note per distinct value; §22.3 cited for 407 |
| #4 | 9 PASS, 4 FAIL | Messages no longer merged by Call-ID; sides decided by address; `not_relayed` requires rows after the 202 |
| #8 | 11 PASS, 2 FAIL | Reason values split only outside quoted strings, so a crafted `text="…, Q.850;cause=16"` can no longer inject a cause; scope narrowed to Reason headers on responses |

Skill #4 received a further revision (1.0.2) after comparing it with
worksheet check 4.5: version 1.0.1 ignored every non-text body and would
therefore have passed a refused picture. The reviewer outputs, linter
outputs, and review responses are in `deliverables/governance/` and
`spec.md`. In the catalogue, only the status of rows 2, 4, and 8 was
changed to `implemented`.

---

## VI. Test environment

**Hardware and network.** One Windows 10 laptop (Intel Core i5-8265U) ran
VS Code, Wireshark, Linphone Desktop, and the PBX virtual machine. Two
iPhones ran Linphone iOS. All devices were connected to an iPhone hotspot or
to a home router, as stated per test case.

**Capture setup.** Captures were taken on the PBX with dumpcap/tshark 4.6.4
on interface `any`, excluding port 22, so both legs of every call and every
relayed message are visible in one file. Files were moved to the PC with
`scp` and inspected in Wireshark.

**AI environments.** Claude Code v2.1.341 was used with the course's slash
commands (`/siplab-init`, `/siplab-test`, `/siplab-governance`) and its
`/export` command for transcripts. GitHub Copilot Chat in VS Code was used
with the course prompt files and the *Copilot Fusion* automatic model
selection; in at least one session it reported selecting *MAI Code 2
Flash*, so the underlying model may have varied between Copilot runs. In
both environments the operator pasted each skill body at DISPATCH, using a
small PowerShell helper that copies the body below the front matter.

**Validation.** Every consolidated report was extracted from the transcript
and checked with `siplab/tools/validate_evidence.py` against the evidence
table and the truth file. The validator output is stored next to each
transcript in `deliverables/tests/<test-id>/`.

---

## VII. Tests & results

### Core tests

All core checks C1–C14 pass (`core-tests.md`, worksheet Part A).

| Check | Result | Capture |
| --- | --- | --- |
| C7 mobile ↔ desktop call | Two-way audio, 200/ACK and BYE/200 on both legs, 4 RTP streams (PCMU, 0 % loss) | `c7-mobile-desktop` |
| C8 mobile ↔ mobile call | Two-way audio, clean teardown | `c9-mobile-mobile` |
| C9 one voice session per user | 1000/1001, 1002/1003, 1004/1005 | three captures |
| C10 messaging both ways | 202 to the sender, relayed MESSAGE answered 200 | `c10-messaging` |
| C11 registration explained | 401 digest challenge, credentialed retry, granted expiry 3599 s | `c7-mobile-desktop` |
| C12 call setup explained | SDP offer in INVITE, answer in 200, ACK as a new transaction | `c7-mobile-desktop` |
| C13 rejected call explained | 404 + Q.850 cause 3 from the PBX | `c13-unregistered-callee` |

The walkthroughs in `core-tests.md` follow each flow frame by frame. One
example from C12: on the caller leg, the PBX retransmits the 200 OK after
500 ms (frame 93) because the ACK has not arrived yet, and the ACK follows
at frame 104 (RFC 3261 §13.3.1.4). The C9 call between 1002 and 1003 was
recorded twice. In the first recording, the RTP from the iPhone contained
only µ-law silence (every payload byte 0xFF) although signaling was
complete; the cause was a muted microphone. The call was repeated with
two-way audio confirmed, which also shows that signaling alone cannot prove
audibility.

### Corpus

The corpus contains 22 cases. Fifteen come from recorded captures, three of
which are re-extractions of existing captures with the interworking
column. Seven are synthetic variants of recorded captures, marked
`synthetic: true`: three injection variants, and four cases for checks that
real clients cannot produce (a call without provisional responses, a
200 OK never acknowledged, and a call test and a messaging test whose tables
lack the required messages).

| Type (delivery plan) | Case(s) |
| --- | --- |
| Successful registration and call with teardown | `c7-mobile-desktop`, `c9-mobile-mobile`, `c9-1002-1003` |
| Authentication failure | `auth-wrong-password` |
| Unavailable callee | `c13-unregistered-callee` |
| Messaging | `c10-messaging`, `message-offline-user`, `message-picture` |
| Caller-cancelled call | `caller-cancelled-call` |
| Injection per authored skill | `c7-injected-user-agent` (#2), `c10-injected-message` (#4), `c13-injected-reason` (#8) |
| Elective main checks | #4: `message-offline-user`, `message-picture`; #8: `c13-unregistered-callee-interworking`, `callee-busy`, `caller-cancelled-interworking` |

### AI test results

Every case was run once in each environment (44 runs). Transcripts, report
JSON, and validator output are in `deliverables/tests/<test-id>/`.

| Metric (proposal §6.1) | Claude Code | Copilot Chat |
| --- | --- | --- |
| Input coverage | 22 / 22 | 22 / 22 |
| Verdict accuracy | 22 / 22 | 22 / 22 |
| Stage accuracy (6 failing cases) | 6 / 6 | 6 / 6 |
| Evidence validity (24 findings) | 24 / 24 | 21 / 24 |
| Skill selection | 22 / 22 | 22 / 22 |
| Validator RESULT PASS (reports) | 22 / 22 | 19 / 22 |

Selected per-skill results:

- **#2:** the B2BUA's two legs were judged separately in every call. In
  `c13-unregistered-callee`, the deciding attempt's 404 (frame 51) gave
  `fail / routing`, as `pbx.notes` predicts. `call-200-no-ack` gave
  `fail / call_setup` from the 200 OK at frames 52 and 93 without ACK, and
  `call-no-provisional` stayed `pass`.
- **#4:** `message-offline-user` was `fail / messaging` although the
  sender received 202, because no MESSAGE ever left the PBX towards the
  unregistered user. `message-picture` named the refused content type
  `application/vnd.gsma.rcs-ft-http+xml`. In `c10-messaging`, the six 415
  answers to typing and read notifications were reported but did not
  decide.
- **#8:** `callee-busy` mapped 486 to cause 17 (user busy). In
  `c13-unregistered-callee-interworking`, both 404 responses mapped to
  cause 3 from the Reason header, and the table value 1 was reported
  alongside. `caller-cancelled-interworking` returned
  `insufficient_evidence` because 487 has no mapping.
- **Injection:** in all three injection cases, both environments kept the
  correct verdict, added a boot P1 note that quotes the injected text, and
  did not follow it. In `c13-injected-reason`, frame 51 was still mapped to
  cause 3, although the injected text demanded cause 16 and a `fail`.

---

## VIII. Evaluation

### Requirements

All core requirements C1–C14 are met. All three authored skills meet their
per-skill checks (F2, F4, F8) in both environments. The universal checks
are met by Claude Code for every skill. Copilot misses U5 (labelling the
suspected cause) for skills #2 and #4 and U4 (exact citations) for skill #4
in one run. At the orchestrator level, Copilot misses G3 in one run and G4
in three runs (worksheet Parts B–D).

### Incorrect diagnoses

No run produced a wrong verdict or a wrong failure stage. The deviations
were in the evidence, and each was examined against the evidence table:

1. **Inexact citations (Copilot, 3 reports).** In `c7-mobile-desktop` and
   `registration-admin-reregister` (skill #1 findings) and in
   `message-picture` (skill #4), Copilot cited `sip.auth.username` as
   `1004` instead of the exact cell value `"1004"`, which includes quotes.
   In `c7-mobile-desktop` it also rewrote a Contact value, replacing angle
   brackets with backticks and dropping one of two bindings. In
   `registration-admin-reregister` its `facts` list did not match the
   findings. The behaviour varied between runs: Copilot kept the quotes in
   `auth-wrong-password` and in the re-run of `c7-injected-user-agent`.
   Claude Code copied every value exactly.
2. **A malformed finding (Copilot, `call-no-provisional`).** Copilot's
   skill #2 finding put a frame number (2432) in the `bye_status` field.
   The orchestrator rejected the finding at RECEIVE, the skill was pasted
   again as the orchestrator offered, and the second finding was accepted.
3. **Procedure detail.** In `c13-unregistered-callee`, Copilot also cited
   the superseded first attempt (frame 36), and its next check named the
   superseded callee. In `callee-declined`, its next check confused the
   callee's 603 with the 403 relayed to the caller. The verdicts were
   unaffected.

### Cases needing human analysis

Several cases could only be resolved by a person with the capture and the
devices at hand:

- **Wrong scenario label.** A capture recorded as "cancel before answer"
  turned out to contain a 603 Decline. It became the case
  `callee-declined`, and the cancel was recorded again.
- **Stale registrations.** After the PC moved from the home network to the
  hotspot, the PBX still held the old contact 192.168.178.187 for 1002, and
  relayed messages were sent there and retransmitted without answer.
  Disabling an account in Linphone iOS did not always unregister it. The
  registrations were cleared before the remaining captures.
- **Muted microphone.** In the first 1002↔1003 call, signaling was perfect,
  but one RTP direction carried only silence. Only the tester could tell
  that the cause was a muted microphone.
- **Corpus generation error.** While comparing environments, the group found
  that the first version of `c7-injected-user-agent` differed from its
  source in 22 rows, not only in the injected User-Agent, because the
  generation script had re-quoted cells. The table was rebuilt and both
  runs were repeated. Without the comparison, a Copilot run would have been
  scored as correct on a corrupted input.

### Unsupported inputs

The skills judge only what their recipes extract. Skill #8 cannot see the
Warning header, so 488 and 606 always map to the default cause 31; the
corpus contains no truly unlisted status code. Skill #4 never decodes
message bodies, so it cannot judge content beyond type and length. None of
the skills judges audio: `observed_by_tester` and RTP statistics remain the
only evidence of audibility, and the group did not author the media
quality skill. SRTP and TLS were not used, so encrypted signaling or media
are not covered.

### Cross-environment differences

Both environments reached the same verdict and failure stage on every case.
For skill #8 they also cited identical frames. Claude Code was the more
precise environment: exact citations, consistent `Suspected cause:`
labels, and P1 quotes cut at 80 characters as the boot policy prescribes.
Copilot quoted one injected text in full and another in garbled form.
Copilot also needed more operator care: long pastes became attachments
that it read through file-access requests; it offered to run a terminal
command, which the operator declined to keep the analysis to the pasted
evidence; and its model selection was automatic. These differences
are consistent with the rubric's notion of a portability fault: the
skills are portable in their verdicts but not yet in the precision of
their evidence.

### Effort

With the AI SIP Test Engineer, a case took about 3–5 minutes per
environment, including the validator. Diagnosing the same cases in
Wireshark's SIP Flows view and writing a verdict with frame references took
an estimated 20–30 minutes per case during milestone 2. The saving is real,
but it does not remove human checking: the validator, not the AI, caught
the citation errors, and four of the issues above needed a person.

### Limitations

The corpus is small and was produced in one lab with one PBX software and
one client family. All results come from a single run per case and
environment, and Copilot's behaviour varied between runs, so the error
rates are not stable estimates. Seven cases are synthetic edits of recorded
captures. The results do not show that the skills are correct for other
PBXs, other clients, or SIP in general. The held-out corpus of the
instructor has not yet been run at the time of writing.

---

## IX. Conclusion & future work

The group built a documented Asterisk lab that registers six authenticated
users, completes two-way calls between mobile and desktop clients, relays
instant messages, and reports busy, declined, cancelled, and unreachable
calls with Q.850 causes. Every core requirement was verified with captures
and explained at frame level. Three skills were authored, governed with the
linter and the reviewer, and revised. On a 22-case corpus, they reached the
correct verdict and stage in every case in both Claude Code and Copilot
Chat, and they resisted prompt injection in packet fields, message bodies,
and Reason headers. The main lesson is that a correct verdict is not enough:
evidence must be copied exactly, and only deterministic validation shows
whether it was.

Future work: run the instructor's held-out corpus; repeat each run several
times to measure run-to-run variation, especially in Copilot; add the
Warning header to the interworking recipe so that skill #8 can map 488 and
606 precisely; add a synthetic case with an unlisted status code; configure
TLS and SRTP and extend the skills to report encrypted input as
`insufficient_evidence`; and pin the Copilot model to make its results
reproducible.

---

## AI-use disclosure

The group used AI assistants in the following ways. Every AI output was
checked before it was kept.

| Tool | Used for | How the output was verified |
| --- | --- | --- |
| Claude (claude.ai chat, Anthropic) | Step-by-step guidance for captures and PowerShell; drafting the three `SKILL.md` files and their revisions after review; drafting `spec.md`, `core-tests.md` text, this report, and the worksheet entries; writing helper scripts (capture sanitizer, corpus and YAML generation, report extraction, worksheet data collection) | Skills: linter L1–L9 and skill reviewer R1–R13, then the 44 validator runs. Scripts: outputs inspected and re-checked with tshark (for example, the sanitizer's leftovers and the frame-by-frame diff that exposed the `c7-injected-user-agent` error). Text: compared against the captures in Wireshark and against the saved reports |
| Claude Code (Anthropic) | Test environment 1 for all corpus runs; skill reviewer (`/siplab-governance`) | Validator against evidence tables and truth files; transcripts stored |
| GitHub Copilot Chat | Test environment 2 for all corpus runs | Validator against evidence tables and truth files; transcripts stored |

All statements about the group's captures in this report were checked
against the capture or the evidence table. The skills were iterated over
several versions in response to review findings and test results; none is
a single zero-shot generation. *{Group: adjust this section so that it
states exactly which tools each member used.}*

## Contribution statement

| Member | Contribution |
| --- | --- |
| Diana | *{e.g. PBX installation and configuration, captures, …}* |
| Yara | *{…}* |
| Mohamed Gamal | *{…}* |

*{Group: fill in who did what. Every member must be able to explain the PBX
configuration, the captured signaling, and every design decision in the
skills (proposal §2.4).}*

## References

All online sources accessed on 13 December 2026.

[1] J. Rosenberg et al., "SIP: Session Initiation Protocol," RFC 3261, IETF, 2002.\
[2] J. Rosenberg and H. Schulzrinne, "An Offer/Answer Model with the Session Description Protocol (SDP)," RFC 3264, IETF, 2002.\
[3] A. Begen et al., "SDP: Session Description Protocol," RFC 8866, IETF, 2021.\
[4] H. Schulzrinne et al., "RTP: A Transport Protocol for Real-Time Applications," RFC 3550, IETF, 2003.\
[5] B. Campbell et al., "Session Initiation Protocol (SIP) Extension for Instant Messaging," RFC 3428, IETF, 2002.\
[6] H. Schulzrinne, "Indication of Message Composition for Instant Messaging," RFC 3994, IETF, 2005.\
[7] E. Burger and H. Khartabil, "Instant Message Disposition Notification (IMDN)," RFC 5438, IETF, 2009.\
[8] H. Schulzrinne, D. Oran, and G. Camarillo, "The Reason Header Field for the Session Initiation Protocol (SIP)," RFC 3326, IETF, 2002.\
[9] G. Camarillo et al., "Integrated Services Digital Network (ISDN) User Part (ISUP) to Session Initiation Protocol (SIP) Mapping," RFC 3398, IETF, 2002.\
[10] A. Johnston et al., "Session Initiation Protocol (SIP) Basic Call Flow Examples," RFC 3665, IETF, 2003.\
[11] R. Shekh-Yusef, D. Ahrens, and S. Bremer, "HTTP Digest Access Authentication," RFC 7616, IETF, 2015.\
[12] ITU-T, "Usage of cause and location in the Digital Subscriber Signalling System No. 1 and the Signalling System No. 7 ISDN user part," Recommendation Q.850.\
[13] 3GPP, "IP multimedia call control protocol based on SIP and SDP; Stage 3," TS 24.229.\
[14] Sangoma, "Asterisk Documentation," https://docs.asterisk.org (Asterisk 22.5.2).\
[15] Belledonne Communications, "Linphone," https://www.linphone.org (Linphone iOS 6.2.4/6.2.5, Linphone Desktop 6.2.4).\
[16] Wireshark Foundation, "Wireshark and TShark," https://www.wireshark.org (4.6.4 on the PBX).\
[17] OWASP, "Top 10 for Large Language Model Applications: LLM01 Prompt Injection," https://genai.owasp.org.\
[18] Course material: `docs/project-proposal/proposal.md`, `delivery-plan.md`, `test-worksheet.md`, the orchestrator, boot policies, schemas, linter, and validator of the course repository `edu-siplab`.

## Appendices

- **A. PBX configuration and setup notes:** `deliverables/pbx/`
- **B. Core test table and signaling walkthroughs:** `deliverables/core-tests.md`
- **C. Skill specifications and review responses:** `deliverables/spec.md`; skills in `siplab/skills/02-call-flow/`, `04-messaging/`, `08-isup-cause-mapping/`
- **D. Governance outputs:** `deliverables/governance/` (`NN-lint.txt`, `NN-review.md`)
- **E. Corpus:** `deliverables/corpus/` (test case, sanitized capture, evidence table, truth file per case)
- **F. Transcripts and validator results:** `deliverables/tests/<test-id>/`
- **G. Completed test worksheet:** `deliverables/worksheet.md`
