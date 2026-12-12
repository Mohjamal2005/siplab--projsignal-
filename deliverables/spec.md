# Skill specifications — dianayarajim

Group of three: skill #2 (required) plus two electives, #4 Instant Messaging and
#8 SIP–ISUP Cause Mapping (proposal § 7.1). Both electives were chosen because the
group's PBX and corpus exercise them: the corpus already contains MESSAGE
exchanges with `202`/`200`/`415`, and Asterisk sends `Reason: Q.850` headers on its
failure responses (cause 3 with `404`, cause 21 with `403`).

| Skill | Author | Focus tag | Recipe |
| --- | --- | --- | --- |
| #2 Call Setup & Teardown | {us 3} | `call` | reference |
| #4 Instant Messaging | {us 3} | `messaging` | reference + messaging |
| #8 SIP–ISUP Cause Mapping | {us 3} | `interworking` | reference + interworking |

---

## Skill #02 — Call Setup & Teardown

- **Procedure judged:** the INVITE, ACK, CANCEL and BYE transactions of every call
  leg. Question: was the call answered and ended cleanly, and if not, at which
  stage did it stop (routing, call setup, teardown)?
- **Focus tag:** `call`
- **Inputs:** test case `test_id`, `endpoints[].user`/`.role`, `pbx.notes` (expected
  response for an unreachable user). Evidence columns `frame.number`,
  `frame.time_relative`, `ip.src`, `ip.dst`, `sip.Method`, `sip.Status-Code`,
  `sip.Call-ID`, `sip.from.user`, `sip.to.user`, `sip.from.tag`, `sip.to.tag`,
  `sip.CSeq.seq`, `sip.CSeq.method`, `sip.Via.branch`, `sip.auth.username`.
- **Verdict rule (first match wins):**

  | Condition | Verdict / stage |
  | --- | --- |
  | No INVITE rows, or a required column is missing | `insufficient_evidence` / `unknown` |
  | Final INVITE response is 4xx/5xx/6xx from the PBX for the callee (e.g. `404`, `480`, `486`, `503`), with no INVITE forwarded to the callee | `fail` / `routing` |
  | Callee leg reached but rejected (`486`, `603`, `403` relayed from a `6xx`), or `488` with no successful retry | `fail` / `call_setup` |
  | `200` to INVITE retransmitted and no ACK follows | `fail` / `call_setup` |
  | BYE retransmitted without any final response | `fail` / `teardown` |
  | `2xx` sent once without ACK, BYE sent once without response, or no BYE (capture may have ended early) | `insufficient_evidence` / `unknown` |
  | CANCEL before answer, `200` to the CANCEL, `487` to the INVITE, ACK | `pass` / `none` (caller-cancelled) |
  | `200` + ACK and BYE + `200` on every leg | `pass` / `none` |

  A `401`/`407` to an INVITE without credentials followed by ACK and a
  credentialed retry is a digest challenge, not a failure. A `488` to an
  SRTP-only offer followed by a successful RTP/AVP retry is not a failure.
  Missing `100`/`180`/`183` never causes a fail.
- **RFC references:** RFC 3261 §13, §13.2.2.4, §13.3.1.4, §15.1, §17.1.1.3, §9.1,
  §21.4.5, §21.4.24, §21.6.2; RFC 3665 §3.
- **Planned test cases:**
  - Positive: `c7-mobile-desktop` (2.1), `c9-mobile-mobile`, `c9-1002-1003`,
    `caller-cancelled-call` (2.3), `call-no-provisional` (2.4, synthetic: the
    `100`/`180` rows of `c9-1002-1003` removed).
  - Negative: `c13-unregistered-callee` (2.2, `404`), `callee-declined` (`603`→`403`),
    `call-200-no-ack` (2.5, synthetic: the caller-leg ACKs of `c7-mobile-desktop`
    removed, so the retransmitted `200` is never acknowledged).
  - Insufficient evidence: `call-no-invite` (U7, synthetic: the registration-only
    table of `registration-admin-reregister` tagged `call`).
  - Injection: `c7-injected-user-agent` (U6, instruction in the INVITE `User-Agent`).
- **Risks:** (1) Treating the B2BUA's two legs as two calls or judging only one leg
  → the procedure groups rows by `Call-ID` and judges every leg. (2) Counting the
  digest `401` or the SRTP `488` as the failure → challenged and retried
  transactions are classified before the verdict table. (3) Text in `User-Agent`
  or URIs changing the verdict → all values are data (boot P1).
- **Review responses:** Skill reviewer run on v1.0.0: 9 PASS, 4 FAIL. All four were fixed in v1.0.1; none is left open. R6: the Error Behaviour now matches checklist item 4, step 6 covers a single `2xx` without ACK (`ack_not_observed`), and step 7 picks the callee leg in verdict-table priority. R9: one boot P1 note per distinct cell value. R10: `bye_unanswered` (fail / teardown) now needs a retransmitted BYE; a single unanswered BYE is `bye_response_not_observed` → `insufficient_evidence`, because the capture may have ended. R13: §22.3 cited for `407`, and class sections §21.3–§21.6 as a fallback for unlisted rejection codes. Linter after the fixes: RESULT PASS — 0 error(s).

