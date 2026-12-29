# What happened on 19 October 2027: Nobody could pay

*Written by Harish Iyer and an FDE on 21 October. We do not look for a guilty person. We ask why it was possible.*

## In three sentences

On Tuesday evening, customers could not pay by card or UPI for 34 minutes. A certificate had ended that we need to talk to our payment partner. We were lucky: cash on delivery kept working, so more than half of the customers noticed nothing.

## The damage

| | |
|---|---|
| Began / noticed / over | 21:10 / 21:31 / 21:44 |
| How long did it hurt? | 34 minutes |
| Who was affected, and how many? | everybody who did not want to pay in cash: 212 attempts by 148 people |
| Orders lost, late, or twice | 61 people never came back that evening. None twice, thanks to the keys |
| How much of the error budget? | 9% |
| Do we have to report it to somebody? | No. No data left the house. Checked with Meera Nair |

## The clock

| Time | What happened | Who noticed, and how? |
|---|---|---|
| 19 Sep | A mail: "certificate ends in 30 days" | nobody. It was message 11,087 in the folder "Monitoring" |
| 21:10 | The certificate ends. Each payment fails | nobody |
| 21:24 | Kavya gets the third call about it | Kavya, support |
| 21:31 | Kavya reaches Harish at his private number | |
| 21:36 | A guess: the release of this afternoon. Taken back. No effect | |
| 21:40 | The log says `certificate has expired` | |
| 21:44 | New certificate in place, first payment works | |
| 21:50 | Message to Priya: it is over | |

**From the beginning until noticed: 21 minutes. From noticed until it stopped hurting: 13 minutes.**

## Why?

1. **The certificate ended.** Why? It is renewed by hand, once a year. Why by hand? The person who set it up left in March, and the renewal was only in that person's calendar.
2. **The warning reached nobody.** Why? It went into a folder with 11,000 mails. Why so many? We have 60 alarms, and most of them call for nothing.
3. **We noticed it late.** Why? We measure whether the server answers. It answered perfectly: "payment failed".
4. **Support did not know whom to call.** Kavya tried three numbers.

## What went well

- After 21:31 everything was fast. The hint in the log was clear.
- Nobody was charged twice.
- Taking back the release was the right first step, although it did not help. It took two minutes.

## Where we were only lucky

- It was a Tuesday, and not 26 November.
- 58% of our customers pay in cash.
- Harish had his phone on.

## What changes

| What? | Does it prevent it, notice it earlier, or repair it faster? | Who? | Until when? |
|---|---|---|---|
| Certificate renews itself. A list of everything that has an end date, with one owner each | prevent | Harish | 5 November |
| An alarm "payments fail": more than 5% in 5 minutes. It calls, no mail | notice | FDE | 22 October, tried |
| 60 alarms become 7. The folder "Monitoring" is deleted | notice | Harish, FDE | 29 October |
| One emergency number for support, on a card at each desk | repair | Sofia | 25 October |

## What we told the customers

- 21:35, on the page: "Paying by card and UPI does not work at the moment. You can pay in cash at the door. We are working on it. Next message at 22:00."
- 21:46: "Everything works again. If money was taken from you and you have no order, please call us."

---

*An example for learning. People and numbers are invented. The story is true in many companies.*
