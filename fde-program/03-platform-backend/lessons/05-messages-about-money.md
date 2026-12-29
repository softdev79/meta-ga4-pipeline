# Lesson 3.5: Messages about money

*Reading: 13 minutes. You need: lesson 3.4.*

You never touch a card number. That is not modesty but a rule of the card companies, and whoever stores card numbers needs audits every year. A payment partner does this part. In India this could be Razorpay, PayU or Cashfree.

It works like a restaurant where the cashier stands in another building:

1. We tell the partner: "Order 106001, 1,821.98 rupees, please collect."
2. The customer pays **there**, in the window of the partner.
3. The partner calls **us**: "It is paid."

The third step is called a **webhook**: the other side calls your API. And there the trouble begins.

## Who is calling?

The address of our webhook is not secret. Anybody can send:

```json
{"type": "payment.captured", "reference": "pay_8c1f", "amount_paise": 182198}
```

Would you send the pans?

The partner cannot log in with a password as Sofia does. Instead, both sides know a **shared secret**, and the partner signs each message with it:

![A signature that only two can make](../images/webhook.png)

```python
mac = hmac.new(secret, f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
```

**HMAC** mixes the message and the secret into a fingerprint. Change one letter of the message, and the fingerprint is different. Without the secret, nobody can make the right one. The secret itself never travels.

We calculate it again and compare. Three traps:

- **Use the exact bytes.** If you first read the JSON and write it again, a space moves, and no signature fits any more.
- **Compare with `hmac.compare_digest`.** The normal `==` stops at the first wrong letter. By measuring the time, an attacker can guess letter by letter.
- **Look at the time.** A real message from last week still has a right signature. Who recorded it could play it again. Ours must not be older than five minutes, and the time is inside the signature.

Try all three with our pretend partner:

```bash
python -m app.gateway pay 106001 --tamper     # somebody changes the amount on the way
python -m app.gateway pay 106001 --late       # an old recording
```

```text
400 {"code": "signature_wrong", "detail": "The signature does not match the message."}
400 {"code": "signature_too_old", "detail": "The message is too old."}
```

## They will call twice

Partners repeat a message until you answer 200. If your answer gets lost, the message comes again. So **at least once**, never exactly once:

```bash
python -m app.gateway pay 106001 --twice
```

```text
200 {"result": "paid"}
200 {"result": "duplicate"}
```

Every message has its own number. We write it into the table `handled_events` in the same transaction as the payment. If the number is there already, we do nothing and still answer 200. With an error the partner would call for days.

## Things that nobody thinks of

**Paid after it was cancelled.** Sofia cancels the order. In the same second the customer presses *Pay*. The money arrives for an order that no longer exists. What now? Refuse the message? Then the money is gone and nobody knows. We keep the payment, leave the order cancelled and **ask for a refund by ourselves**.

**The wrong amount.** The message is signed but says ₹1,821 and not ₹1,821.98. Perhaps a bug at the partner. We do not guess. We answer 409, and a person looks at it.

**A refund that is too big.** Two people of support press *Refund* at the same moment. Paid 1,000, refunds of 1,000 and 1,000. So we also count the refunds that are still **on their way**, and lock the order while we calculate:

```python
left = paid - refunded_or_pending
if amount > left:
    raise Problem(409, "refund_too_large", ...)
```

**A refund is not done when you ask for it.** It is `pending` until the partner says `refund.processed`. Tell Sofia's team the truth: "asked for", not "paid back". Otherwise the customer calls three times.

**A program may not decide.** In Module 6 an AI agent will ask for refunds. Already today the API demands the name of a person who said yes, for every request from a program.

## Money is a whole number

You know it from Module 2: `amount_paise`, an integer. Never a `float`. The name says the unit. A field called `amount` has cost companies real money: one side sent rupees, and the other one read paise.

## Try it

Open `tests/test_payments.py`, and read only the names of the tests. They are the list of everything that can happen with money. Can you think of one that is missing?

## What goes wrong

- **The app says "paid".** After paying, the partner sends the customer back to your page with `?status=success`. Everybody can type that into the address line. Only the signed message counts.
- **Work before the answer.** The webhook sends an e-mail, makes a PDF and answers after 20 seconds. The partner has given up and calls again. Save, answer, do the rest later (lesson 3.6).
- **The secret of the test system in production.** Then everyone who has read our code can pay for free. Our server refuses to start in production with a demo secret.

## Remember

- Check the signature on the exact bytes, compare in constant time, look at the clock.
- Messages come twice. Remember the number together with the work.
- Money that arrives is never thrown away and never guessed.

## Check yourself

**1. The same message arrives a second time. Why do we answer 200 and not 409?**

<details>
<summary>Answer</summary>

The partner calls until it hears 200. For it, all is well: we have the message. An error would bring the same call again for days.

</details>

**2. Why is the time part of the signature?**

<details>
<summary>Answer</summary>

Otherwise an attacker could write a new time on an old recorded message. Because the time is signed too, every change breaks the signature.

</details>

**3. The browser of the customer comes back with "payment successful". What do you show?**

<details>
<summary>Answer</summary>

"Thank you, we are checking the payment." The state changes only with the signed message of the partner, usually a second later.

</details>

Next: [Lesson 3.6, Tell everybody, but only the truth](06-tell-everybody.md)