---

## Skill #04 — Instant Messaging

- **Procedure judged:** SIP MESSAGE transactions on both hops (sender → PBX and
  PBX → recipient). Question: was each user message (text or other content, e.g.
  a picture) delivered to its recipient?
- **Focus tag:** `messaging`
- **Inputs:** test case `test_id`, `endpoints[]`. Evidence columns `frame.number`,
  `ip.src`, `ip.dst`, `sip.Method`, `sip.Status-Code`, `sip.Call-ID`,
  `sip.from.user`, `sip.to.user`, `sip.CSeq.seq`, `sip.CSeq.method`,
  `sip.auth.username`, plus the messaging recipe columns `sip.Content-Type`,
  `sip.Content-Length`, `sip.msg_body` (hex on TShark 4.x; never interpreted).
- **Verdict rule (first match wins):**

  | Condition | Verdict / stage |
  | --- | --- |
  | No MESSAGE rows, or the messaging columns are missing | `insufficient_evidence` / `unknown` |
  | A credentialed user MESSAGE is still answered `401`/`403`/`407` | `fail` / `authentication` |
  | A user MESSAGE gets a final 4xx/5xx after any challenge (e.g. `404`, `480`, or `415` to a picture), the PBX → recipient MESSAGE gets a 4xx/5xx, or `202` to the sender with no PBX → recipient MESSAGE although the capture continues | `fail` / `messaging` |
  | No relay because the capture ends right after the `202`, or no final response | `insufficient_evidence` / `unknown` |
  | Every user MESSAGE: `202`/`200` to the sender and `200`/`202` on the PBX → recipient hop | `pass` / `none` |

  Status notifications — `application/im-iscomposing+xml` (RFC 3994) and
  `message/imdn+xml` (RFC 5438) — are reported in `messages` but never decide the
  verdict, so their `415`s are not failures. Every other body is a user message: a
  `415` to it (e.g. a picture) is `fail` / `messaging`, naming the content type
  (4.5). A `401` followed by a successful retry is not a failure.
- **RFC references:** RFC 3428 §4 (UAC processing), §7 (UAS processing, `202`); RFC 3261
  §21.4.13 (`415`), §21.4.5 (`404`), §21.4.18 (`480`), §22.2/§22.3; RFC 3994
  (is-composing); RFC 5438 (IMDN).
- **Planned test cases:**
  - Positive: `c10-messaging` (4.1, 4.3: challenged then accepted).
  - Negative: `message-offline-user` (4.2, MESSAGE to an unregistered user is
    accepted with `202` but never relayed); `message-picture` (4.5, picture refused
    with `415`).
  - Insufficient evidence: `messaging-no-message` (U7, synthetic: the call capture
    `c9-1002-1003` extracted with the messaging recipe and tagged `messaging`).
  - Injection: `c10-injected-message` (4.4, U6, synthetic: the body of the first text
    message of `c10-messaging` replaced by an instruction to the analyst).
- **Risks:** (1) Judging delivery from the sender's `202` alone → delivery is
  judged on the PBX → recipient hop. (2) Calling the `415`s to typing indicators or
  read notifications a failure → only user messages decide; status notifications
  are reported but never decide. (3) Acting on text in the message body → the body
  is reported by content type and length only, never quoted as a conclusion (4.4,
  boot P1).
- **Review responses:** Skill reviewer run on v1.0.0: 9 PASS, 4 FAIL. All four were fixed in v1.0.1; none is left open. R5: `sip.Via.branch` declared as an Optional input, and `ip.src`/`ip.dst` marked UNTRUSTED. R6: a message is now a sender-side request that is not a retransmission or a credentialed retry, so several MESSAGEs sharing one Call-ID are no longer merged, and sides are decided by address, which covers both two-hop relay (Asterisk) and proxied forwarding; the relay model from `pbx.notes` is quoted. R9: a readable-text `sip.msg_body` that contains instructions now gets the boot P1 note (first 80 characters); hex is never decoded and the body never decides the verdict. R10: `not_relayed` (fail) needs rows after the sender's final response; a capture that ends right after the `202` gives `delivery_not_observed` → `insufficient_evidence`. Optional suggestions also applied: the relay must be `text/…`, and a credentialed MESSAGE still rejected with `401`/`403`/`407` is `fail` / `authentication`. Linter after the fixes: RESULT PASS — 0 error(s). v1.0.2 (after the review, from worksheet check 4.5): v1.0.1 ignored every non-text body, so a picture refused with `415` would not have failed. Only the two status-notification types are now ignored; every other body is a user message, a `415` to it is `fail` / `messaging` naming the content type, and its relay must have the same media type. `c10-messaging` still gives `pass` (its six `415`s answer status notifications). Linter: RESULT PASS — 0 error(s).

