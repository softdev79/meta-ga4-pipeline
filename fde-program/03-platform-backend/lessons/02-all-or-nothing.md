# Lesson 3.2: All or nothing

*Reading: 11 minutes. You need: lesson 3.1.*

What happens when a customer presses *Buy*? It feels like one thing. In the database it is five:

1. hold the goods on the shelf
2. write the order
3. write its lines
4. remember the key of the request (lesson 3.4)
5. write down the event "order placed" (lesson 3.6)

Now the power fails after step 1. The pan is reserved for nobody, for ever. The shelf is full and the shop says "sold out".

## One transaction

You know the tool from Module 2. Between `BEGIN` and `COMMIT` all changes belong together: all of them, or none.

```python
with db.begin() as s:           # BEGIN
    order = orders.place(s, person, body)
                                # COMMIT here, or undo everything if an error came out
```

Look at `services/orders.py`. No function in there says `commit`. They get the session `s` as an argument and do their part. **Only the outermost layer opens and closes the transaction.** So you can put functions together like bricks: cancelling an order frees the goods, moves the state *and* asks for a refund, and all three are one step.

## Commit first, answer second

When may you tell the customer "Thank you, your order is placed"? Only after `COMMIT`. If you answer first and the commit fails, you have promised something that does not exist.

This sounds clear. But a pattern that many tutorials show closes the session in a clean-up step, and depending on the framework and its version that step can run *after* the answer has left. Then the 201 is on its way before the commit. That is why our API functions open the transaction themselves with `with db.begin()`: when the function returns its answer, the commit has already happened.

## The life of an order

An order cannot jump. It goes along these roads:

![The life of an order](../images/states.png)

In code this is a small table in `domain.py`:

```python
MOVES = {
    "placed":    {"paid", "cancelled"},
    "paid":      {"picking", "cancelled"},
    "picking":   {"packed", "cancelled"},
    "packed":    {"shipped", "cancelled"},
    "shipped":   {"delivered"},
    "delivered": {"returned"},
    "cancelled": set(),
    "returned":  set(),
}
```

This is called a **state machine**. Everything that is not in the table is forbidden. You do not have to think of all wrong moves. You only write down the right ones.

Two details come from real conversations, not from a textbook:

- **Cash on delivery** ("COD") is packed before it is paid. Arjun told us. It counts as paid when the courier hands the parcel over.
- **Nobody may set "paid" by hand.** Not even the manager. Only the signed message of the payment partner can do that (lesson 3.5). Grace asked for it, after a "paid" order that was not paid.

## Rules without a database

`domain.py` imports no database and no web framework. It only knows words and numbers. So its tests need milliseconds, and Arjun can read them:

```python
def test_cash_on_delivery_is_picked_before_it_is_paid(): ...
def test_nobody_can_mark_an_order_as_paid_by_hand(): ...
def test_only_two_statuses_have_no_way_out(): ...
```

The third one is the best. If somebody adds a state and forgets the way out, orders get stuck in it for ever, and this test notices.

## The parts of the house

```text
app/api/        the doors: read the request, check rights, open the transaction
app/services/   the work: orders, payments, stock
app/domain.py   the rules of the business
app/models.py   the tables
```

A door never contains a rule, and a rule never knows a door. In Module 6 an AI agent will come in through the same doors. It gets no extra key and no shorter way.

## Try it

Start the server. In a second window:

```bash
python -m pytest tests/test_domain.py -v
```

Then add `"on_hold"` to `MOVES` with an empty set of ways out, and a way into it from `"paid"`. Which test complains, and is it right? Take it out again.

## What goes wrong

- **`commit()` in the middle of a function.** Everything before it can no longer be undone. Half an order stays.
- **Calling the outside world inside a transaction.** Sending an e-mail takes three seconds, and all that time the rows are locked. And an e-mail cannot be undone when the commit fails.
- **A field `status` that everybody may write.** After a year there are eleven values that nobody knows. You have seen this in the old system.

## Remember

- What belongs together goes into one transaction, opened at the door.
- Commit first, answer second.
- Write down the allowed moves. Everything else is forbidden by itself.

## Check yourself

**1. The order is saved, but the commit of the stock was a separate one and failed. What is the damage?**

<details>
<summary>Answer</summary>

There is an order without goods held for it. Somebody else buys them, and Arjun finds an empty shelf. Two commits for one thing are one too many.

</details>

**2. Why does `domain.py` know nothing about the database?**

<details>
<summary>Answer</summary>

The rules can be read and tested alone, in milliseconds. And the database can change without anybody touching a rule.

</details>

**3. A manager says: "I saw the money in the bank. Let me set the order to paid." What do you answer?**

<details>
<summary>Answer</summary>

Not by hand. Then the state would say "paid" without a payment behind it, and refunds and reports would be wrong. If the message of the payment partner is missing, let them send it again.

</details>

Next: [Lesson 3.3, Sixty customers, twenty-five pans](03-sixty-customers.md)
