# Lesson 6.4: Partners have bad days

*Reading: 12 minutes. You need: lesson 6.3.*

Meridian's parcels are carried by SwiftShip. Its customers live in DeskPoint, the CRM. Both have an API, both have documentation, and in both the documentation is not quite right. Welcome to the largest part of an FDE's working life: **integration**.

## The same thing in three languages

This is what SwiftShip sends:

```json
{"AWB": "SS837275614IN", "STATUS_CD": "DLVD",
 "PROMISED_DT": "24-12-2026", "DELIVERED_DT": "27-12-2026"}
```

Capital letters, short codes, the day first. The CRM has other names, and wants to be asked in another way. If this gets into your code, you find `STATUS_CD == "DLVD"` in 40 places next year, and changing the courier is a project for a quarter.

So each partner gets **one** class that speaks its language, and gives everybody else ours:

![One adapter per partner](../images/partners.png)

```python
SHIPPING_CODES = {"DLVD": "delivered", "INTR": "on the way", "LOST": "lost", ...}
"status": SHIPPING_CODES.get(raw["STATUS_CD"], f"unknown code {raw['STATUS_CD']}")
```

This is called an **adapter**, like for your charger abroad. Look at the second part of the line: partners add new codes without telling you. Then we show "unknown code XY" instead of breaking.

## Two ways to say who you are

- **API key** (SwiftShip): a long secret in each request. Simple. If it is stolen, it works until somebody notices.
- **OAuth** (DeskPoint): you trade a name and a secret for a token that lives ten minutes. A stolen token is soon worthless.

One detail from practice: we renew the token when it still has one minute. Otherwise it dies on the way, and only on busy days.

## The bad day

We built two pretend partners, and they can have a bad day: 40 percent of all calls fail. What does the support team see?

```text
1 attempt(s): 68% of the questions answered
2 attempt(s): 84% of the questions answered
3 attempt(s): 90% of the questions answered
5 attempt(s): 97% of the questions answered
```

(It is a roll of dice. Yours will be a little different.)

Trying again helps a lot. But it is a medicine, and too much of it is poison. Four protections, in this order:

**1. A time limit.** Without it, one slow courier holds all your workers until nobody answers any more. We wait 10 seconds at most.

**2. Try again, with a random pause.** Random, because otherwise a thousand programs come back in the same second, and the partner falls over again.

But **only if repeating is harmless**. Reading is harmless. "Pay 500 rupees" is harmless only if a key says that it is the same wish as before. You know that from Module 3. In our code the caller has to promise it: `repeatable=True`.

**3. A fuse.** After five failures in a row we stop calling for 30 seconds. This is a **circuit breaker**, like the one in your flat:

```text
call 1:   564 ms  SwiftShip does not answer
call 2:   616 ms  SwiftShip does not answer
call 3:     0 ms  SwiftShip is resting after many failures
call 4:     0 ms  SwiftShip is resting after many failures
```

The user gets an answer at once, and the partner can breathe. Each partner has its **own** fuse. A broken courier must not switch off the CRM.

**4. A clear end.** "SwiftShip does not answer. Please try again in a few minutes." Not "Something went wrong".

## A no is not a failure

| Answer | Meaning | Try again? |
|---|---|---|
| no connection, 500, 503 | It is ill | yes, if harmless |
| 429 | You are too fast | yes, after the time it names |
| 404, 403, 422 | It is healthy and says **no** | never. The answer will not change |

Mixing this up is the classic mistake. Then your program asks a thousand times for an order that does not exist, and the partner locks your key.

## When one is missing

What if the CRM is away? Refuse all refunds? We go on **carefully**: we do not know how many refunds this customer had, so a manager must decide. If the courier is away, nothing works, because without the dates there is no "late". You decide this for each partner, together with the business and **before** it happens.

## Try it

Open the status page of a service that you use (search for its name and "status"). How often had it a problem in the last 90 days? Now multiply for four partners.

## What goes wrong

- **You believe the documentation.** Call it, look at 20 real answers, and then write the adapter.
- **Retry around retry.** Three times here, three times there, makes nine calls.
- **You practise on the real partner.** Build a pretend one that has bad days on command.

## Remember

- One adapter for each partner. Its words stay there.
- Time limit, retry with a random pause, fuse, clear end.
- A no is an answer, not a failure.

## Check yourself

**1. When may you repeat a call automatically?**

<details>
<summary>Answer</summary>

When twice has the same effect as once: when reading, or when a key marks it as the same wish.

</details>

**2. The courier answers 404 for a parcel. Do you try again?**

<details>
<summary>Answer</summary>

No. It works, it only does not know the parcel. Perhaps it was not handed over yet. Say this to the user.

</details>

**3. Why does each partner have its own circuit breaker?**

<details>
<summary>Answer</summary>

So the failure of one does not block the calls to the others.

</details>

Next: [Lesson 6.5, A person decides](05-a-person-decides.md)