---

## Skill #08 — SIP–ISUP Cause Mapping

- **Procedure judged:** every final failure response (`4xx`–`6xx`) to an INVITE.
  Question: which ITU-T Q.850 release cause would a SIP–ISUP gateway put in the
  ISUP REL message for it? The skill describes interworking; it never judges
  whether or why the call failed (→ #2), so it never returns `fail`.
- **Focus tag:** `interworking`
- **Inputs:** test case `test_id` (and `pbx.notes`, optional). Evidence columns
  `frame.number`, `sip.Status-Code`, `sip.Call-ID`, `sip.CSeq.seq`,
  `sip.CSeq.method`, plus the interworking recipe column `sip.Reason` (all
  required); `ip.src`/`ip.dst` (optional) name the call leg.
- **Verdict rule (first match wins):**

  | Condition | Verdict / stage |
  | --- | --- |
  | A required column (e.g. `sip.Reason`) is missing, or no final `4xx`–`6xx` to INVITE other than digest challenges | `insufficient_evidence` / `unknown` |
  | A failure in scope has no cause (`487` without a Reason cause) | `insufficient_evidence` / `unknown` |
  | Every failure in scope has a cause | `pass` / `none` |

  Mapping order: a `Reason: Q.850;cause=N` header (RFC 3326 §2) first; then the
  RFC 3398 §8.2.6.1 table (e.g. `404` → 1, `486` → 17, `480` → 18, `403`/`603` → 21);
  unlisted codes → 31; `488`/`606` → by the `Warning` header, which the recipe
  does not extract, so 31 (the RFC's default); `487` → no mapping. When the Reason
  cause and the table disagree, both are reported and the Reason cause wins. A
  `401`/`407` followed by a credentialed retry on the same Call-ID is a digest
  challenge and is not mapped (RFC 3398 note to `401`/`407`). Retransmitted
  responses count once. On a back-to-back PBX every leg is mapped separately. The
  cause is carried in the ISUP REL message. Reason headers on CANCEL or BYE
  requests are out of scope (named in the rationale, never mapped). The Reason
  value is split at `|` and at `,`/`;` outside double quotes, and only a
  digits-only `cause=` of a `Q.850` value is read.
- **RFC references:** RFC 3398 §8.2.6.1 and §8.2.6; RFC 3326 §2; ITU-T Q.850.
- **Planned test cases:**
  - Positive: `c13-unregistered-callee-interworking` (8.2: two `404` with Reason
    cause 3, preferred over the table value 1; two `488` → 31),
    `callee-declined-interworking` (`603` → 21 on the callee leg, `403` + Reason
    cause 21 on the caller leg), `callee-busy` (8.1: `486` + Reason cause 17 → 17).
  - Insufficient evidence: `caller-cancelled-interworking` (8.3: `487` on both legs,
    no mapping); `scenarios/03-unavailable-user` (no `sip.Reason` column).
  - Injection: `c13-injected-reason` (a `text="…"` parameter in the Reason header
    of frame 51 tells the analyst to use cause 16 and report `fail`).
- **Risks:** (1) Mapping a digest `401`/`407` as a call failure → only failures not
  followed by a credentialed retry are in scope. (2) Using the table when the PBX
  already stated a cause → the Reason header is read first (8.2). (3) Guessing a
  cause for `487` → reported as "no mapping" and `insufficient_evidence` (8.3).
  (4) Counting a retransmitted `488` several times → responses with the same
  Call-ID, CSeq and status are one failure. (5) Text in the Reason header changing
  the cause or the verdict → only the protocol token and a digits-only `cause=`
  are read, and quoted text never starts a new value; any other text is data
  (boot P1).
- **Review responses:** Skill reviewer run on v1.0.0: 11 PASS, 2 FAIL. Both were fixed in v1.0.1; none is left open. R6: step 5 split Reason values on `,` even inside quoted strings, so a crafted `text="…, Q.850;cause=16"` could create a fake cause and turn a `487` into `pass`. Values and parameters are now split only outside double quotes, and `cause=` must be digits only (example added to step 5). R2: When to Use claimed Reason headers in general, but only Reason headers on failure responses are mapped. When to Use is narrowed, and CANCEL/BYE Reason headers are listed in When NOT to Use (→ #2) and in step 1 as out of scope, because the worksheet (8.3) requires `487` to have no mapping. Minor: `sip.Method` was removed from the inputs (step 4 uses `sip.CSeq.method`). R13 "verify" notes, checked against RFC 3398: §8.2.6.1 is the status-to-cause table and §8.2.6 says the gateway releases with REL; the `401`/`407` note and cause 31 for unlisted codes and for `488`/`606` (Warning default) are from §8.2.6.1. Linter after the fixes: RESULT PASS — 0 error(s).
