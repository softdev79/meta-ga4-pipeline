# Lesson 3.4: The customer in the tunnel

*Reading: 11 minutes. You need: lesson 3.3.*

"Every Monday I give money back to people who paid twice," says Sofia. "They swear that they pressed only once."

They did not lie. They pressed *Buy*, the train went into a tunnel, and nothing happened. So they pressed again.

## Three things can be lost

The app sent a request and got no answer. What happened?

1. The request never arrived.
2. It arrived, and the server crashed.
3. It arrived, the order is saved, and only the **answer** was lost.

From the phone, all three look exactly the same. If it does not try again, the customer has no pan in cases 1 and 2. If it tries again, they have two in case 3.

## A number for the wish, not for the message

You know the idea from Module 2: *idempotent*, doing it twice is the same as doing it once. For orders we need a helper, because two orders for the same pan can both be meant seriously.

The app invents a random key when the customer opens the last page of the basket, and sends it with every try:

```text
POST /api/orders
Idempotency-Key: 7f3a9c1e-...
```

![The same key brings the same answer](../images/idempotency.png)

In the database the key is a **primary key**: it can exist only once. We save it in the same transaction as the order:

```python
try:
    with db.begin() as s:
        row = IdempotencyKey(owner=owner, key=key, fingerprint=fingerprint)
        s.add(row)
        s.flush()                       # a second request with this key waits here, then fails
        row.response = action(s)        # place the order, keep the answer
        return row.response, False
except IntegrityError:
    ...                                 # we know this key: give the saved answer again
```

What if both requests arrive in the same millisecond? The second one has to wait at `flush`. When the first has finished, it gets the error, and then the saved answer. Our test presses eight times at once and finds one order.

If the order fails, for example because it is sold out, the whole transaction is undone, **with the key**. So the customer can try again later with the same key.

## Same key, different wish

A programmer makes a mistake and always sends the same key. The second customer would get the first customer's order. That is worse than an error.

So we also save a **fingerprint** of the request. Same key and same wish: the old answer. Same key and another wish:

```json
{"code": "idempotency_key_reused", "detail": "This key was already used for a different request."}
```

## Two people, one order

There is a second kind of "at the same time". Arjun opens order 106001 at 10:00. Sofia cancels it at 10:01. At 10:02 Arjun, who still sees the old page, presses *Pick*.

Every order has a `version`, and each change makes it one bigger. Arjun's browser sends the version that he **saw**:

```json
{"to": "picking", "expected_version": 1}
```

```json
{"code": "order_changed",
 "detail": "Order 106001 was changed by someone else (now 'paid'). Reload it and decide again."}
```

This is called **optimistic locking**. Optimistic, because nobody is locked out while Arjun drinks his tea. We only check at the end if his picture of the world is still right.

| | Helps against |
|---|---|
| Idempotency key | The **same** person sends the **same** wish twice |
| Version | **Different** people decide on an **old** picture |
| `UPDATE ... WHERE` | Many people want the **last** item |

Three problems, three tools. Do not mix them up in an interview.

## Try it

```bash
python -m pytest tests/test_orders.py -k "key or overwrite" -v
```

Read the three tests. Then say in one sentence what each of them protects.

## What goes wrong

- **A new key for every try.** Then the key does nothing at all. It belongs to the *wish*: made once, before the first try.
- **The key is saved after the order**, in a second transaction. Between the two is the gap that we wanted to close.
- **"The button is grey after the first click."** Good for the eyes, no protection. The app can restart, the network can repeat, and a second phone knows nothing about the button.

## Remember

- No answer does not mean "not done".
- One key per wish, saved together with the result.
- For decisions, send the version that the person saw.

## Check yourself

**1. The first request ended with "sold out". The customer tries again an hour later with the same key. What should happen?**

<details>
<summary>Answer</summary>

A real new try. The key was undone together with the failed order. Otherwise the customer would hear "sold out" for ever, although new pans have arrived.

</details>

**2. Why is the key saved per person (`owner`) and not only the key?**

<details>
<summary>Answer</summary>

So nobody can guess or repeat the key of somebody else and get their answer with their order in it.

</details>

**3. Which tool helps when two people of the warehouse press *Pack* on the same order?**

<details>
<summary>Answer</summary>

The version. They are two different wishes on an old picture. The second one gets 409 and reloads.

</details>

Next: [Lesson 3.5, Messages about money](05-messages-about-money.md)
