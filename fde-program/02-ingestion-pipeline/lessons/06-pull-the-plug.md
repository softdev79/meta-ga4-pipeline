# Lesson 2.6: Pull the plug

*Reading: 14 minutes. You need: lesson 2.5.*

02:07 in the night. Your program has loaded 6,013 of 12,000 orders. In the server room, somebody pulls the wrong plug.

At 02:20 the machine is on again. What should happen now?

- Start from the beginning? Then the first 6,013 orders come a second time. Are they in the table twice?
- Go on? From where? Was order 6,013 the last one, or 6,014?
- Call you?

The answer must be: **start the same command again, and everything is as if nothing had happened.** Then the restart needs no brain, and a machine can do it.

## Twice is the same as once

A light switch with "on" and "off" is easy: press "on" five times, and the light is on. A switch that only changes the state is different: after five times you must have counted.

An operation is **idempotent** when doing it twice gives the same result as doing it once. It is a long word for a simple idea, and you will hear it in every interview for this job.

A normal `INSERT` is not idempotent. The second time you get a double row, or an error. This is:

```sql
INSERT INTO orders (order_id, status, total_paise, ..., row_ver)
VALUES (100167, 'shipped', 129900, ..., 15321)
ON CONFLICT (order_id) DO UPDATE
SET status = excluded.status, total_paise = excluded.total_paise, ...
WHERE excluded.row_ver >= orders.row_ver;
```

"Insert it. If this number is there already, update it." People call it an **upsert**. `excluded` is the row that you wanted to insert.

The last line says: *only newer wins*. Imagine two copies of the same order on the way, and the older one arrives last. Without this line, a delivered order becomes "packed" again.

## Data and bookmark: one transaction

After each batch we write two things: the data and the bookmark. In which order?

- **Data first, then the bookmark.** The plug is pulled in between. The data is there, but the bookmark is old. The next run loads the batch again. With an upsert this is harmless.
- **Bookmark first, then the data.** The plug is pulled in between. The bookmark says "done", but the data is not there. The next run goes on behind it. These 500 orders are lost, and **nobody will ever know**.

So never the second one. But there is something better than both. A **transaction** makes several steps into one: all or nothing.

```python
with target.transaction() as con:                          # all or nothing
    target.upsert(con, entity, good)
    target.quarantine(con, entity, run_id, rejected, ...)
    target.save_checkpoint(con, entity, rows[-1]["ROW_VER"])
```

![After a power cut the database throws the half batch away](../images/crash.png)

If the power goes in the middle, the database finds the unfinished transaction at its next start and throws it away. Data, quarantine and bookmark always tell the same story. This works because all three live in the **same database**. If your bookmark is in a file on the disk, you are back at the question "which one first?"

## Do it, really

Do not believe it. Pull the plug:

```bash
rm -f landing.db*
BATCH_SIZE=5 python -m meridian_ingest run & sleep 2; kill -9 $!
python -m meridian_ingest status
```

`kill -9` ends the program at once. It gets no chance to clean up, like a power cut. With small batches the run needs a few seconds, so that you hit it in the middle:

```text
table        rows
-----------  ----
customers    2000
products     300
stock        900
orders       6013
order_lines  12905
quarantine   132

Last runs
run_id        started_at                 status   records_read  ...
af6b1ab457e8  2026-12-07T02:13:59+00:00  running  None
```

The run still says `running`, because it never came to its last line. That is honest: nobody could tell the database that it died. Now simply again:

```bash
python -m meridian_ingest run
python -m meridian_ingest verify
```

```text
entity  read  loaded  quarantined
------  ----  ------  -----------
orders  5855  5749    106

PASS  every broken order was caught
PASS  no good order was rejected
PASS  loaded + quarantined = all orders
PASS  order totals agree with their lines
```

6,013 + 132 = 6,145 orders were done. 5,855 were left. Together 12,000. No order is missing and none is double.

## A test that crashes at every place

With `kill -9` you hit one random place. A test hits all of them. The pipeline has a small hook, `after_batch`, and the test throws an error in it, once after each batch:

```python
@pytest.mark.parametrize("crash_at", [("customers", 1), ("products", 1), ("orders", 1), ("orders", 2), ("orders", 3)])
def test_pulling_the_plug_anywhere_gives_the_same_result(tmp_path, small_world, crash_at):
    ...
```

Then it starts again and compares every table with a run that never crashed. They must be equal, row by row. A test like this gives you a quiet sleep. You will see more of it in lesson 2.8.

## The traps of a bookmark

**A clock as a bookmark.** "Give me all rows with `updated_at` later than my last run." Two servers have two clocks. Two orders are changed in the same second, and you read between them. In autumn the clock goes back one hour in some countries. A number that the database gives out itself is better: in SQL Server the column type is called `rowversion`.

**A number that is given early and saved late.** This one is hard, and it hits even good teams. Clerk A begins to change an order and gets number 71. Clerk B begins later, gets 72, and is finished first. You read now and see 72. Your bookmark is 72. Then clerk A is finished, and 71 appears, **behind** your bookmark. You never read it.

SQL Server can tell you the lowest number that is still open: `MIN_ACTIVE_ROWVERSION()`. Read only up to there. Or begin each night a little before the bookmark, for example 1,000 numbers. You read some rows twice, and since your upsert is idempotent, this costs nothing.

**Deleted rows.** Somebody deletes an order in the old system. There is no row any more, so there is no new number, so you never hear about it. The way out: once a week, compare the list of all order numbers on both sides.

## What goes wrong

- **`DELETE` everything, then load again, in two transactions.** Between them the table is empty. Exactly then Arjun opens his list.
- **"It cannot crash, it only runs three minutes."** Updates of Windows restart the machine at night. Ask Harish.
- **Not checked after the restart.** Count on both sides, and compare the sum of the money. Two numbers, and you see every hole.

## Remember

- Idempotent: twice is the same as once. Upsert, and only newer wins.
- Data and bookmark in one transaction. All or nothing.
- A bookmark is a number from the database, not a clock, and you know its traps.

## Check yourself

**1. Which is worse: a batch that is loaded twice, or a bookmark that is saved too early?**

<details>
<summary>Answer</summary>

The bookmark. Loading twice is harmless with an upsert. A bookmark that is too far ahead means lost rows without any message.

</details>

**2. The bookmark lives in a file `bookmark.txt` next to the program. What can happen?**

<details>
<summary>Answer</summary>

File and database cannot be saved together. After a crash between the two, they disagree. Write the data first and the bookmark after it, then at least nothing gets lost. Better: put the bookmark into the same database.

</details>

**3. Somebody corrected an order, but it does not arrive on your side, not even the next night. Name two possible reasons.**

<details>
<summary>Answer</summary>

The change was made without a new `ROW_VER`, for example by a script directly in the table. Or the number was given out early and saved late, so it was already behind the bookmark. A third one: the order now has a mistake and waits in quarantine. Look there first.

</details>

Next: [Lesson 2.7, When the network says no](07-when-the-network-says-no.md)
