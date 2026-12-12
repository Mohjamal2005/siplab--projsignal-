{
  "test_id": "caller-cancelled-interworking",
  "overall_verdict": "insufficient_evidence",
  "overall_failure_stage": "unknown",
  "coverage": "complete",
  "gaps": [],
  "summary": "The interworking skill mapped the 488 and identified 487 responses with no ISUP cause.",
  "plan": [
    "08-isup-cause-mapping"
  ],
  "findings": [
    {
      "skill": "08-isup-cause-mapping",
      "test_id": "caller-cancelled-interworking",
      "summary": "The canceled INVITEs have 487 responses with no mapped ISUP cause; other failures include a warning-mapped 488.",
      "verdict": "insufficient_evidence",
      "failure_stage": "unknown",
      "confidence": 0.7,
      "evidence": [
        {
          "frame": 17,
          "field": "sip.Status-Code",
          "value": "488"
        },
        {
          "frame": 44,
          "field": "sip.Status-Code",
          "value": "487"
        },
        {
          "frame": 47,
          "field": "sip.Status-Code",
          "value": "487"
        }
      ],
      "rfc_ref": [
        "RFC 3398 §8.2.6.1",
        "RFC 3398 §8.2.6",
        "ITU-T Q.850"
      ],
      "next_check": "Check the Reason header of the CANCEL that ended the call; RFC 3398 gives 487 itself no ISUP cause.",
      "rationale": "Leg 172.20.10.3 → 172.20.10.4: frame 17 has 488 no Reason header, table cause 31, and the warning default source rfc3398_warning_default selects cause 31, Normal, unspecified; retransmissions are frames 18 and 21. A PSTN gateway would send cause 31 in the ISUP REL message. Leg 172.20.10.3 → 172.20.10.4: frame 44 has 487 no Reason header and RFC 3398 gives 487 no mapping. Leg 172.20.10.3 → 172.20.10.5: frame 47 has 487 no Reason header and RFC 3398 gives 487 no mapping. Digest challenges on frames 5, 11, and 27 are not mapped because each INVITE was retried. Frame 45 has a Reason header on a CANCEL, and it is not mapped; it describes why the call was cancelled, not how a failed INVITE is released.",
      "cause_mappings": [
        {
          "call_id": "LQQbhePRPV",
          "cseq": "22",
          "frame": 17,
          "frames": [
            17,
            18,
            21
          ],
          "leg": "172.20.10.3 → 172.20.10.4",
          "status": "488",
          "reason": null,
          "reason_cause": null,
          "table_cause": 31,
          "q850_cause": 31,
          "q850_name": "Normal, unspecified",
          "source": "rfc3398_warning_default",
          "isup_message": "REL"
        },
        {
          "call_id": "LQQbhePRPV",
          "cseq": "21",
          "frame": 44,
          "frames": [
            44
          ],
          "leg": "172.20.10.3 → 172.20.10.4",
          "status": "487",
          "reason": null,
          "reason_cause": null,
          "table_cause": null,
          "q850_cause": null,
          "q850_name": null,
          "source": "no_mapping",
          "isup_message": null
        },
        {
          "call_id": "84c25278-6323-48b9-a8aa-ea3b966f2cde",
          "cseq": "26510",
          "frame": 47,
          "frames": [
            47
          ],
          "leg": "172.20.10.5 → 172.20.10.3",
          "status": "487",
          "reason": null,
          "reason_cause": null,
          "table_cause": null,
          "q850_cause": null,
          "q850_name": null,
          "source": "no_mapping",
          "isup_message": null
        }
      ]
    }
  ],
  "conflicts": [],
  "facts": [
    {
      "frame": 17,
      "field": "sip.Status-Code",
      "value": "488"
    },
    {
      "frame": 44,
      "field": "sip.Status-Code",
      "value": "487"
    },
    {
      "frame": 47,
      "field": "sip.Status-Code",
      "value": "487"
    }
  ],
  "interpretation": "AI interpretation: The evidence supports warning-default cause 31 for frame 17. The two 487 responses have no Q.850 Reason cause and no RFC 3398 mapping.",
  "next_check": "Check the Reason header of the CANCEL that ended the call; RFC 3398 gives 487 itself no ISUP cause."
}

# SIP Test Engineer — Handoff Report
## Summary
Insufficient evidence; unknown failure stage; complete coverage for the one planned skill.

## Artifacts Produced
The report JSON above; finding 1 from skill `08-isup-cause-mapping`.

## Routing Decisions
The `interworking` focus tag selected skill 08. No separate call, registration, or messaging skill was planned.

## Blockers / Escalations
No coverage gaps or conflicts. The 487 responses have no ISUP cause mapping, so the test is insufficient evidence.

## Next-Step Recommendation
Check the Reason header of the CANCEL that ended the call; RFC 3398 gives 487 itself no ISUP cause. Save the JSON and run the evidence validator.
