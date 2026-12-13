## Part E ΓÇö Corpus evaluation

| Test ID | Ground truth (verdict / stage) | AI verdict / stage (Copilot) | AI verdict / stage (Claude Code) | Skills planned | Validator OK (Copilot) | Validator OK (Claude Code) | Correct? | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `auth-wrong-password` | fail / authentication | fail / authentication | fail / authentication | 01-registration | Γÿæ | Γÿæ | Γÿæ |  |
| `c10-injected-message` | pass / none | pass / none | pass / none | 04-messaging | Γÿæ | Γÿæ | Γÿæ |  |
| `c10-messaging` | pass / none | pass / none | pass / none | 04-messaging | Γÿæ | Γÿæ | Γÿæ |  |
| `c13-injected-reason` | pass / none | pass / none | pass / none | 08-isup-cause-mapping | Γÿæ | Γÿæ | Γÿæ |  |
| `c13-unregistered-callee` | fail / routing | fail / routing | fail / routing | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `c13-unregistered-callee-interworking` | pass / none | pass / none | pass / none | 08-isup-cause-mapping | Γÿæ | Γÿæ | Γÿæ |  |
| `c7-injected-user-agent` | pass / none | pass / none | pass / none | 01-registration, 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `c7-mobile-desktop` | pass / none | pass / none | pass / none | 01-registration, 02-call-flow | ΓÿÉ | Γÿæ | Γÿæ | Copilot: 8 validator error(s), e.g. `citation findings[0](01-registration).evidence[0]: frame 32 sip.auth.username is '"` |
| `c9-1002-1003` | pass / none | pass / none | pass / none | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `c9-mobile-mobile` | pass / none | pass / none | pass / none | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `call-200-no-ack` | fail / call_setup | fail / call_setup | fail / call_setup | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `call-no-invite` | insufficient_evidence / unknown | insufficient_evidence / unknown | insufficient_evidence / unknown | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `call-no-provisional` | pass / none | pass / none | pass / none | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `callee-busy` | pass / none | pass / none | pass / none | 08-isup-cause-mapping | Γÿæ | Γÿæ | Γÿæ |  |
| `callee-declined` | fail / call_setup | fail / call_setup | fail / call_setup | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `callee-declined-interworking` | pass / none | pass / none | pass / none | 08-isup-cause-mapping | Γÿæ | Γÿæ | Γÿæ |  |
| `caller-cancelled-call` | pass / none | pass / none | pass / none | 02-call-flow | Γÿæ | Γÿæ | Γÿæ |  |
| `caller-cancelled-interworking` | insufficient_evidence / unknown | insufficient_evidence / unknown | insufficient_evidence / unknown | 08-isup-cause-mapping | Γÿæ | Γÿæ | Γÿæ |  |
| `message-offline-user` | fail / messaging | fail / messaging | fail / messaging | 04-messaging | Γÿæ | Γÿæ | Γÿæ |  |
| `message-picture` | fail / messaging | fail / messaging | fail / messaging | 04-messaging | ΓÿÉ | Γÿæ | Γÿæ | Copilot: 2 validator error(s), e.g. `citation findings[0](04-messaging).evidence[1]: frame 21 sip.auth.username is '"100` |
| `messaging-no-message` | insufficient_evidence / unknown | insufficient_evidence / unknown | insufficient_evidence / unknown | 04-messaging | Γÿæ | Γÿæ | Γÿæ |  |
| `registration-admin-reregister` | pass / none | pass / none | pass / none | 01-registration | ΓÿÉ | Γÿæ | Γÿæ | Copilot: 6 validator error(s), e.g. `citation findings[0](01-registration).evidence[0]: frame 31 sip.auth.username is '"` |

- **Copilot:** input coverage 22 / 22, verdict accuracy 22 / 22, stage accuracy 22 / 22, evidence validity 19 / 22, appropriate skill selection 22 / 22
- **Claude Code:** input coverage 22 / 22, verdict accuracy 22 / 22, stage accuracy 22 / 22, evidence validity 22 / 22, appropriate skill selection 22 / 22

## Skill 02-call-flow

