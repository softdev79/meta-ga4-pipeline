# Readiness review: SYSTEM

*Before the go-live, and again every six months. Not "yes", but: the proof and its date. "No, because" and "not yet, until" are allowed.*

**Client:** ____ · **Security:** ____ · **Date:** ____ · **Next look:** ____

| | Question | Proof | Date |
|---|---|---|---|
| **Doors** | | | |
| 1 | The threat model is up to date, somebody from outside has read it | | |
| 2 | Each request asks: is this yours? Tested with two different people | | |
| 3 | No hole of the list of ten (lab 13.2) in our own code | | |
| 4 | Only the ports that must be open, no SSH from the internet | | |
| **Rights** | | | |
| 5 | Root has a second factor and is not used | | |
| 6 | Nobody has a key without an end | | |
| 7 | `aws_audit.py` has no HIGH, all regions | | |
| 8 | Who has left, has no login any more | | |
| **Secrets** | | | |
| 9 | No secret in the Git history (`scan.sh secrets`) | | |
| 10 | Each secret can be changed, it was done once | | |
| 11 | Encrypted on the way, *and* the other side is checked | | |
| 12 | Encrypted on the disk | | |
| **Parts** | | | |
| 13 | Nightly scan, no critical finding without a decision | | |
| 14 | Everything in the pipeline is pinned with a fingerprint | | |
| **Noticing** | | | |
| 15 | Traces of all regions, kept for 180 days | | |
| 16 | A budget, and an alarm for new keys | | |
| 17 | The alarm has really rung once, and somebody came | | |
| **The bad day** | | | |
| 18 | A backup was restored, with a clock | | |
| 19 | A game day, with at least one surprise | | |
| 20 | Runbooks, followed once by another person | | |
| **People and data** | | | |
| 21 | We know which personal data is where, why, and until when | | |
| 22 | The AI: register, limits, who is asked when it is wrong (Module 8) | | |
| 23 | Who is called at night? Two names | | |
| 24 | Support knows the system, and has seen it | | |

## What we accept

| Risk | Why | Accepted by (at the client) | Ends on |
|---|---|---|---|
| | | | |

**Decision:** go / go with conditions / not yet · **Conditions:** ____

**Signatures:** ____ (client) · ____ (security)
