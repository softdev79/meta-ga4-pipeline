# Integration: SwiftShip (example)

*A finished example for the partner of this module. SwiftShip is invented, the surprises are not.*

| | |
|---|---|
| **What we get from them** | Where a parcel is, promised day, delivery day, scans |
| **What we send to them** | Our order number. No names in this call |
| **Documentation** | PDF, version 2.3, read on 8 March 2027 |
| **Our contact** | Partner desk, Monday to Saturday, 9 to 19. At night: nobody |
| **How we say who we are** | Header `X-Api-Key`. Parameter Store, `/meridian/swiftship-key`. Changed every 6 months |
| **Limits** | 600 calls per minute. Above that 429 with `Retry-After` |
| **Test system** | Our own `mocks`, because theirs is off at night |

## What is different from their documentation

- Dates are `24-12-2026`, not ISO as the PDF says.
- `STATUS_CD` has 7 values in real life, 5 in the PDF. New: `RTO` (coming back) and `OFD` (out for delivery).
- 404 does not mean "wrong number". It also means "not handed over yet".
- `REMARK` is free text, typed by drivers and hubs. We treat it as text from strangers.
- The order of the scans is not certain. We take the latest time, not the last line.

## How we call them

| Call | Time limit | Safe to repeat? | How often | Fuse |
|---|---|---|---|---|
| `GET /track/{ref}` | 10 s, 3 s to connect | yes, it only reads | 3 times, random pause up to 0.8 s | after 5 failures, for 30 s |

## When they are away

| | |
|---|---|
| **How do we notice?** | Log line `SwiftShip does not answer`. More than 20 in 5 minutes ring the alarm |
| **What still works** | Order status, policies, customer history |
| **What we tell our users** | "SwiftShip does not answer. Please try again in a few minutes." |
| **What we catch up on later, and how** | Nothing. Reading has no memory |
| **Who decides to go on without them** | Sofia. Late refunds without the courier's dates only on paper |

## When they are wrong

The customer says "not here", SwiftShip says "delivered". We believe neither. Support asks for the proof of delivery, clause 5.2 of the shipping policy.