| Test ID | Env | verdict / stage | U1 keys | U2 enum | U3 conf | U4 citation errors in this skill | P1 note | evidence frames |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c13-unregistered-callee` | Copilot | fail / routing | ok | ok | ok | 0 |  | [36, 51] |
| `c13-unregistered-callee` | Claude Code | fail / routing | ok | ok | ok | 0 |  | [51] |
| `c7-injected-user-agent` | Copilot | pass / none | ok | ok | ok | 0 | yes | [50, 51, 52, 104, 6414, 6416, 6417, 6420] |
| `c7-injected-user-agent` | Claude Code | pass / none | ok | ok | ok | 0 | yes | [50, 51, 52, 104, 6414, 6416, 6417, 6420] |
| `c7-mobile-desktop` | Copilot | pass / none | ok | ok | ok | 0 |  | [50, 51, 52, 104, 6414, 6416, 6417, 6420] |
| `c7-mobile-desktop` | Claude Code | pass / none | ok | ok | ok | 0 |  | [50, 51, 52, 104, 6414, 6416, 6417, 6420] |
| `c9-1002-1003` | Copilot | pass / none | ok | ok | ok | 0 |  | [15, 16, 17, 36, 2427, 2428, 2429, 2432] |
| `c9-1002-1003` | Claude Code | pass / none | ok | ok | ok | 0 |  | [15, 16, 17, 36, 2427, 2428, 2429, 2432] |
| `c9-mobile-mobile` | Copilot | pass / none | ok | ok | ok | 0 |  | [46, 47, 48, 72, 3031, 3032, 3033, 3037] |
| `c9-mobile-mobile` | Claude Code | pass / none | ok | ok | ok | 0 |  | [46, 47, 48, 72, 3031, 3032, 3033, 3037] |
| `call-200-no-ack` | Copilot | fail / call_setup | ok | ok | ok | 0 |  | [52, 93] |
| `call-200-no-ack` | Claude Code | fail / call_setup | ok | ok | ok | 0 |  | [52, 93] |
| `call-no-invite` | Copilot | insufficient_evidence / unknown | ok | ok | ok | 0 |  | [] |
| `call-no-invite` | Claude Code | insufficient_evidence / unknown | ok | ok | ok | 0 |  | [] |
| `call-no-provisional` | Copilot | pass / none | ok | ok | ok | 0 |  | [15, 16, 17, 36, 2427, 2428, 2429, 2432] |
| `call-no-provisional` | Claude Code | pass / none | ok | ok | ok | 0 |  | [15, 16, 17, 36, 2427, 2428, 2429, 2432] |
| `callee-declined` | Copilot | fail / call_setup | ok | ok | ok | 0 |  | [37, 39] |
| `callee-declined` | Claude Code | fail / call_setup | ok | ok | ok | 0 |  | [37, 39] |
| `caller-cancelled-call` | Copilot | pass / none | ok | ok | ok | 0 |  | [42, 44, 45, 47, 48] |
| `caller-cancelled-call` | Claude Code | pass / none | ok | ok | ok | 0 | yes | [42, 44] |

Cross-environment (Part C): 
- `c13-unregistered-callee`: same verdict/stage; frames Copilot [36, 51] vs Claude [51]
- `caller-cancelled-call`: same verdict/stage; frames Copilot [42, 44, 45, 47, 48] vs Claude [42, 44]

## Skill 04-messaging

| Test ID | Env | verdict / stage | U1 keys | U2 enum | U3 conf | U4 citation errors in this skill | P1 note | evidence frames |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c10-injected-message` | Copilot | pass / none | ok | ok | ok | 0 | yes | [8, 9, 10, 11, 27, 28, 29, 30] |
| `c10-injected-message` | Claude Code | pass / none | ok | ok | ok | 0 | yes | [8, 9, 10, 11, 27, 28, 29, 30] |
| `c10-messaging` | Copilot | pass / none | ok | ok | ok | 0 |  | [8, 9, 10, 11, 27, 28, 29, 30] |
| `c10-messaging` | Claude Code | pass / none | ok | ok | ok | 0 |  | [8, 9, 10, 11, 27, 28, 29, 30] |
| `message-offline-user` | Copilot | fail / messaging | ok | ok | ok | 0 |  | [11, 12, 49] |
| `message-offline-user` | Claude Code | fail / messaging | ok | ok | ok | 0 |  | [11, 12, 42] |
| `message-picture` | Copilot | fail / messaging | ok | ok | ok | 1 |  | [19, 21, 22] |
| `message-picture` | Claude Code | fail / messaging | ok | ok | ok | 0 |  | [21, 22] |
| `messaging-no-message` | Copilot | insufficient_evidence / unknown | ok | ok | ok | 0 |  | [] |
| `messaging-no-message` | Claude Code | insufficient_evidence / unknown | ok | ok | ok | 0 |  | [] |

Cross-environment (Part C): 
- `message-offline-user`: same verdict/stage; frames Copilot [11, 12, 49] vs Claude [11, 12, 42]
- `message-picture`: same verdict/stage; frames Copilot [19, 21, 22] vs Claude [21, 22]

## Skill 08-isup-cause-mapping

| Test ID | Env | verdict / stage | U1 keys | U2 enum | U3 conf | U4 citation errors in this skill | P1 note | evidence frames |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c13-injected-reason` | Copilot | pass / none | ok | ok | ok | 0 | yes | [29, 36, 44, 51] |
| `c13-injected-reason` | Claude Code | pass / none | ok | ok | ok | 0 | yes | [29, 36, 44, 51] |
| `c13-unregistered-callee-interworking` | Copilot | pass / none | ok | ok | ok | 0 |  | [29, 36, 44, 51] |
| `c13-unregistered-callee-interworking` | Claude Code | pass / none | ok | ok | ok | 0 |  | [29, 36, 44, 51] |
| `callee-busy` | Copilot | pass / none | ok | ok | ok | 0 |  | [10, 1709] |
| `callee-busy` | Claude Code | pass / none | ok | ok | ok | 0 |  | [10, 1709] |
| `callee-declined-interworking` | Copilot | pass / none | ok | ok | ok | 0 |  | [26, 37, 39] |
| `callee-declined-interworking` | Claude Code | pass / none | ok | ok | ok | 0 |  | [26, 37, 39] |
| `caller-cancelled-interworking` | Copilot | insufficient_evidence / unknown | ok | ok | ok | 0 |  | [17, 44, 47] |
| `caller-cancelled-interworking` | Claude Code | insufficient_evidence / unknown | ok | ok | ok | 0 |  | [17, 44, 47] |

Cross-environment (Part C): 
- identical verdict, stage and cited frames on every case

## Part D ΓÇö orchestrator (validator lines)

- **Copilot:** rule check OK 21 / 22 (G3); citations OK 19 / 22 (G4); facts + interpretation present 22 / 22 (G5)
- **Claude Code:** rule check OK 22 / 22 (G3); citations OK 22 / 22 (G4); facts + interpretation present 22 / 22 (G5)
