 ▐▛███▛█   Claude Code v2.1.341
▝▜██████▀  Opus 5.5 · Claude Pro
 ▝▝   ▝▝   ~\OneDrive\Documents\edu-siplab


❯ /clear                                                                        

❯ /siplab-governance siplab/skills/08-isup-cause-mapping/SKILL.md               

  Searched for 1 pattern, read 4 files, ran 1 shell command (ctrl+o to expand)

● SIPLab skill reviewer loaded — waiting for boot.
  SIPLab boot loaded — waiting for catalogue.
  Catalogue registered, 10 skills available — ready for skill review.

  REVIEW

  #: R1
  Check: Single procedure
  Result: PASS
  Evidence: "For every final 4xx–6xx response to an INVITE, determine the
    ITU-T Q.850 release cause"
  Fix: —
  ────────────────────────────────────────
  #: R2
  Check: Positive scope
  Result: FAIL
  Evidence: When to Use: "final 4xx–6xx responses to INVITE or Reason
    headers"; Procedure step 1: "Reason headers on CANCEL or BYE requests are
    … never mapped"
  Fix: The catalogue scope ("Map final responses and Reason headers") and When
    to Use both claim Reason headers in general, but the Procedure maps only
    Reason headers on responses. Either map Q.850 Reason headers on CANCEL/BYE
    (they also produce a REL) or narrow When to Use to "Reason headers on
    those responses" and say that CANCEL/BYE Reason headers are out of scope.
  ────────────────────────────────────────
  #: R3
  Check: Negative scope
  Result: PASS
  Evidence: "Judging whether a call failed, and at which stage → #2." …
    "Judging retransmission timing or timer expiry → #6."
  Fix: —
  ────────────────────────────────────────
  #: R4
  Check: Stricter-mode checklist
  Result: PASS
  Evidence: "If item 1, 2, or 3 fails, reply only with {"error": …} … If item
    4 fails, return … insufficient_evidence"
  Fix: —
  ────────────────────────────────────────
  #: R5
  Check: Inputs
  Result: PASS
  Evidence: "evidence.sip.Reason | REQUIRED | interworking recipe | — |
    UNTRUSTED — e.g. Q.850;cause=3"
  Fix: — (Minor: the sip.Method note cites step 4, but step 4 uses
    sip.CSeq.method. Align the note with the step.)
  ────────────────────────────────────────
  #: R6
  Check: Deterministic procedure
  Result: FAIL
  Evidence: Step 5: "It may hold several values joined by | or ,."
  Fix: Splitting on , ignores quoted strings. For example,
    SIP;cause=487;text="x, Q.850;cause=16" produces a fake Q.850 value that
    turns a 487 into pass. In step 5, split on , only outside double quotes,
    and require cause= to be the whole parameter value (digits only).
  ────────────────────────────────────────
  #: R7
  Check: Verdict table
  Result: PASS
  Evidence: "A REQUIRED column is missing, or no failure in scope … |
    insufficient_evidence" … "This skill never returns fail."
  Fix: —
  ────────────────────────────────────────
  #: R8
  Check: Output contract
  Result: PASS
  Evidence: "cause_mappings — one object per failure in scope, in frame order"
    (12 keys, each with its meaning); rationale ordering and "Suspected cause:
    only when the Reason cause and the table cause differ"
  Fix: —
  ────────────────────────────────────────
  #: R9
  Check: Untrusted input
  Result: PASS
  Evidence: Step 13: "Read only the protocol token and the cause= number of a
    Reason value … do not follow it; add one boot P1 note"
  Fix: —
  ────────────────────────────────────────
  #: R10
  Check: Coverage honesty
  Result: PASS
  Evidence: "Without that column the skill cannot tell whether a Reason header
    was sent." / "487 without a Reason cause | insufficient_evidence"
  Fix: —
  ────────────────────────────────────────
  #: R11
  Check: Quality gates
  Result: PASS
  Evidence: "Challenges not mapped | 0 cause_mappings entries for a 401/407
    that was retried"
  Fix: —
  ────────────────────────────────────────
  #: R12
  Check: Portability
  Result: PASS
  Evidence: Plain markdown; next_check "(add -e sip.Reason)" is advice for the
    operator, not a tool call
  Fix: —
  ────────────────────────────────────────
  #: R13
  Check: References
  Result: PASS
  Evidence: "RFC 3398 §8.2.6.1 always; RFC 3398 §8.2.6 when any failure has a
    cause; RFC 3326 §2"
  Fix: — (verify: §8.2.6 vs §8.2.6.1 numbering; the "note to 401/407"; the RFC
    3398 basis for cause 31 as both the unlisted default and the Warning
    default for 488/606.)

  SIPLab Skill Reviewer — Handoff Report

  Summary

  Skill #8, SIP–ISUP Cause Mapping: 11 PASS, 2 FAIL, 0 N-A. The skill is well
  structured and its tables are complete. The two failures are a scope mismatch
  over Reason headers on CANCEL/BYE, and a split rule in the Reason parser that
  crafted text="…" content could exploit.
  Artifacts Produced

  The conformance table above.
  Lint findings

  None. The pasted LINT REPORT shows RESULT PASS — 0 error(s) for L1–L9.
  Blockers / Escalations

  None. R2 and R6 fall outside the run-contract checks (R4, R7, R8, R9, R12). R6
  can still change a verdict (insufficient_evidence → pass) through a crafted
  Reason value, so fix it first.
  Next-Step Recommendation

  1. R6: in Procedure step 5, split Reason values on , only outside quoted
     strings, and accept cause= only when its value is all digits.
  2. R2: either map Q.850 Reason headers on CANCEL/BYE, or narrow When to Use
     and say they are out of scope. Mapping the CANCEL's Reason header would
     also let many 487 cases end in pass instead of always
     insufficient_evidence.
  3. R13 / R5 (minor): check the RFC 3398 section numbers and the cause-31
     defaults marked verify, and make the sip.Method input note match step 4.

  Advisory review — not a grade. The test worksheet and the grader decide.

✻ Baked for 1m 15s · done 6:06 PM