# Lab 12.3: Oops

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none. You build by hand what the backups of RDS do for you |
| **You need** | Lab 12.2, lesson 12.4 |
| **You learn** | To get deleted data back while the shop is open |

## Step 1: The accident

```bash
cd fde-program/12-reliability-ha-dr/project/replica-lab
python replica.py oops
```

It takes about 15 seconds. Read the first half:

```text
Last night: 5,000 orders, and a backup was made.
Today: customers order, now there are 6,496 orders.

A new colleague wants to delete one test order, and forgets the WHERE:  DELETE FROM orders
Half a second later the copy, db-b, still knows 0 of them. A copy repeats every mistake. A copy is not a backup.
The shop is still open. Since the accident 942 new orders came in. We must not lose these either!
```

## Step 2: The rescue

```text
--- 1. When exactly was it? The log knows:
  2026-12-29 10:01:30.426 UTC LOG:  statement: DELETE FROM orders
--- 2. A third server starts from last night's backup and reads the diary up to that moment, not further
  it has 6,511 orders, as if nothing had happened
--- 3. Bring the missing orders back into the open shop. Never put the old state over the new one

Now: 7,452 orders = 6,511 from before the accident + 941 from after it.  Time: 2 seconds
```

Two seconds is for a tiny database. With 500 GB, step 2 takes hours.

## Step 3: Look at it yourself

The third server is still running:

```bash
for server in db-a db-b restored; do
  echo "$server: $(docker compose --profile restore exec -T $server psql -U meridian -Atc 'select count(*), max(at) from orders')"
done
```

Why does `restored` know no order from after the accident?

Then a detail for careful readers. In our run 942 new orders came in, but only 941 were added at the end. One order was in both piles. What happens to an order that is being saved in the same millisecond as the `DELETE`? In your run the two numbers may be equal: with luck, there was no such order.

## Step 4: The two most important seatbelts

The colleague is not to blame. The system allowed it. Try both:

```bash
docker compose exec db-a psql -U meridian
```

```sql
BEGIN;
DELETE FROM orders;
-- "DELETE 7452"   stop! I wanted one
ROLLBACK;
SELECT count(*) FROM orders;
```

And a user who cannot do it at all:

```sql
CREATE ROLE support LOGIN PASSWORD 'only-for-the-lab';
GRANT SELECT ON orders TO support;
SET ROLE support;
DELETE FROM orders;
RESET ROLE;
\q
```

```text
ERROR:  permission denied for table orders
```

Who at Meridian needs to be able to delete orders? Write down the names. The list should be very short.

## Step 5: The runbook

It is 3 a.m., and somebody you have never met has to do this rescue. Write one page with the [runbook template of Module 9](../../09-linux-networking-shell/templates/runbook.md): how to notice it, how to find the moment, how to restore *beside* the original, how to bring the orders back, whom to call.

Then give it to a friend. They follow it, and you say nothing. Each time they stop, a sentence is missing.

## You are finished when

- [ ] You can explain in two sentences why the copy did not help
- [ ] You have tried both seatbelts
- [ ] A friend has followed your runbook

## If something does not work

| What you see | What to do |
|---|---|
| `service "restored" is not running` | Run `oops` again. The third server exists only after it |
| `oops` hangs at step 2 | The diary has not arrived in the archive. `python replica.py down`, and again |

## Clean up

```bash
python replica.py down
```

Next: [Lab 12.4, The game day](lab-12-4-the-game-day.md)
