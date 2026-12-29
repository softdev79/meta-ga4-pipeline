# Lesson 3.3: Sixty customers, twenty-five pans

*Reading: 13 minutes. You need: lesson 3.2.*

The Diwali sale last year: 25 pans left, and the shop sold 60. Sofia's team called 35 people and apologised. "How can a computer not count to 25?" asks Priya.

It can. But it counted 60 times at the same moment.

## Look, then write

This is how nearly everybody writes it first:

```python
shelf = session.get(Stock, (warehouse, sku))
if shelf.on_hand - shelf.reserved >= wanted:       # look
    shelf.reserved = shelf.reserved + wanted       # then write
```

It is right when customers come one after the other. Now two come together:

![Two customers, one pan](../images/race.png)

Both look and see one pan. Both are told yes. Both write "1 reserved". This is a **race condition**: the result depends on who is faster, and in a test with one user you never see it.

We built this mistake into our backend and sent 60 customers at once:

```text
25 left in BLR. 60 customers press Buy at the same moment ...
Answers: {201: 60}. Available now: 21
FAIL  the numbers do not add up
```

Read it twice. Sixty people have an order for twenty-five pans. And the shop still believes that **21 are left**, and goes on selling.

## Ask and write in one breath

The solution is not cleverer Python. It is to let the database do both in one single statement:

```python
changed = session.execute(
    update(Stock)
    .where(Stock.warehouse == warehouse, Stock.sku == sku,
           Stock.on_hand - Stock.reserved >= wanted)
    .values(reserved=Stock.reserved + wanted))
if changed.rowcount == 0:
    missing.append(sku)
```

In SQL: *"Take one more, but only if one is left."* The database lets only one change at a time touch a row. The second one waits a moment, then looks at the condition **again**, with the new number. If it no longer fits, zero rows are changed. `rowcount == 0` means: sold out.

```text
Answers: {201: 25, 'out_of_stock': 35}. Available now: 0
PASS  never sold more than we had
```

No lock that you can forget to open. No waiting line that you have to build. One `WHERE`.

## The mistake that your laptop hides

Now the interesting part. We ran the **wrong** version on our laptop first, with SQLite:

```text
PASS  never sold more than we had
```

Green! SQLite lets only one writer in at a time, so there is no race. On PostgreSQL, the database of the real shop, the same code sells 60 pans.

**Test with the same kind of database that you use in production.** Otherwise your test asks the wrong question. In lab 3.2 you see both with your own eyes.

## Baskets that wait for each other

Anna wants a pan and a kettle. Ben wants a kettle and a pan. At the same moment:

- Anna's order holds the pan and waits for the kettle.
- Ben's order holds the kettle and waits for the pan.

Both wait for ever. This is a **deadlock**. PostgreSQL notices it after a second and throws one of them out with an error. Better that it never happens:

```python
for sku in sorted(wanted):
```

One word. Everybody takes things in the same order, so nobody can stand in the other's way.

## More than one warehouse

If BLR has the pan but not the kettle, we try the next warehouse. What was already held in BLR must be given back, but the rest of the transaction must live on. For this there is a **savepoint**, a small undo inside the big one:

```python
attempt = session.begin_nested()
...
attempt.rollback()      # undo only this warehouse
```

## Try it

Do lab 3.2 now or after lesson 3.4. It is the most important one of this module.

## What goes wrong

- **Checking in the app before the order.** "The app shows only what is in stock." The app looked ten seconds ago.
- **A lock in the Python program.** Works until the day you start a second copy of the server. Then each has its own lock.
- **`SELECT ... FOR UPDATE` everywhere.** It works too, and sometimes you need it: it locks a row until the end of your transaction. But hold it only for a short time. All others wait.

## Remember

- Look, then write, is a race. Ask and write in one statement.
- Take several things always in the same order.
- Test under pressure, on the real kind of database.

## Check yourself

**1. In the wrong version 60 were sold and the shop shows 21 left. Why not 0?**

<details>
<summary>Answer</summary>

Many customers read the same number and wrote the same new number. Each one covered the change of the others. 60 orders moved the counter only 4 times.

</details>

**2. What does the server do when `rowcount` is 0?**

<details>
<summary>Answer</summary>

Nobody was let in, so not enough is left. It gives back what this order held already and tries the next warehouse. If none is left, it answers 409 `out_of_stock`.

</details>

**3. Your colleague tests on a laptop with SQLite, all green. Is the code safe?**

<details>
<summary>Answer</summary>

Not proven. SQLite lets only one writer in, so this mistake cannot show itself. Run the same test with PostgreSQL.

</details>

Next: [Lesson 3.4, The customer in the tunnel](04-the-customer-in-the-tunnel.md)
